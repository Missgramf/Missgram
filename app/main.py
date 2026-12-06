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
        "secondary_username": getattr(u, 'secondary_username', None)
    }

def build_chat_out(db: Session, chat: Chat, user_id: int) -> dict:
    count = (db.scalar(select(func.count()).select_from(ChatMember).where(ChatMember.chat_id == chat.id)) or 0) + getattr(chat, 'extra_subscribers', 0)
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
    chat_ids = db.scalars(select(ChatMember.chat_id).where(ChatMember.user_id == user_id)).all()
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
            admin_count = db.scalar(select(func.count()).select_from(User).where(User.is_admin == True))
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
def get_user_profile(uid: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    return build_user_out(u, db)

@app.patch("/api/me/profile")
async def update_my_profile(data: ProfileUpdateIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if data.bio is not None: user.bio = data.bio.strip()
    if data.avatar_url is not None:
        if data.avatar_url and not data.avatar_url.startswith("/static/uploads/"):
            raise HTTPException(400, "Bad avatar_url")
        user.avatar_url = data.avatar_url or None
        user.avatar_thumb_url = data.avatar_thumb_url or None
    db.commit(); db.refresh(user)
    chat_ids = db.scalars(select(ChatMember.chat_id).where(ChatMember.user_id == user.id)).all()
    for cid in chat_ids:
        await manager.broadcast(cid, {"type": "profile", "user_id": user.id, "username": user.username,
            "avatar_thumb_url": user.avatar_thumb_url, "verification": user.verification,
            "is_premium": is_premium(user), "premium_color": user.premium_color,
            "premium_emoji_status": user.premium_emoji_status, "is_admin": user.is_admin, 
            "is_creator": user.is_creator, "scam_badge": user.scam_badge})
    return build_user_out(user, db)

@app.post("/api/me/avatar")
async def upload_my_avatar(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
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
    chats = db.scalars(select(Chat).join(ChatMember).where(ChatMember.user_id == user.id)).all()
    return [build_chat_out(db, c, user.id) for c in chats]

@app.post("/api/chats/direct/{other_id}")
def open_direct(other_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if other_id == user.id: raise HTTPException(400, "Cannot chat with yourself")
    other = db.get(User, other_id)
    if not other: raise HTTPException(404, "User not found")
    sub1 = select(ChatMember.chat_id).where(ChatMember.user_id == user.id)
    sub2 = select(ChatMember.chat_id).where(ChatMember.user_id == other_id)
    existing = db.scalar(select(Chat).join(ChatMember).where(Chat.is_group == False).where(Chat.id.in_(sub1)).where(Chat.id.in_(sub2)))
    if existing: return build_chat_out(db, existing, user.id)
    c = Chat(title="", is_group=False)
    db.add(c); db.flush()
    db.add_all([ChatMember(chat_id=c.id, user_id=user.id, role="member"),
                ChatMember(chat_id=c.id, user_id=other_id, role="member")])
    db.commit()
    return build_chat_out(db, c, user.id)

@app.post("/api/channels")
async def create_channel(data: ChannelCreateIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    slug = data.public_slug.lower() if data.public_slug else None
    if slug and db.scalar(select(Chat).where(func.lower(Chat.public_slug) == slug)):
        raise HTTPException(400, "Slug already taken")
    discussion = Chat(title=f"{data.title} · обсуждение", is_group=True, owner_id=user.id)
    db.add(discussion); db.flush()
    db.add(ChatMember(chat_id=discussion.id, user_id=user.id, role="owner"))
    c = Chat(title=data.title, is_group=True, is_channel=True, description=data.description, owner_id=user.id, public_slug=slug, linked_chat_id=discussion.id)
    db.add(c); db.flush()
    db.add(ChatMember(chat_id=c.id, user_id=user.id, role="owner"))
    db.commit(); db.refresh(c)
    return build_chat_out(db, c, user.id)

# ---------- MESSAGES ----------
@app.get("/api/chats/{chat_id}/messages")
def get_messages(chat_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    assert_can_read(db, chat_id, user.id)
    limit = 5000 if is_premium(user) else 500
    return db.scalars(select(Message).where(Message.chat_id == chat_id, Message.is_deleted == False).order_by(Message.id.asc()).limit(limit)).all()

@app.post("/api/chats/{chat_id}/messages", response_model=MessageOut)
async def send_message(chat_id: int, data: SendMessageIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    c = db.get(Chat, chat_id)
    if not c: raise HTTPException(404)
    if not can_post_in_chat(c, get_membership(db, chat_id, user.id)):
        raise HTTPException(403, "Not a member or channel readonly")
    if not (data.text.strip() or data.media_url or data.voice_url): raise HTTPException(400, "Empty message")

    m = Message(chat_id=chat_id, sender_id=user.id, text=data.text or "", media_url=data.media_url, media_type=data.media_type, thumb_url=data.thumb_url, voice_url=data.voice_url, voice_duration=data.voice_duration, reply_to_message_id=data.reply_to_message_id, source_post_id=data.reply_to_message_id, is_channel_post=c.is_channel)
    db.add(m); db.commit(); db.refresh(m)

    await manager.broadcast(chat_id, {"type":"message","id":m.id,"chat_id":m.chat_id,"sender_id":m.sender_id,"text":m.text,"media_url":m.media_url,"media_type":m.media_type,"thumb_url":m.thumb_url,"voice_url":m.voice_url,"voice_duration":m.voice_duration,"reply_to_message_id":m.reply_to_message_id,"is_channel_post":m.is_channel_post,"source_channel_id":m.source_channel_id,"source_post_id":m.source_post_id,"comment_count":0,"created_at":m.created_at.isoformat(),"reactions":[],"stars_attached":data.stars_attached})
    db.query(TypingState).filter_by(chat_id=chat_id, user_id=user.id).delete(); db.commit()
    await manager.broadcast(chat_id, {"type":"typing","user_id":user.id,"active":False})
    return m

# ---------- ADMIN (ОСНОВНОЕ) ----------
@app.get("/api/admin/stats")
def admin_stats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return {"users": db.scalar(select(func.count()).select_from(User)), "messages": db.scalar(select(func.count()).select_from(Message)), "chats": db.scalar(select(func.count()).select_from(Chat)), "banned": db.scalar(select(func.count()).select_from(User).where(User.is_banned == True))}

@app.get("/api/admin/users")
def admin_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return [build_user_out(u, db) for u in db.scalars(select(User)).all()]

@app.get("/api/admin/chats")
def admin_list_chats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return [build_chat_out(db, c, admin.id) for c in db.scalars(select(Chat)).all()]

@app.post("/api/admin/users/{uid}/ban")
def admin_ban(uid: int, ban: bool = True, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u or u.is_admin: raise HTTPException(400)
    u.is_banned = ban; db.commit()
    return {"ok": True}

class GramAddIn(BaseModel): amount: float
@app.post("/api/admin/users/{uid}/gram/add")
def admin_add_gram(uid: int, data: GramAddIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.gram_balance += data.amount
    db.add(Transaction(user_id=uid, kind="admin_gram_add", amount=data.amount, currency="gram", note=f"Начислено @{admin.username}"))
    db.commit()
    return {"ok": True, "gram_balance": u.gram_balance}

class StarsAddIn(BaseModel): amount: int
@app.post("/api/admin/users/{uid}/stars/add")
def admin_add_stars(uid: int, data: StarsAddIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.stars_balance += data.amount
    db.add(Transaction(user_id=uid, kind="admin_stars_add", amount=data.amount, currency="stars", note=f"Начислено @{admin.username}"))
    db.commit()
    return {"ok": True, "stars_balance": u.stars_balance}

class SecondUsernameIn(BaseModel): username: str; price: int
@app.post("/api/admin/users/{uid}/second-username")
def admin_set_second_username(uid: int, data: SecondUsernameIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404)
    u.secondary_username = data.username.lstrip("@")
    if data.price > 0:
        u.stars_balance -= data.price
        db.add(Transaction(user_id=uid, kind="buy_username", amount=-data.price, currency="stars", note=f"Покупка юза @{data.username}"))
    db.commit()
    return {"ok": True}

@app.post("/api/admin/chats/{cid}/inflate")
def admin_inflate_chat(cid: int, amount: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    c = db.get(Chat, cid)
    if not c: raise HTTPException(404)
    c.extra_subscribers += amount
    db.commit()
    return {"ok": True}

class NFTGrantInNew(BaseModel): username: str; serial: int; model_name: str; backdrop: str; price: int = 0
@app.post("/api/admin/nfts/grant-custom")
async def admin_grant_nft_custom(data: NFTGrantInNew, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.scalar(select(User).where(User.username == data.username.lstrip("@")))
    if not u: raise HTTPException(404, "User not found")
    nft = db.scalar(select(NFT).where(NFT.name == "Custom Gift"))
    if not nft:
        nft = NFT(name="Custom Gift", image_url="/static/uploads/default.png", collection="Gifts")
        db.add(nft); db.commit(); db.refresh(nft)
    item = UserNFT(user_id=u.id, nft_id=nft.id, serial=data.serial, price=data.price, granted_by=admin.id, model_name=data.model_name, backdrop=data.backdrop)
    db.add(item); db.commit(); db.refresh(item)
    await notify(db, u.id, "nft_received", "🖼 Вам выдали NFT", f"Модель: {data.model_name} #{data.serial}")
    return {"ok": True}

class PremiumGrantIn(BaseModel): username: str; months: int
@app.post("/api/admin/premium/grant")
async def admin_grant_premium(data: PremiumGrantIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.scalar(select(User).where(User.username == data.username.lstrip("@")))
    if not u: raise HTTPException(404)
    now = datetime.utcnow()
    base = u.premium_until if u.premium_until and u.premium_until > now else now
    u.premium_until = base + timedelta(days=30 * data.months)
    db.commit()
    return {"ok": True}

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
        if not db.scalar(select(ChatMember).where(ChatMember.chat_id == chat_id, ChatMember.user_id == uid)):
            await ws.close(code=4403); return
    finally: db.close()
    await manager.connect(chat_id, ws, uid)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect: manager.disconnect(chat_id, ws)
