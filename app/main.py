import json
import secrets
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_, update
from jose import jwt, JWTError
from pydantic import BaseModel

from .database import Base, engine, get_db, settings, SessionLocal
from .models import (User, Chat, ChatMember, Message, Reaction, TypingState,
                     VerificationLog, InviteLink, Transaction, Notification,
                     NFT, UserNFT, DonationItem, DonationPurchase,
                     PromoCode, PromoUse)
from .schemas import *
from .auth import (hash_password, verify_password, create_token,
                   get_current_user, require_admin, ALGO)
from .media import save_image, save_avatar
from .ws_manager import manager

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Missgram", description="Мессенджер с каналами, NFT и Premium", version="1.0.0")

# Создаем папку для загрузок, если её нет
Path("static/uploads").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

PREMIUM_COLORS = {"default","ocean","sunset","forest","neon","candy","gold"}
PREMIUM_EMOJI = {"🚀","🔥","💎","👑","⚡","🌊","🎯","🦋","🌟","🍀","🎨","🦅"}
VALID_VERIFICATIONS = {"none","hold","major"}
NFT_TRANSFER_FEE = 25
TYPING_TTL = timedelta(seconds=5)

def _parse_payload(s: str) -> dict:
    try:
        return json.loads(s) if s else {}
    except Exception:
        return {}

def is_premium(u: User) -> bool:
    return bool(u.premium_until and u.premium_until > datetime.utcnow())

def get_membership(db: Session, chat_id: int, user_id: int):
    return db.scalar(select(ChatMember).where(
        ChatMember.chat_id == chat_id, ChatMember.user_id == user_id))

def can_post_in_chat(chat: Chat, membership) -> bool:
    if membership is None: return False
    if chat.is_channel: return membership.role in ("owner","admin")
    return True

def assert_member(db: Session, chat_id: int, user_id: int):
    if not get_membership(db, chat_id, user_id):
        raise HTTPException(403, "Not a member")

def assert_can_read(db: Session, chat_id: int, user_id: int):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404, "Chat not found")
    if get_membership(db, chat_id, user_id): return
    if c.is_channel and c.public_slug: return
    raise HTTPException(403, "Not a member")

def build_user_out(u: User, db: Session | None = None) -> dict:
    worn = None
    if db is not None and u.worn_nft_id:
        it = db.get(UserNFT, u.worn_nft_id)
        if it:
            worn = {"id": it.id, "user_id": it.user_id, "nft_id": it.nft_id,
                    "serial": it.serial, "price": it.price,
                    "granted_at": it.granted_at,
                    "for_sale": it.for_sale, "sale_price": it.sale_price,
                    "nft": {"id": it.nft.id, "name": it.nft.name,
                            "image_url": it.nft.image_url,
                            "collection": it.nft.collection,
                            "base_price": it.nft.base_price}}
    return {
        "id": u.id, "username": u.username,
        "is_admin": u.is_admin, "is_creator": u.is_creator,
        "is_banned": u.is_banned,
        "verification": u.verification, "bio": u.bio,
        "avatar_url": u.avatar_url, "avatar_thumb_url": u.avatar_thumb_url,
        "is_premium": is_premium(u),
        "premium_until": u.premium_until,
        "premium_color": u.premium_color or "default",
        "premium_emoji_status": u.premium_emoji_status,
        "stars_balance": u.stars_balance,
        "gram_balance": u.gram_balance,
        "scam_badge": bool(u.scam_badge and (u.scam_badge_until is None or u.scam_badge_until > datetime.utcnow())),
        "scam_badge_until": u.scam_badge_until,
        "worn_nft": worn,
        "last_seen": u.last_seen.isoformat() if u.last_seen else None,
    }

def build_chat_out(db: Session, chat: Chat, user_id: int) -> dict:
    count = db.scalar(select(func.count()).select_from(ChatMember)
                      .where(ChatMember.chat_id == chat.id)) or 0
    m = get_membership(db, chat.id, user_id)
    return {
        "id": chat.id, "title": chat.title, "is_group": chat.is_group,
        "is_channel": chat.is_channel, "verification": chat.verification,
        "description": chat.description, "owner_id": chat.owner_id,
        "public_slug": chat.public_slug, "linked_chat_id": chat.linked_chat_id,
        "pinned_message_id": chat.pinned_message_id,
        "member_count": count, "my_role": m.role if m else None,
    }

def log_verification(db: Session, target_type, target_id, target_name,
                     old_level, new_level, admin: User):
    db.add(VerificationLog(target_type=target_type, target_id=target_id,
                           target_name=target_name, old_level=old_level,
                           new_level=new_level, admin_id=admin.id,
                           admin_username=admin.username))

async def notify(db: Session, user_id: int, kind: str, title: str,
                 body: str = "", payload: dict | None = None):
    n = Notification(user_id=user_id, kind=kind, title=title,
                     body=body, payload=json.dumps(payload or {}))
    db.add(n); db.commit(); db.refresh(n)
    chat_ids = db.scalars(select(ChatMember.chat_id)
                          .where(ChatMember.user_id == user_id)).all()
    for cid in chat_ids:
        await manager.broadcast(cid, {
            "type": "notification",
            "notification": {"id": n.id, "kind": n.kind, "title": n.title,
                             "body": n.body, "payload": _parse_payload(n.payload),
                             "is_read": False, "created_at": n.created_at.isoformat()},
            "for_user_id": user_id,
        })
    return n

@app.on_event("startup")
def bootstrap_admin():
    db = SessionLocal()
    try:
        existing = db.scalar(select(User).where(User.username == settings.ADMIN_USERNAME))
        if not existing:
            db.add(User(username=settings.ADMIN_USERNAME,
                        password_hash=hash_password(settings.ADMIN_PASSWORD),
                        is_admin=True, is_creator=True))
            db.commit()
            print(f"[+] Missgram: создатель '{settings.ADMIN_USERNAME}' создан")
        else:
            admin_count = db.scalar(select(func.count()).select_from(User)
                                    .where(User.is_admin == True))
            if existing.is_admin and not existing.is_creator and admin_count == 1:
                existing.is_creator = True
                db.commit()
        
        if not db.scalar(select(DonationItem).where(DonationItem.code == "scam_badge")):
            db.add(DonationItem(code="scam_badge", title="Метка SCAM",
                                description="Красный бейдж «SCAM» рядом с именем. Виден всем.",
                                price_stars=20000, icon="🚩"))
            db.commit()
    finally:
        db.close()

@app.get("/")
def root(): return RedirectResponse("/static/index.html")

@app.get("/join/{token}")
def join_page(token: str):
    return FileResponse("static/index.html")

