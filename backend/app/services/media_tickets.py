"""Signed private media preview tickets and shared moderation helper (stdlib only)."""

import base64
import hashlib
import hmac
import time

from fastapi import HTTPException

from app.core.security import SECRET_KEY
from app.models import GoalSubmission, Player, UserVideo, VerificationStatus

_TICKET_TTL_SECONDS = 900  # 15 minutes
_TICKET_SALT = b"private-media-v1"


def _sign_payload(payload: bytes) -> str:
    key = hmac.new(SECRET_KEY.encode("utf-8"), _TICKET_SALT, hashlib.sha256).digest()
    return hmac.new(key, payload, hashlib.sha256).hexdigest()


def create_preview_ticket(url: str) -> str:
    ts = str(int(time.time())).encode("ascii")
    raw_url = base64.urlsafe_b64encode(url.encode("utf-8")).rstrip(b"=")
    payload = raw_url + b"." + ts
    sig = _sign_payload(payload)
    return f"{raw_url.decode('ascii')}.{ts.decode('ascii')}.{sig}"


def verify_preview_ticket(ticket: str | None, max_age: int = _TICKET_TTL_SECONDS) -> str | None:
    if not ticket:
        return None
    parts = ticket.split(".")
    if len(parts) != 3:
        return None
    raw_url_str, ts_str, sig = parts
    try:
        ts = int(ts_str)
    except ValueError:
        return None
    if int(time.time()) - ts > max_age or ts > int(time.time()) + 60:
        return None
    payload = f"{raw_url_str}.{ts_str}".encode("ascii")
    expected = _sign_payload(payload)
    if not hmac.compare_digest(sig, expected):
        return None
    padded = raw_url_str + "=" * (-len(raw_url_str) % 4)
    try:
        return base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8")
    except Exception:
        return None


def preview_url(url: str | None) -> str | None:
    if url and url.startswith(("/uploads/videos/", "/api/media/telegram/")):
        return f"{url}?preview={create_preview_ticket(url)}"
    return url


def authorize_private_media(db, url: str, ticket: str | None) -> None:
    sub_q = db.query(GoalSubmission).filter_by(video_url=url)
    vid_q = db.query(UserVideo).filter_by(video_url=url)
    if (
        sub_q.filter_by(status=VerificationStatus.APPROVED).first()
        or vid_q.filter_by(status=VerificationStatus.APPROVED).first()
    ):
        return
    if verify_preview_ticket(ticket) == url and (sub_q.first() or vid_q.first()):
        return
    raise HTTPException(status_code=404, detail="Video topilmadi")


def moderate_submission(db, sub_id: int, status: VerificationStatus, is_goal: bool = False):
    sub = db.query(GoalSubmission).filter_by(id=sub_id).with_for_update().first()
    if not sub:
        raise HTTPException(status_code=404, detail="Ariza topilmadi")
    was_counted_goal = int(bool(sub.is_goal) and sub.status == VerificationStatus.APPROVED)
    sub.status = status
    sub.is_goal = bool(is_goal) and status == VerificationStatus.APPROVED
    if sub.video_id:
        video = db.get(UserVideo, sub.video_id)
        if video:
            video.status = status
    player = db.query(Player).filter_by(id=sub.player_id).with_for_update().one()
    player.goals_verified = max(0, player.goals_verified + int(sub.is_goal) - was_counted_goal)
    db.commit()
    return sub
