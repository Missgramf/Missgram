import io
import uuid
from pathlib import Path
from PIL import Image

UPLOAD_DIR = Path("static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

THUMB_MAX = (320, 320)
AVATAR_MAX = (256, 256)
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_IMAGE = {"image/jpeg", "image/png", "image/gif", "image/webp"}

def save_image(raw: bytes, content_type: str) -> dict:
    if content_type not in ALLOWED_IMAGE:
        raise ValueError("Unsupported image type")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ValueError("File too large (max 10 MB)")

    ext = {"image/jpeg": "jpg", "image/png": "png", "image/gif": "gif", "image/webp": "webp"}[content_type]
    name = uuid.uuid4().hex
    orig_path = UPLOAD_DIR / f"{name}.{ext}"
    thumb_path = UPLOAD_DIR / f"{name}_thumb.webp"

    orig_path.write_bytes(raw)

    try:
        img = Image.open(io.BytesIO(raw))
        if getattr(img, "is_animated", False):
            img.seek(0)
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA")
        img.thumbnail(THUMB_MAX)
        img.save(thumb_path, "WEBP", quality=80)
    except Exception:
        thumb_path = orig_path

    return {
        "media_url": f"/static/uploads/{orig_path.name}",
        "thumb_url": f"/static/uploads/{thumb_path.name}",
        "media_type": "image",
    }

def save_avatar(raw: bytes, content_type: str) -> dict:
    if content_type not in ALLOWED_IMAGE:
        raise ValueError("Unsupported image type")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ValueError("File too large (max 10 MB)")

    ext = {"image/jpeg": "jpg", "image/png": "png", "image/gif": "gif", "image/webp": "webp"}[content_type]
    name = f"avatar_{uuid.uuid4().hex}"
    orig_path = UPLOAD_DIR / f"{name}.{ext}"
    thumb_path = UPLOAD_DIR / f"{name}_thumb.webp"

    orig_path.write_bytes(raw)

    try:
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side))
        img.thumbnail(AVATAR_MAX)
        img.save(thumb_path, "WEBP", quality=85)
    except Exception:
        thumb_path = orig_path

    return {
        "avatar_url": f"/static/uploads/{orig_path.name}",
        "avatar_thumb_url": f"/static/uploads/{thumb_path.name}",
  }