# ---------- AUTH ----------
@app.post("/api/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.username == data.username)):
        raise HTTPException(400, "Этот юзернейм уже занят")
    u = User(username=data.username, password_hash=hash_password(data.password))
    db.add(u); db.commit(); db.refresh(u)
    return build_user_out(u, db)

@app.post("/api/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    u = db.scalar(select(User).where(User.username == form.username))
    if not u or not verify_password(form.password, u.password_hash):
        raise HTTPException(401, "Неверный логин или пароль")
    if u.is_banned: raise HTTPException(403, "Аккаунт забанен")
    return TokenOut(access_token=create_token(u.id))

@app.get("/api/me")
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return build_user_out(user, db)

@app.get("/api/users")
def list_users(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [build_user_out(u, db) for u in db.scalars(select(User)).all()]

@app.get("/api/users/{uid}")
def get_user_profile(uid: int, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    return build_user_out(u, db)

@app.patch("/api/me/profile")
async def update_my_profile(data: ProfileUpdateIn, db: Session = Depends(get_db),
                            user: User = Depends(get_current_user)):
    if data.bio is not None: user.bio = data.bio.strip()
    if data.avatar_url is not None:
        if data.avatar_url and not data.avatar_url.startswith("/static/uploads/"):
            raise HTTPException(400, "Bad avatar_url")
        user.avatar_url = data.avatar_url or None
        user.avatar_thumb_url = data.avatar_thumb_url or None
    db.commit(); db.refresh(user)
    chat_ids = db.scalars(select(ChatMember.chat_id)
                          .where(ChatMember.user_id == user.id)).all()
    for cid in chat_ids:
        await manager.broadcast(cid, {
            "type": "profile", "user_id": user.id, "username": user.username,
            "avatar_thumb_url": user.avatar_thumb_url,
            "verification": user.verification,
            "is_premium": is_premium(user),
            "premium_color": user.premium_color,
            "premium_emoji_status": user.premium_emoji_status,
            "is_admin": user.is_admin, "is_creator": user.is_creator,
            "scam_badge": user.scam_badge,
        })
    return build_user_out(user, db)

@app.post("/api/me/avatar")
async def upload_my_avatar(file: UploadFile = File(...),
                           db: Session = Depends(get_db),
                           user: User = Depends(get_current_user)):
    raw = await file.read()
    try: res = save_avatar(raw, file.content_type or "")
    except ValueError as e: raise HTTPException(400, str(e))
    user.avatar_url = res["avatar_url"]
    user.avatar_thumb_url = res["avatar_thumb_url"]
    db.commit()
    return res

# ---------- CHATS ----------
@app.get("/api/chats")
def my_chats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    chats = db.scalars(select(Chat).join(ChatMember)
                       .where(ChatMember.user_id == user.id)).all()
    return [build_chat_out(db, c, user.id) for c in chats]

@app.post("/api/chats/direct/{other_id}")
def open_direct(other_id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    if other_id == user.id: raise HTTPException(400, "Cannot chat with yourself")
    other = db.get(User, other_id)
    if not other: raise HTTPException(404, "User not found")
    sub1 = select(ChatMember.chat_id).where(ChatMember.user_id == user.id)
    sub2 = select(ChatMember.chat_id).where(ChatMember.user_id == other_id)
    existing = db.scalar(select(Chat).join(ChatMember)
                         .where(Chat.is_group == False)
                         .where(Chat.id.in_(sub1)).where(Chat.id.in_(sub2)))
    if existing: return build_chat_out(db, existing, user.id)
    c = Chat(title="", is_group=False)
    db.add(c); db.flush()
    db.add_all([ChatMember(chat_id=c.id, user_id=user.id, role="member"),
                ChatMember(chat_id=c.id, user_id=other_id, role="member")])
    db.commit()
    return build_chat_out(db, c, user.id)

@app.post("/api/chats")
def create_group(data: ChatCreateIn, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    c = Chat(title=data.title, is_group=True, is_channel=False,
             description=data.description, owner_id=user.id)
    db.add(c); db.flush()
    db.add(ChatMember(chat_id=c.id, user_id=user.id, role="owner"))
    for uid in set(data.member_ids) - {user.id}:
        db.add(ChatMember(chat_id=c.id, user_id=uid, role="member"))
    db.commit(); db.refresh(c)
    return build_chat_out(db, c, user.id)

@app.post("/api/channels")
async def create_channel(data: ChannelCreateIn, db: Session = Depends(get_db),
                         user: User = Depends(get_current_user)):
    slug = data.public_slug.lower() if data.public_slug else None
    if slug:
        if db.scalar(select(Chat).where(func.lower(Chat.public_slug) == slug)):
            raise HTTPException(400, "Slug already taken")
    discussion = Chat(title=f"{data.title} · обсуждение",
                      is_group=True, owner_id=user.id)
    db.add(discussion); db.flush()
    db.add(ChatMember(chat_id=discussion.id, user_id=user.id, role="owner"))
    c = Chat(title=data.title, is_group=True, is_channel=True,
             description=data.description, owner_id=user.id,
             public_slug=slug, linked_chat_id=discussion.id)
    db.add(c); db.flush()
    db.add(ChatMember(chat_id=c.id, user_id=user.id, role="owner"))
    db.commit(); db.refresh(c)
    return build_chat_out(db, c, user.id)

@app.post("/api/chats/{chat_id}/join")
async def join_chat(chat_id: int, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if not c.is_group: raise HTTPException(400, "Cannot join direct chat")
    if get_membership(db, chat_id, user.id):
        return build_chat_out(db, c, user.id)
    if c.is_channel and not c.public_slug:
        raise HTTPException(403, "Private channel — нужна ссылка")
    role = "subscriber" if c.is_channel else "member"
    db.add(ChatMember(chat_id=chat_id, user_id=user.id, role=role))
    db.commit()
    await manager.broadcast(chat_id, {"type":"member_joined",
                                      "chat_id":chat_id,"user_id":user.id,"role":role})
    return build_chat_out(db, c, user.id)

@app.post("/api/chats/{chat_id}/leave")
async def leave_chat(chat_id: int, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if c.owner_id == user.id:
        raise HTTPException(400, "Владелец не может покинуть канал")
    m = get_membership(db, chat_id, user.id)
    if not m: raise HTTPException(400, "Ты не участник")
    db.delete(m); db.commit()
    await manager.broadcast(chat_id, {"type":"member_left","chat_id":chat_id,"user_id":user.id})
    return {"ok": True}

@app.get("/api/channels/public")
def public_channels(q: str = "", db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    stmt = select(Chat).where(Chat.is_channel == True, Chat.public_slug != None)
    if q: stmt = stmt.where(Chat.title.ilike(f"%{q}%"))
    chats = db.scalars(stmt.limit(50)).all()
    return [build_chat_out(db, c, user.id) for c in chats]

@app.get("/api/channels/by-slug/{slug}")
def channel_by_slug(slug: str, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    c = db.scalar(select(Chat).where(Chat.public_slug == slug, Chat.is_channel == True))
    if not c: raise HTTPException(404, "Channel not found")
    return build_chat_out(db, c, user.id)

@app.get("/api/chats/{chat_id}/members")
def list_chat_members(chat_id: int, db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if not get_membership(db, chat_id, user.id) and not c.is_channel:
        raise HTTPException(403, "Not a member")
    rows = db.scalars(select(ChatMember).where(ChatMember.chat_id == chat_id)).all()
    out = []
    for m in rows:
        u = db.get(User, m.user_id)
        out.append({"user_id": u.id, "role": m.role, "username": u.username,
                    "verification": u.verification,
                    "avatar_thumb_url": u.avatar_thumb_url})
    return out

@app.post("/api/chats/{chat_id}/members/{uid}/role")
async def set_member_role(chat_id: int, uid: int, data: dict,
                          db: Session = Depends(get_db),
                          user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c or not c.is_channel: raise HTTPException(404)
    if c.owner_id != user.id: raise HTTPException(403, "Только владелец")
    role = data.get("role")
    if role not in ("admin","subscriber"): raise HTTPException(400)
    m = get_membership(db, chat_id, uid)
    if not m: raise HTTPException(404)
    if m.role == "owner": raise HTTPException(400, "Нельзя менять владельца")
    m.role = role; db.commit()
    await manager.broadcast(chat_id, {"type":"member_role","chat_id":chat_id,"user_id":uid,"role":role})
    return build_chat_out(db, c, user.id)

@app.delete("/api/chats/{chat_id}/members/{uid}")
async def kick_member(chat_id: int, uid: int, db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if c.owner_id != user.id: raise HTTPException(403, "Только владелец")
    if uid == c.owner_id: raise HTTPException(400, "Нельзя исключить владельца")
    m = get_membership(db, chat_id, uid)
    if not m: raise HTTPException(404)
    db.delete(m); db.commit()
    await manager.broadcast(chat_id, {"type":"member_left","chat_id":chat_id,"user_id":uid,"kicked":True})
    return {"ok": True}

# ---------- INVITES ----------
def _is_invite_active(inv: InviteLink) -> bool:
    if inv.is_revoked: return False
    if inv.expires_at and inv.expires_at < datetime.utcnow(): return False
    if inv.max_uses is not None and inv.uses >= inv.max_uses: return False
    return True

def _invite_to_out(inv: InviteLink) -> dict:
    return {"id": inv.id, "token": inv.token, "chat_id": inv.chat_id,
            "expires_at": inv.expires_at, "max_uses": inv.max_uses,
            "uses": inv.uses, "is_revoked": inv.is_revoked,
            "created_at": inv.created_at, "url": f"/join/{inv.token}",
            "is_active": _is_invite_active(inv)}

@app.post("/api/chats/{chat_id}/invites")
def create_invite(chat_id: int, data: InviteCreateIn, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c or not c.is_channel: raise HTTPException(404)
    if c.owner_id != user.id: raise HTTPException(403, "Только владелец")
    expires_at = None
    if data.expires_hours:
        expires_at = datetime.utcnow() + timedelta(hours=data.expires_hours)
    inv = InviteLink(token=secrets.token_urlsafe(16), chat_id=chat_id,
                     created_by=user.id, expires_at=expires_at,
                     max_uses=data.max_uses)
    db.add(inv); db.commit(); db.refresh(inv)
    return _invite_to_out(inv)

@app.get("/api/chats/{chat_id}/invites")
def list_invites(chat_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c or c.owner_id != user.id: raise HTTPException(403)
    rows = db.scalars(select(InviteLink).where(InviteLink.chat_id == chat_id)
                      .order_by(InviteLink.created_at.desc())).all()
    return [_invite_to_out(i) for i in rows]

@app.delete("/api/chats/{chat_id}/invites/{invite_id}")
def revoke_invite(chat_id: int, invite_id: int, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c or c.owner_id != user.id: raise HTTPException(403)
    inv = db.get(InviteLink, invite_id)
    if not inv or inv.chat_id != chat_id: raise HTTPException(404)
    inv.is_revoked = True; db.commit()
    return {"ok": True}

@app.get("/api/invites/{token}")
def invite_info(token: str, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    inv = db.scalar(select(InviteLink).where(InviteLink.token == token))
    if not inv: raise HTTPException(404)
    if not _is_invite_active(inv): raise HTTPException(410, "Invite expired or revoked")
    c = db.get(Chat, inv.chat_id)
    return {"token": token, "chat": build_chat_out(db, c, user.id),
            "expires_at": inv.expires_at.isoformat() if inv.expires_at else None,
            "uses_left": (inv.max_uses - inv.uses) if inv.max_uses else None}

@app.post("/api/invites/{token}/accept")
async def accept_invite(token: str, db: Session = Depends(get_db),
                        user: User = Depends(get_current_user)):
    inv = db.scalar(select(InviteLink).where(InviteLink.token == token))
    if not inv: raise HTTPException(404)
    if not _is_invite_active(inv): raise HTTPException(410)
    c = db.get(Chat, inv.chat_id)
    if get_membership(db, c.id, user.id): return build_chat_out(db, c, user.id)
    updated = db.execute(
        update(InviteLink)
        .where(InviteLink.id == inv.id,
               or_(InviteLink.max_uses == None, InviteLink.uses < InviteLink.max_uses),
               InviteLink.is_revoked == False)
        .values(uses=InviteLink.uses + 1)
    ).rowcount
    if not updated:
        db.rollback(); raise HTTPException(410, "Invite limit reached")
    db.add(ChatMember(chat_id=c.id, user_id=user.id, role="subscriber"))
    if c.linked_chat_id and not get_membership(db, c.linked_chat_id, user.id):
        db.add(ChatMember(chat_id=c.linked_chat_id, user_id=user.id, role="member"))
    db.commit()
    await manager.broadcast(c.id, {"type":"member_joined","chat_id":c.id,
                                   "user_id":user.id,"role":"subscriber"})
    return build_chat_out(db, c, user.id)

# ---------- MESSAGES ----------
@app.get("/api/chats/{chat_id}/messages")
def get_messages(chat_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    assert_can_read(db, chat_id, user.id)
    limit = 5000 if is_premium(user) else 500
    return db.scalars(select(Message).where(Message.chat_id == chat_id,
                                            Message.is_deleted == False)
                      .order_by(Message.id.asc()).limit(limit)).all()

@app.post("/api/chats/{chat_id}/messages", response_model=MessageOut)
async def send_message(chat_id: int, data: SendMessageIn,
                       db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    membership = get_membership(db, chat_id, user.id)
    if not can_post_in_chat(c, membership):
        if c.is_channel:
            raise HTTPException(403, "Писать в канал могут только владелец и админы")
        raise HTTPException(403, "Not a member")
    if not (data.text.strip() or data.media_url or data.voice_url):
        raise HTTPException(400, "Empty message")
    if data.media_url and not data.media_url.startswith("/static/uploads/"):
        raise HTTPException(400, "Bad media_url")
    if data.voice_url and not data.voice_url.startswith("/static/uploads/"):
        raise HTTPException(400, "Bad voice_url")

    if data.stars_attached > 0:
        if data.stars_attached > user.stars_balance:
            raise HTTPException(400, "Недостаточно звёзд")
        user.stars_balance -= data.stars_attached
        db.add(Transaction(user_id=user.id, kind="stars_gift",
                           amount=-data.stars_attached, currency="stars",
                           note=f"Прикреплено к сообщению в чате {chat_id}"))

    m = Message(chat_id=chat_id, sender_id=user.id,
                text=data.text or "",
                media_url=data.media_url, media_type=data.media_type,
                thumb_url=data.thumb_url,
                voice_url=data.voice_url, voice_duration=data.voice_duration,
                reply_to_message_id=data.reply_to_message_id,
                source_post_id=data.reply_to_message_id,
                is_channel_post=c.is_channel)
    db.add(m); db.commit(); db.refresh(m)

    await manager.broadcast(chat_id, {
        "type":"message","id":m.id,"chat_id":m.chat_id,"sender_id":m.sender_id,
        "text":m.text,"media_url":m.media_url,"media_type":m.media_type,
        "thumb_url":m.thumb_url,"voice_url":m.voice_url,
        "voice_duration":m.voice_duration,
        "reply_to_message_id":m.reply_to_message_id,
        "is_channel_post":m.is_channel_post,
        "source_channel_id":m.source_channel_id,"source_post_id":m.source_post_id,
        "comment_count":0,"created_at":m.created_at.isoformat(),
        "reactions":[],"stars_attached":data.stars_attached,
    })

    if m.reply_to_message_id:
        sp = db.get(Message, m.reply_to_message_id)
        if sp and sp.is_channel_post:
            sp.comment_count = (sp.comment_count or 0) + 1
            db.commit()
            await manager.broadcast(sp.chat_id, {"type":"comment_count",
                "message_id":sp.id,"count":sp.comment_count})

    if c.is_channel and c.linked_chat_id and c.discussion_auto:
        discussion = db.get(Chat, c.linked_chat_id)
        if discussion:
            anchor = Message(chat_id=discussion.id, sender_id=user.id,
                             text=m.text, media_url=m.media_url,
                             media_type=m.media_type, thumb_url=m.thumb_url,
                             voice_url=m.voice_url, voice_duration=m.voice_duration,
                             source_channel_id=c.id, source_post_id=m.id)
            db.add(anchor); db.commit(); db.refresh(anchor)
            m.source_post_id = anchor.id; db.commit()
            await manager.broadcast(discussion.id, {
                "type":"message","id":anchor.id,"chat_id":discussion.id,
                "sender_id":user.id,"text":anchor.text,
                "media_url":anchor.media_url,"media_type":anchor.media_type,
                "thumb_url":anchor.thumb_url,"voice_url":anchor.voice_url,
                "voice_duration":anchor.voice_duration,
                "is_channel_post":False,"source_channel_id":c.id,
                "source_post_id":m.id,"created_at":anchor.created_at.isoformat(),
                "reactions":[],"comment_count":0,
            })

    db.query(TypingState).filter_by(chat_id=chat_id, user_id=user.id).delete()
    db.commit()
    await manager.broadcast(chat_id, {"type":"typing","user_id":user.id,"active":False})
    return m

@app.patch("/api/messages/{mid}", response_model=MessageOut)
async def edit_message(mid: int, data: MessageEditIn, db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    m = db.get(Message, mid)
    if not m or m.is_deleted: raise HTTPException(404)
    if m.sender_id != user.id and not user.is_admin: raise HTTPException(403)
    m.text = data.text; m.edited_at = datetime.utcnow()
    db.commit(); db.refresh(m)
    await manager.broadcast(m.chat_id, {"type":"message_edit","id":m.id,
                                        "text":m.text,"edited_at":m.edited_at.isoformat()})
    return m

@app.delete("/api/messages/{mid}")
async def delete_message(mid: int, db: Session = Depends(get_db),
                         user: User = Depends(get_current_user)):
    m = db.get(Message, mid)
    if not m: raise HTTPException(404)
    if m.sender_id != user.id and not user.is_admin: raise HTTPException(403)
    m.is_deleted = True; db.commit()
    await manager.broadcast(m.chat_id, {"type":"delete","id":mid})
    return {"ok": True}

@app.get("/api/chats/{chat_id}/search")
def search_messages(chat_id: int, q: str, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    assert_can_read(db, chat_id, user.id)
    rows = db.scalars(select(Message).where(
        Message.chat_id == chat_id, Message.is_deleted == False,
        Message.text.ilike(f"%{q}%")).order_by(Message.id.desc()).limit(50)).all()
    return [{"id": m.id, "text": m.text, "sender_id": m.sender_id,
             "created_at": m.created_at.isoformat()} for m in rows]

@app.post("/api/chats/{chat_id}/read")
async def mark_chat_read(chat_id: int, db: Session = Depends(get_db),
                         user: User = Depends(get_current_user)):
    m = get_membership(db, chat_id, user.id)
    if not m: raise HTTPException(403)
    last_id = db.scalar(select(func.max(Message.id)).where(Message.chat_id == chat_id))
    m.last_read_message_id = last_id; db.commit()
    await manager.broadcast(chat_id, {"type":"read","user_id":user.id,"message_id":last_id})
    return {"ok": True}

@app.get("/api/chats/unread-counts")
def unread_counts(db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    rows = db.execute(select(ChatMember.chat_id, ChatMember.last_read_message_id)
                      .where(ChatMember.user_id == user.id)).all()
    out = {}
    for chat_id, last_read in rows:
        cnt = db.scalar(select(func.count()).select_from(Message).where(
            Message.chat_id == chat_id, Message.is_deleted == False,
            Message.sender_id != user.id,
            Message.id > (last_read or 0))) or 0
        out[chat_id] = cnt
    return out

# ---------- TYPING ----------
@app.post("/api/chats/{chat_id}/typing")
async def set_typing(chat_id: int, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    assert_member(db, chat_id, user.id)
    st = db.scalar(select(TypingState).where(TypingState.chat_id == chat_id,
                                             TypingState.user_id == user.id))
    if st: st.updated_at = datetime.utcnow()
    else: db.add(TypingState(chat_id=chat_id, user_id=user.id))
    db.commit()
    await manager.broadcast(chat_id, {"type":"typing","user_id":user.id,"active":True},
                            exclude_user=user.id)
    return {"ok": True}

@app.get("/api/chats/{chat_id}/typing")
def get_typing(chat_id: int, db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    assert_member(db, chat_id, user.id)
    cutoff = datetime.utcnow() - TYPING_TTL
    db.query(TypingState).filter(TypingState.updated_at < cutoff).delete()
    db.commit()
    rows = db.scalars(select(TypingState).where(
        TypingState.chat_id == chat_id, TypingState.updated_at >= cutoff,
        TypingState.user_id != user.id)).all()
    return [{"user_id": r.user_id} for r in rows]

# ---------- REACTIONS ----------
@app.post("/api/messages/{mid}/reactions")
async def toggle_reaction(mid: int, data: ReactionIn, db: Session = Depends(get_db),
                          user: User = Depends(get_current_user)):
    m = db.get(Message, mid)
    if not m or m.is_deleted: raise HTTPException(404)
    assert_member(db, m.chat_id, user.id)
    existing = db.scalar(select(Reaction).where(Reaction.message_id == mid,
                                                Reaction.user_id == user.id))
    if existing and existing.emoji == data.emoji:
        db.delete(existing); db.commit()
    else:
        if existing: existing.emoji = data.emoji
        else: db.add(Reaction(message_id=mid, user_id=user.id, emoji=data.emoji))
        db.commit()
    reactions = db.scalars(select(Reaction).where(Reaction.message_id == mid)).all()
    summary = [{"emoji": r.emoji, "user_id": r.user_id} for r in reactions]
    await manager.broadcast(m.chat_id, {"type":"reactions","message_id":mid,"reactions":summary})
    return {"reactions": summary}

# ---------- PIN ----------
@app.post("/api/chats/{chat_id}/pin/{mid}")
async def pin_message(chat_id: int, mid: int, db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if not can_post_in_chat(c, get_membership(db, chat_id, user.id)):
        raise HTTPException(403)
    c.pinned_message_id = mid; db.commit()
    await manager.broadcast(chat_id, {"type":"pin","message_id":mid})
    return {"ok": True}

@app.delete("/api/chats/{chat_id}/pin")
async def unpin_message(chat_id: int, db: Session = Depends(get_db),
                        user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if not can_post_in_chat(c, get_membership(db, chat_id, user.id)):
        raise HTTPException(403)
    c.pinned_message_id = None; db.commit()
    await manager.broadcast(chat_id, {"type":"unpin"})
    return {"ok": True}

# ---------- UPLOAD ----------
@app.post("/api/upload")
async def upload_media(file: UploadFile = File(...),
                       user: User = Depends(get_current_user)):
    raw = await file.read()
    try: return save_image(raw, file.content_type or "")
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/upload/voice")
async def upload_voice(file: UploadFile = File(...),
                       user: User = Depends(get_current_user)):
    raw = await file.read()
    if len(raw) > 20 * 1024 * 1024: raise HTTPException(400, "Слишком большой файл")
    if file.content_type not in ("audio/webm","audio/ogg","audio/mp4","audio/mpeg"):
        raise HTTPException(400, "Неподдерживаемый формат")
    ext = {"audio/webm":"webm","audio/ogg":"ogg","audio/mp4":"m4a","audio/mpeg":"mp3"}.get(file.content_type,"webm")
    name = f"voice_{secrets.token_hex(8)}.{ext}"
    Path("static/uploads").mkdir(parents=True, exist_ok=True)
    (Path("static/uploads") / name).write_bytes(raw)
    return {"voice_url": f"/static/uploads/{name}"}

# ---------- WS ----------
@app.websocket("/ws/{chat_id}")
async def ws_chat(ws: WebSocket, chat_id: int, token: str):
    try:
        data = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGO])
        uid = int(data["sub"])
    except (JWTError, KeyError, ValueError):
        await ws.close(code=4401); return
    db = SessionLocal()
    try:
        ok = db.scalar(select(ChatMember).where(ChatMember.chat_id == chat_id,
                                                ChatMember.user_id == uid))
        if not ok:
            await ws.close(code=4403); return
        u = db.get(User, uid)
        if u: u.last_seen = datetime.utcnow(); db.commit()
    finally:
        db.close()
    await manager.connect(chat_id, ws, uid)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(chat_id, ws)
        db = SessionLocal()
        try:
            u = db.get(User, uid)
            if u: u.last_seen = datetime.utcnow(); db.commit()
        finally:
            db.close()

# ---------- ADMIN ----------
@app.get("/api/admin/stats")
def admin_stats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return {"users": db.scalar(select(func.count()).select_from(User)),
            "messages": db.scalar(select(func.count()).select_from(Message)),
            "chats": db.scalar(select(func.count()).select_from(Chat)),
            "banned": db.scalar(select(func.count()).select_from(User).where(User.is_banned == True))}

@app.get("/api/admin/users")
def admin_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return [build_user_out(u, db) for u in db.scalars(select(User)).all()]

@app.get("/api/admin/chats")
def admin_list_chats(db: Session = Depends(get_db),
                     admin: User = Depends(require_admin)):
    return [build_chat_out(db, c, admin.id) for c in db.scalars(select(Chat)).all()]

@app.post("/api/admin/users/{uid}/ban")
def admin_ban(uid: int, ban: bool = True, db: Session = Depends(get_db),
              admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    if u.is_admin: raise HTTPException(400, "Cannot ban admin")
    u.is_banned = ban; db.commit()
    return {"ok": True, "banned": u.is_banned}

@app.post("/api/admin/users/{uid}/verification")
async def admin_set_verification(uid: int, level: str,
                                 db: Session = Depends(get_db),
                                 admin: User = Depends(require_admin)):
    if level not in VALID_VERIFICATIONS: raise HTTPException(400)
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    if u.is_admin: raise HTTPException(400, "Cannot change admin")
    old = u.verification
    if old == level: return {"ok": True, "changed": False}
    u.verification = level
    log_verification(db, "user", uid, u.username, old, level, admin)
    db.commit()
    for cid in db.scalars(select(ChatMember.chat_id).where(ChatMember.user_id == uid)).all():
        await manager.broadcast(cid, {"type":"verification","target_type":"user",
                                      "user_id":uid,"verification":level})
    return {"ok": True, "changed": True}

@app.post("/api/admin/chats/{cid}/verification")
async def admin_set_chat_verification(cid: int, level: str,
                                      db: Session = Depends(get_db),
                                      admin: User = Depends(require_admin)):
    if level not in VALID_VERIFICATIONS: raise HTTPException(400)
    c = db.get(Chat, cid)
    if not c: raise HTTPException(404)
    if not c.is_group: raise HTTPException(400, "Only groups/channels")
    old = c.verification
    if old == level: return {"ok": True, "changed": False}
    c.verification = level
    log_verification(db, "chat", cid, c.title or f"Chat #{cid}", old, level, admin)
    db.commit()
    for uid in db.scalars(select(ChatMember.user_id).where(ChatMember.chat_id == cid)).all():
        for chat_id_of_user in db.scalars(select(ChatMember.chat_id).where(ChatMember.user_id == uid)).all():
            await manager.broadcast(chat_id_of_user, {"type":"chat_verification",
                "chat_id":cid,"verification":level})
    return {"ok": True, "changed": True}

@app.get("/api/admin/verification-log")
def admin_verification_log(target_type: str | None = None, limit: int = 100,
                           offset: int = 0, db: Session = Depends(get_db),
                           admin: User = Depends(require_admin)):
    q = select(VerificationLog).order_by(VerificationLog.created_at.desc())
    if target_type in ("user","chat"): q = q.where(VerificationLog.target_type == target_type)
    return db.scalars(q.limit(limit).offset(offset)).all()

@app.post("/api/admin/users/{uid}/stars/add")
def admin_add_stars(uid: int, data: StarsAddIn, db: Session = Depends(get_db),
                    admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.stars_balance += data.amount
    db.add(Transaction(user_id=uid, kind="admin_stars_add", amount=data.amount,
                       currency="stars", note=f"Начислено @{admin.username}"))
    db.commit()
    return {"ok": True, "balance": u.stars_balance}

@app.post("/api/admin/premium/grant")
async def admin_grant_premium(data: PremiumGrantIn, db: Session = Depends(get_db),
                              admin: User = Depends(require_admin)):
    u = db.scalar(select(User).where(User.username == data.username.lstrip("@")))
    if not u: raise HTTPException(404)
    now = datetime.utcnow()
    base = u.premium_until if u.premium_until and u.premium_until > now else now
    u.premium_until = base + timedelta(days=30 * data.months)
    db.add(Transaction(user_id=u.id, kind="admin_premium_grant",
                       amount=data.months, currency="premium",
                       note=f"Админ @{admin.username}"))
    db.commit()
    await notify(db, u.id, "premium_granted", "⭐ Premium активирован",
                 f"Админ выдал на {data.months} мес.")
    return {"ok": True, "username": u.username,
            "premium_until": u.premium_until.isoformat()}

@app.post("/api/admin/users/{uid}/premium/revoke")
def admin_revoke_premium(uid: int, db: Session = Depends(get_db),
                         admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.premium_until = None; db.commit()
    return {"ok": True}

@app.post("/api/admin/users/{uid}/scam-badge")
def admin_set_scam(uid: int, value: bool = True, db: Session = Depends(get_db),
                   admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.scam_badge = value; u.scam_badge_until = None
    db.commit()
    return {"ok": True}

class TelegramBadgeIn(BaseModel):
    user_id: int
    grant: bool = True

@app.post("/api/creator/telegram-badge")
async def creator_set_telegram_badge(data: TelegramBadgeIn,
                                     db: Session = Depends(get_db),
                                     user: User = Depends(get_current_user)):
    if not user.is_creator:
        raise HTTPException(403, "Только создатель")
    target = db.get(User, data.user_id)
    if not target: raise HTTPException(404)
    if target.is_creator: raise HTTPException(400)
    target.is_admin = data.grant
    db.commit()
    await manager.broadcast(target.id, {"type":"profile","user_id":target.id,
        "username":target.username,"is_admin":target.is_admin,
        "is_creator":target.is_creator,
        "avatar_thumb_url":target.avatar_thumb_url,
        "verification":target.verification,
        "is_premium":is_premium(target),
        "premium_color":target.premium_color,
        "premium_emoji_status":target.premium_emoji_status,
        "scam_badge":target.scam_badge})
    return {"ok": True, "is_admin": target.is_admin}

# ---------- NFT ----------
@app.get("/api/nfts")
def list_nfts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(NFT).order_by(NFT.id)).all()

@app.get("/api/my-nfts")
def my_nfts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(UserNFT).where(UserNFT.user_id == user.id)
                      .order_by(UserNFT.granted_at.desc())).all()

@app.post("/api/admin/nfts")
def admin_create_nft(name: str, image_url: str, collection: str = "",
                     base_price: int = 0, db: Session = Depends(get_db),
                     admin: User = Depends(require_admin)):
    if not image_url.startswith("/static/uploads/"):
        raise HTTPException(400, "Bad image_url")
    n = NFT(name=name, image_url=image_url, collection=collection, base_price=base_price)
    db.add(n); db.commit(); db.refresh(n)
    return n

@app.delete("/api/admin/nfts/{nft_id}")
def admin_delete_nft(nft_id: int, db: Session = Depends(get_db),
                     admin: User = Depends(require_admin)):
    n = db.get(NFT, nft_id)
    if not n: raise HTTPException(404)
    db.delete(n); db.commit()
    return {"ok": True}

@app.get("/api/admin/users/{uid}/nfts")
def admin_user_nfts(uid: int, db: Session = Depends(get_db),
                    admin: User = Depends(require_admin)):
    return db.scalars(select(UserNFT).where(UserNFT.user_id == uid)).all()

@app.get("/api/admin/nfts/{nft_id}/serials")
def admin_nft_serials(nft_id: int, db: Session = Depends(get_db),
                      admin: User = Depends(require_admin)):
    n = db.get(NFT, nft_id)
    if not n: raise HTTPException(404)
    used = sorted(set(db.scalars(select(UserNFT.serial)
                                 .where(UserNFT.nft_id == nft_id)).all()))
    free = []; i = 1
    while len(free) < 50:
        if i not in used: free.append(i)
        i += 1
    return {"nft_id": nft_id, "name": n.name, "base_price": n.base_price,
            "used": used, "free": free, "issued_count": len(used)}

@app.post("/api/admin/nfts/grant")
async def admin_grant_nft(data: NFTGrantIn, db: Session = Depends(get_db),
                          admin: User = Depends(require_admin)):
    u = None
    if data.user_id: u = db.get(User, data.user_id)
    elif data.username:
        u = db.scalar(select(User).where(User.username == data.username.lstrip("@")))
    if not u: raise HTTPException(404, "User not found")
    if u.is_banned: raise HTTPException(400, "User banned")
    n = db.get(NFT, data.nft_id)
    if not n: raise HTTPException(404, "NFT not found")

    if data.auto_serial or data.serial is None:
        used = set(db.scalars(select(UserNFT.serial)
                              .where(UserNFT.nft_id == data.nft_id)).all())
        serial = 1
        while serial in used: serial += 1
    else:
        serial = data.serial
        if db.scalar(select(UserNFT).where(UserNFT.nft_id == data.nft_id,
                                           UserNFT.serial == serial)):
            raise HTTPException(400, f"Серийник #{serial} уже занят")

    item = UserNFT(user_id=u.id, nft_id=n.id, serial=serial,
                   price=data.price, granted_by=admin.id)
    db.add(item); db.commit(); db.refresh(item)
    await notify(db, u.id, "nft_received", "🖼 Вам выдали NFT",
                 f"{n.name} #{serial}",
                 {"nft_id": n.id, "serial": serial})
    return item

@app.delete("/api/admin/user-nfts/{item_id}")
def admin_revoke_nft(item_id: int, db: Session = Depends(get_db),
                     admin: User = Depends(require_admin)):
    it = db.get(UserNFT, item_id)
    if not it: raise HTTPException(404)
    db.query(User).filter(User.worn_nft_id == item_id).update({"worn_nft_id": None})
    db.delete(it); db.commit()
    return {"ok": True}

@app.post("/api/my-nfts/{item_id}/sale")
async def set_nft_for_sale(item_id: int, data: NFTSaleIn,
                           db: Session = Depends(get_db),
                           user: User = Depends(get_current_user)):
    it = db.get(UserNFT, item_id)
    if not it or it.user_id != user.id: raise HTTPException(404)
    it.for_sale = True; it.sale_price = data.price
    db.commit(); db.refresh(it)
    await manager.broadcast(it.user_id, {"type":"nft_sale","item_id":it.id,
                                         "for_sale":True,"sale_price":it.sale_price})
    return it

@app.delete("/api/my-nfts/{item_id}/sale")
async def cancel_nft_sale(item_id: int, db: Session = Depends(get_db),
                          user: User = Depends(get_current_user)):
    it = db.get(UserNFT, item_id)
    if not it or it.user_id != user.id: raise HTTPException(404)
    it.for_sale = False; it.sale_price = None
    db.commit(); db.refresh(it)
    return it

@app.get("/api/nft-marketplace")
def nft_marketplace(db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    items = db.scalars(select(UserNFT).where(UserNFT.for_sale == True)
                       .order_by(UserNFT.sale_price.asc())).all()
    out = []
    for it in items:
        owner = db.get(User, it.user_id)
        out.append({"id": it.id, "nft_id": it.nft_id, "serial": it.serial,
                    "sale_price": it.sale_price,
                    "nft": {"id": it.nft.id, "name": it.nft.name,
                            "image_url": it.nft.image_url,
                            "collection": it.nft.collection},
                    "owner": {"id": owner.id, "username": owner.username},
                    "is_mine": owner.id == user.id})
    return out

@app.post("/api/nft-marketplace/{item_id}/buy")
async def buy_nft(item_id: int, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    it = db.get(UserNFT, item_id)
    if not it: raise HTTPException(404)
    if not it.for_sale or not it.sale_price: raise HTTPException(400)
    if it.user_id == user.id: raise HTTPException(400)
    if user.stars_balance < it.sale_price: raise HTTPException(400, "Недостаточно звёзд")
    seller = db.get(User, it.user_id)
    price = it.sale_price
    user.stars_balance -= price; seller.stars_balance += price
    db.add(Transaction(user_id=user.id, kind="nft_buy", amount=-price,
                       currency="stars", related_user_id=seller.id,
                       note=f"{it.nft.name} #{it.serial}"))
    db.add(Transaction(user_id=seller.id, kind="nft_sell", amount=price,
                       currency="stars", related_user_id=user.id,
                       note=f"{it.nft.name} #{it.serial}"))
    old_owner = it.user_id
    it.user_id = user.id; it.for_sale = False; it.sale_price = None
    it.granted_by = user.id; it.granted_at = datetime.utcnow()
    if seller.worn_nft_id == it.id: seller.worn_nft_id = None
    db.commit(); db.refresh(it)
    await notify(db, seller.id, "nft_sold", "🎉 Ваш NFT купили!",
                 f"@{user.username} купил {it.nft.name} #{it.serial} за {price} ⭐",
                 {"item_id": it.id, "price": price, "buyer": user.username})
    await notify(db, user.id, "nft_bought", "✅ NFT куплен",
                 f"{it.nft.name} #{it.serial} за {price} ⭐",
                 {"item_id": it.id, "price": price})
    return it

@app.post("/api/my-nfts/{item_id}/transfer")
async def transfer_nft(item_id: int, data: NFTTransferIn,
                       db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    it = db.get(UserNFT, item_id)
    if not it or it.user_id != user.id: raise HTTPException(404)
    if it.for_sale: raise HTTPException(400, "Сначала сними с продажи")
    to = db.scalar(select(User).where(User.username == data.to_username.lstrip("@")))
    if not to: raise HTTPException(404)
    if to.id == user.id: raise HTTPException(400)
    if user.stars_balance < NFT_TRANSFER_FEE:
        raise HTTPException(400, f"Нужно {NFT_TRANSFER_FEE} ⭐")
    user.stars_balance -= NFT_TRANSFER_FEE
    db.add(Transaction(user_id=user.id, kind="nft_transfer_fee",
                       amount=-NFT_TRANSFER_FEE, currency="stars",
                       related_user_id=to.id, note="Комиссия за перевод"))
    if user.worn_nft_id == it.id: user.worn_nft_id = None
    it.user_id = to.id; it.granted_by = user.id; it.granted_at = datetime.utcnow()
    db.commit(); db.refresh(it)
    await notify(db, to.id, "nft_received", "🎁 Вам передали NFT",
                 f"@{user.username}: {it.nft.name} #{it.serial}",
                 {"item_id": it.id})
    return it

@app.post("/api/my-nfts/{item_id}/wear")
async def wear_nft(item_id: int, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    it = db.get(UserNFT, item_id)
    if not it or it.user_id != user.id: raise HTTPException(404)
    user.worn_nft_id = it.id; db.commit()
    for cid in db.scalars(select(ChatMember.chat_id)
                          .where(ChatMember.user_id == user.id)).all():
        await manager.broadcast(cid, {"type":"profile","user_id":user.id,
            "username":user.username,"avatar_thumb_url":user.avatar_thumb_url,
            "verification":user.verification,"is_premium":is_premium(user),
            "premium_color":user.premium_color,
            "premium_emoji_status":user.premium_emoji_status,
            "is_admin":user.is_admin,"is_creator":user.is_creator,
            "scam_badge":user.scam_badge})
    return {"ok": True, "worn_nft_id": it.id}

@app.delete("/api/my-nfts/wear")
async def unwear_nft(db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    user.worn_nft_id = None; db.commit()
    for cid in db.scalars(select(ChatMember.chat_id)
                          .where(ChatMember.user_id == user.id)).all():
        await manager.broadcast(cid, {"type":"profile","user_id":user.id,
            "username":user.username,"avatar_thumb_url":user.avatar_thumb_url,
            "verification":user.verification,"is_premium":is_premium(user),
            "premium_color":user.premium_color,
            "premium_emoji_status":user.premium_emoji_status,
            "is_admin":user.is_admin,"is_creator":user.is_creator,
            "scam_badge":user.scam_badge})
    return {"ok": True}

# ---------- PREMIUM ----------
@app.post("/api/premium/buy")
async def premium_buy(data: PremiumBuyIn, db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    now = datetime.utcnow()
    base = user.premium_until if user.premium_until and user.premium_until > now else now
    user.premium_until = base + timedelta(days=30 * data.months)
    db.commit(); db.refresh(user)
    for cid in db.scalars(select(ChatMember.chat_id)
                          .where(ChatMember.user_id == user.id)).all():
        await manager.broadcast(cid, {"type":"profile","user_id":user.id,
            "username":user.username,"avatar_thumb_url":user.avatar_thumb_url,
            "verification":user.verification,"is_premium":True,
            "premium_color":user.premium_color,
            "premium_emoji_status":user.premium_emoji_status,
            "is_admin":user.is_admin,"is_creator":user.is_creator,
            "scam_badge":user.scam_badge})
    return build_user_out(user, db)

@app.patch("/api/premium/customize")
async def premium_customize(data: PremiumColorIn, db: Session = Depends(get_db),
                            user: User = Depends(get_current_user)):
    if not is_premium(user): raise HTTPException(403, "Premium required")
    if data.color not in PREMIUM_COLORS: raise HTTPException(400)
    if data.emoji_status and data.emoji_status not in PREMIUM_EMOJI:
        raise HTTPException(400)
    user.premium_color = data.color
    user.premium_emoji_status = data.emoji_status or None
    db.commit(); db.refresh(user)
    return build_user_out(user, db)

# ---------- STARS / GRAM ----------
@app.post("/api/stars/topup")
def stars_topup(data: StarsTopupIn, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    user.stars_balance += data.amount
    db.add(Transaction(user_id=user.id, kind="stars_topup",
                       amount=data.amount, currency="stars", note="Пополнение"))
    db.commit()
    return {"ok": True, "balance": user.stars_balance}

@app.post("/api/stars/gift")
async def stars_gift(data: dict, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    to_user_id = data.get("to_user_id"); amount = data.get("amount", 0)
    message = data.get("message", "")
    if not amount or amount <= 0: raise HTTPException(400)
    if amount > user.stars_balance: raise HTTPException(400, "Недостаточно звёзд")
    to = db.get(User, to_user_id)
    if not to or to.id == user.id: raise HTTPException(400)
    user.stars_balance -= amount; to.stars_balance += amount
    db.add(Transaction(user_id=user.id, kind="stars_gift", amount=-amount,
                       currency="stars", related_user_id=to.id, note=message))
    db.add(Transaction(user_id=to.id, kind="stars_receive", amount=amount,
                       currency="stars", related_user_id=user.id, note=message))
    db.commit()
    await notify(db, to.id, "stars_received", f"⭐ +{amount} звёзд",
                 f"@{user.username}: {message or 'Без сообщения'}")
    return {"ok": True, "balance": user.stars_balance}

@app.post("/api/convert/stars-to-gram")
def convert_stars_to_gram(data: dict, db: Session = Depends(get_db),
                          user: User = Depends(get_current_user)):
    stars = data.get("stars", 0)
    if stars < 1000: raise HTTPException(400, "Минимум 1000")
    if stars > user.stars_balance: raise HTTPException(400)
    gram = round(stars * 0.013, 4)
    user.stars_balance -= stars; user.gram_balance += gram
    db.add(Transaction(user_id=user.id, kind="stars_withdraw", amount=-stars,
                       currency="stars", note=f"Конвертация в {gram} TON"))
    db.add(Transaction(user_id=user.id, kind="gram_receive", amount=gram,
                       currency="gram", note=f"Из {stars} звёзд"))
    db.commit()
    return {"ok": True, "stars": user.stars_balance, "gram": user.gram_balance}

# ---------- TRANSACTIONS ----------
@app.get("/api/transactions")
def list_transactions(kind: str | None = None, currency: str | None = None,
                      limit: int = 50, offset: int = 0,
                      db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    q = select(Transaction).where(Transaction.user_id == user.id)
    if kind: q = q.where(Transaction.kind == kind)
    if currency in ("stars","gram","premium"): q = q.where(Transaction.currency == currency)
    rows = db.scalars(q.order_by(Transaction.created_at.desc())
                      .limit(limit).offset(offset)).all()
    out = []
    for t in rows:
        related_username = None
        if t.related_user_id:
            ru = db.get(User, t.related_user_id)
            if ru: related_username = ru.username
        out.append({"id": t.id, "kind": t.kind, "amount": t.amount,
                    "currency": t.currency, "related_user_id": t.related_user_id,
                    "related_username": related_username,
                    "note": t.note, "created_at": t.created_at})
    return out

@app.get("/api/transactions/summary")
def transactions_summary(db: Session = Depends(get_db),
                         user: User = Depends(get_current_user)):
    rows = db.execute(select(Transaction.currency, Transaction.kind,
                             func.sum(Transaction.amount))
                      .where(Transaction.user_id == user.id)
                      .group_by(Transaction.currency, Transaction.kind)).all()
    summary = {}
    for currency, kind, total in rows:
        summary.setdefault(currency, {})[kind] = float(total or 0)
    return summary

# ---------- NOTIFICATIONS ----------
@app.get("/api/notifications")
def list_notifications(unread_only: bool = False, limit: int = 50,
                       db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    q = select(Notification).where(Notification.user_id == user.id)
    if unread_only: q = q.where(Notification.is_read == False)
    rows = db.scalars(q.order_by(Notification.created_at.desc()).limit(limit)).all()
    return [{"id": r.id, "kind": r.kind, "title": r.title, "body": r.body,
             "payload": _parse_payload(r.payload), "is_read": r.is_read,
             "created_at": r.created_at} for r in rows]

@app.get("/api/notifications/unread-count")
def unread_count(db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    cnt = db.scalar(select(func.count()).select_from(Notification)
                    .where(Notification.user_id == user.id,
                           Notification.is_read == False)) or 0
    return {"count": cnt}

@app.post("/api/notifications/{nid}/read")
def mark_read(nid: int, db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    n = db.get(Notification, nid)
    if not n or n.user_id != user.id: raise HTTPException(404)
    n.is_read = True; db.commit()
    return {"ok": True}

@app.post("/api/notifications/read-all")
def mark_all_read(db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    db.query(Notification).filter(Notification.user_id == user.id,
                                  Notification.is_read == False).update({"is_read": True})
    db.commit()
    return {"ok": True}

# ---------- DONATIONS ----------
@app.get("/api/donations")
def list_donations(db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    return db.scalars(select(DonationItem).where(DonationItem.is_active == True)
                      .order_by(DonationItem.price_stars)).all()

@app.post("/api/donations/buy")
async def buy_donation(data: dict, db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    code = data.get("item_code")
    item = db.scalar(select(DonationItem).where(DonationItem.code == code))
    if not item or not item.is_active: raise HTTPException(404)
    if user.stars_balance < item.price_stars:
        raise HTTPException(400, f"Недостаточно звёзд: нужно {item.price_stars}")
    if item.code == "scam_badge":
        if user.scam_badge and (user.scam_badge_until is None or user.scam_badge_until > datetime.utcnow()):
            raise HTTPException(400, "У тебя уже есть метка SCAM")
        user.scam_badge = True; user.scam_badge_until = None
    user.stars_balance -= item.price_stars
    db.add(Transaction(user_id=user.id, kind="donation_buy",
                       amount=-item.price_stars, currency="stars",
                       note=f"Покупка: {item.title}"))
    db.add(DonationPurchase(user_id=user.id, item_id=item.id,
                            price_paid=item.price_stars))
    db.commit(); db.refresh(user)
    await notify(db, user.id, "donation_bought", f"{item.icon} {item.title}",
                 f"Списано {item.price_stars} ⭐")
    return {"ok": True, "balance": user.stars_balance}

@app.post("/api/admin/donations")
def admin_create_donation(data: dict, db: Session = Depends(get_db),
                          admin: User = Depends(require_admin)):
    code = data.get("code")
    existing = db.scalar(select(DonationItem).where(DonationItem.code == code))
    if existing:
        existing.title = data.get("title", existing.title)
        existing.description = data.get("description", existing.description)
        existing.price_stars = data.get("price_stars", existing.price_stars)
        existing.icon = data.get("icon", existing.icon)
        db.commit(); db.refresh(existing)
        return existing
    item = DonationItem(code=code, title=data.get("title"),
                        description=data.get("description",""),
                        price_stars=data.get("price_stars"),
                        icon=data.get("icon","🎁"))
    db.add(item); db.commit(); db.refresh(item)
    return item

@app.delete("/api/admin/donations/{item_id}")
def admin_delete_donation(item_id: int, db: Session = Depends(get_db),
                          admin: User = Depends(require_admin)):
    item = db.get(DonationItem, item_id)
    if not item: raise HTTPException(404)
    item.is_active = False; db.commit()
    return {"ok": True}

# ---------- PROMO ----------
@app.post("/api/promo/redeem")
async def redeem_promo(data: PromoRedeemIn, db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    code = data.code.strip().upper()
    p = db.scalar(select(PromoCode).where(PromoCode.code == code))
    if not p: raise HTTPException(404, "Промокод не найден")
    if p.expires_at and p.expires_at < datetime.utcnow():
        raise HTTPException(410, "Промокод истёк")
    if p.max_uses is not None and p.uses >= p.max_uses:
        raise HTTPException(410, "Лимит исчерпан")
    if db.scalar(select(PromoUse).where(PromoUse.code_id == p.id,
                                        PromoUse.user_id == user.id)):
        raise HTTPException(400, "Вы уже использовали этот промокод")
    if p.kind == "stars": user.stars_balance += p.amount
    elif p.kind == "premium":
        now = datetime.utcnow()
        base = user.premium_until if user.premium_until and user.premium_until > now else now
        user.premium_until = base + timedelta(days=30 * p.amount)
    p.uses += 1
    db.add(PromoUse(code_id=p.id, user_id=user.id))
    db.commit()
    await notify(db, user.id, "promo_redeemed", "🎁 Промокод активирован",
                 f"+{p.amount} {'⭐' if p.kind=='stars' else 'мес. Premium'}")
    return {"ok": True, "kind": p.kind, "amount": p.amount}
# ---------- НОВЫЕ ФУНКЦИИ АДМИНКИ ----------

class GramAddIn(BaseModel):
    amount: float

@app.post("/api/admin/users/{uid}/gram/add")
def admin_add_gram(uid: int, data: GramAddIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.gram_balance += data.amount
    db.add(Transaction(user_id=uid, kind="admin_gram_add", amount=data.amount, currency="gram", note=f"Начислено @{admin.username}"))
    db.commit()
    return {"ok": True, "gram_balance": u.gram_balance}

class SecondUsernameIn(BaseModel):
    username: str
    price: int

@app.post("/api/admin/users/{uid}/second-username")
def admin_set_second_username(uid: int, data: SecondUsernameIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.secondary_username = data.username.lstrip("@")
    if data.price > 0:
        u.stars_balance -= data.price
        db.add(Transaction(user_id=uid, kind="buy_username", amount=-data.price, currency="stars", note=f"Покупка юза @{data.username}"))
    db.commit()
    return {"ok": True, "secondary_username": u.secondary_username}

@app.post("/api/admin/chats/{cid}/inflate")
def admin_inflate_chat(cid: int, amount: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    c = db.get(Chat, cid)
    if not c: raise HTTPException(404)
    c.extra_subscribers += amount
    db.commit()
    return {"ok": True, "extra_subscribers": c.extra_subscribers}

class NFTGrantInNew(BaseModel):
    username: str
    serial: int
    model_name: str
    backdrop: str
    price: int = 0

@app.post("/api/admin/nfts/grant-custom")
async def admin_grant_nft_custom(data: NFTGrantInNew, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.scalar(select(User).where(User.username == data.username.lstrip("@")))
    if not u: raise HTTPException(404, "User not found")
    
    # Создаем или берем дефолтный NFT для этого типа
    nft = db.scalar(select(NFT).where(NFT.name == "Custom Gift"))
    if not nft:
        nft = NFT(name="Custom Gift", image_url="/static/uploads/default.png", collection="Gifts")
        db.add(nft); db.commit(); db.refresh(nft)

    item = UserNFT(
        user_id=u.id, nft_id=nft.id, serial=data.serial, 
        price=data.price, granted_by=admin.id,
        model_name=data.model_name, backdrop=data.backdrop
    )
    db.add(item); db.commit(); db.refresh(item)
    await notify(db, u.id, "nft_received", "🖼 Вам выдали NFT", f"Модель: {data.model_name} #{data.serial}")
    return {"ok": True}
