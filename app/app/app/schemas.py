from datetime import datetime
from pydantic import BaseModel, Field

class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=6)

class LoginIn(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    username: str
    is_admin: bool = False
    is_creator: bool = False
    is_banned: bool = False
    verification: str = "none"
    bio: str = ""
    avatar_url: str | None = None
    avatar_thumb_url: str | None = None
    is_premium: bool = False
    premium_until: datetime | None = None
    premium_color: str = "default"
    premium_emoji_status: str | None = None
    stars_balance: int = 0
    gram_balance: float = 0.0
    scam_badge: bool = False
    scam_badge_until: datetime | None = None
    worn_nft: dict | None = None
    last_seen: datetime | None = None
    class Config: from_attributes = True

class ProfileUpdateIn(BaseModel):
    bio: str | None = Field(default=None, max_length=500)
    avatar_url: str | None = None
    avatar_thumb_url: str | None = None

class ReactionOut(BaseModel):
    emoji: str
    user_id: int
    class Config: from_attributes = True

class MessageOut(BaseModel):
    id: int
    chat_id: int
    sender_id: int
    text: str = ""
    media_url: str | None = None
    media_type: str | None = None
    thumb_url: str | None = None
    voice_url: str | None = None
    voice_duration: int | None = None
    is_channel_post: bool = False
    source_channel_id: int | None = None
    source_post_id: int | None = None
    reply_to_message_id: int | None = None
    comment_count: int = 0
    edited_at: datetime | None = None
    created_at: datetime
    reactions: list[ReactionOut] = []
    class Config: from_attributes = True

class SendMessageIn(BaseModel):
    text: str = Field(default="", max_length=4000)
    media_url: str | None = None
    media_type: str | None = None
    thumb_url: str | None = None
    voice_url: str | None = None
    voice_duration: int | None = None
    reply_to_message_id: int | None = None
    stars_attached: int = 0

class MessageEditIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)

class ReactionIn(BaseModel):
    emoji: str = Field(min_length=1, max_length=8)

class ChatOut(BaseModel):
    id: int
    title: str
    is_group: bool
    is_channel: bool = False
    verification: str = "none"
    description: str = ""
    owner_id: int | None = None
    public_slug: str | None = None
    linked_chat_id: int | None = None
    pinned_message_id: int | None = None
    member_count: int = 0
    my_role: str | None = None
    class Config: from_attributes = True

class ChatCreateIn(BaseModel):
    title: str
    is_group: bool = True
    is_channel: bool = False
    description: str = ""
    member_ids: list[int] = []

class ChannelCreateIn(BaseModel):
    title: str = Field(min_length=1, max_length=128)
    description: str = ""
    public_slug: str | None = Field(default=None, max_length=64, pattern=r"^[a-zA-Z0-9_]{3,64}$")

class ChatMemberOut(BaseModel):
    user_id: int
    role: str
    username: str
    verification: str = "none"
    avatar_thumb_url: str | None = None

class InviteCreateIn(BaseModel):
    expires_hours: int | None = Field(default=None, ge=1, le=24*365)
    max_uses: int | None = Field(default=None, ge=1, le=100000)

class InviteOut(BaseModel):
    id: int
    token: str
    chat_id: int
    expires_at: datetime | None
    max_uses: int | None
    uses: int
    is_revoked: bool
    created_at: datetime
    url: str
    is_active: bool
    class Config: from_attributes = True

class NFTOut(BaseModel):
    id: int
    name: str
    image_url: str
    collection: str
    base_price: int
    class Config: from_attributes = True

class UserNFTOut(BaseModel):
    id: int
    user_id: int
    nft_id: int
    serial: int
    price: int
    granted_at: datetime
    for_sale: bool = False
    sale_price: int | None = None
    nft: NFTOut
    class Config: from_attributes = True

class NFTGrantIn(BaseModel):
    user_id: int | None = None
    username: str | None = None
    nft_id: int
    serial: int | None = Field(default=None, ge=1)
    price: int = Field(ge=0)
    auto_serial: bool = False

class NFTSaleIn(BaseModel):
    price: int = Field(ge=1, le=1000000)

class NFTTransferIn(BaseModel):
    to_username: str = Field(min_length=1, max_length=32)

class StarsAddIn(BaseModel):
    amount: int = Field(ge=1, le=1000000)

class StarsTopupIn(BaseModel):
    amount: int = Field(ge=1, le=100000)

class PremiumGrantIn(BaseModel):
    username: str = Field(min_length=1, max_length=32)
    months: int = Field(ge=1, le=36)

class PremiumBuyIn(BaseModel):
    months: int = Field(ge=1, le=12)

class PremiumColorIn(BaseModel):
    color: str = Field(pattern=r"^(default|ocean|sunset|forest|neon|candy|gold)$")
    emoji_status: str | None = Field(default=None, max_length=16)

class PromoRedeemIn(BaseModel):
    code: str = Field(min_length=1, max_length=32)

class NotificationOut(BaseModel):
    id: int
    kind: str
    title: str
    body: str
    payload: dict = {}
    is_read: bool
    created_at: datetime
    class Config: from_attributes = True

class TransactionOut(BaseModel):
    id: int
    kind: str
    amount: float
    currency: str
    related_user_id: int | None
    related_username: str | None = None
    note: str
    created_at: datetime
    class Config: from_attributes = True
