"""Notifications, Direct Messages, and Global Search API."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import (
    Academy,
    DirectMessage,
    FutureTrial,
    Notification,
    Player,
    Stadium,
    Tournament,
    User,
)
from app.schemas.schemas import PlayerPublic

router = APIRouter(tags=["Notifications, Messages and Search"])


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: str
    title: str
    body: str
    is_read: bool
    created_at: datetime


class DirectMessageCreate(BaseModel):
    recipient_id: int
    body: str = Field(min_length=1, max_length=2000)


class DirectMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender_id: int
    recipient_id: int
    body: str
    is_read: bool
    created_at: datetime


# --- NOTIFICATIONS ---

@router.get("/api/notifications", response_model=list[NotificationOut])
def list_notifications(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    unread_only: bool = False,
    limit: Annotated[int, Query(ge=1, le=100)] = 30,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    q = db.query(Notification).filter(Notification.user_id == current_user.id)
    if unread_only:
        q = q.filter(Notification.is_read == False)  # noqa: E712
    return q.order_by(Notification.id.desc()).offset(offset).limit(limit).all()


@router.patch("/api/notifications/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(
    notification_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    notif = db.get(Notification, notification_id)
    if not notif:
        raise HTTPException(status_code=404, detail="Bildirishnoma topilmadi")
    if notif.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Ruxsat yo'q")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return notif


# --- DIRECT MESSAGES ---

@router.post("/api/messages", response_model=DirectMessageOut)
def send_direct_message(
    data: DirectMessageCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    if data.recipient_id == current_user.id:
        raise HTTPException(status_code=400, detail="O'zingizga xabar yubora olmaysiz")
    recipient = db.get(User, data.recipient_id)
    if not recipient:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    clean_body = data.body.strip()
    if not clean_body:
        raise HTTPException(status_code=400, detail="Xabar bo'sh bo'lishi mumkin emas")

    msg = DirectMessage(
        sender_id=current_user.id,
        recipient_id=data.recipient_id,
        body=clean_body,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


@router.get("/api/messages/with/{peer_id}", response_model=list[DirectMessageOut])
def get_conversation(
    peer_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return (
        db.query(DirectMessage)
        .filter(
            or_(
                and_(DirectMessage.sender_id == current_user.id, DirectMessage.recipient_id == peer_id),
                and_(DirectMessage.sender_id == peer_id, DirectMessage.recipient_id == current_user.id),
            )
        )
        .order_by(DirectMessage.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )


# --- GLOBAL SEARCH (public fields only) ---

@router.get("/api/search")
def global_search(
    q: Annotated[str, Query(min_length=2, max_length=80)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
):
    term = f"%{q.strip()}%"
    players = (
        db.query(Player)
        .filter(or_(Player.full_name.ilike(term), Player.city.ilike(term), Player.position.ilike(term)))
        .limit(limit)
        .all()
    )
    academies = (
        db.query(Academy)
        .filter(or_(Academy.name.ilike(term), Academy.location.ilike(term)))
        .limit(limit)
        .all()
    )
    tournaments = (
        db.query(Tournament)
        .filter(Tournament.name.ilike(term))
        .limit(limit)
        .all()
    )
    stadiums = (
        db.query(Stadium)
        .filter(or_(Stadium.name.ilike(term), Stadium.region.ilike(term)))
        .limit(limit)
        .all()
    )
    trials = (
        db.query(FutureTrial)
        .filter(
            FutureTrial.status == "open",
            or_(FutureTrial.title.ilike(term), FutureTrial.organization_name.ilike(term)),
        )
        .limit(limit)
        .all()
    )
    return {
        "players": [PlayerPublic.model_validate(p).model_dump() for p in players],
        "academies": [{"id": a.id, "name": a.name, "location": a.location, "rating": a.rating} for a in academies],
        "tournaments": [{"id": t.id, "name": t.name, "location": t.location, "start_date": t.start_date} for t in tournaments],
        "stadiums": [{"id": s.id, "name": s.name, "region": s.region, "district": s.district} for s in stadiums],
        "trials": [{"id": tr.id, "title": tr.title, "organization_name": tr.organization_name} for tr in trials],
    }
