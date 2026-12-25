import os
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, RequireRole, check_ownership
from app.models import (
    Tournament, TournamentParticipant, GoalSubmission,
    VerificationStatus, Player, User, AuditLog,
    FutureTrial, FutureTrialApplication,
)
from app.schemas import (
    TournamentCreate, TournamentOut,
    TournamentParticipantCreate, TournamentParticipantOut,
    FutureTrialCreate, FutureTrialOut,
    FutureTrialApplicationCreate, FutureTrialApplicationOut,
)

router = APIRouter(tags=["Tournaments and Submissions"])

@router.get("/admin/submissions", dependencies=[Depends(RequireRole(["admin"]))])
@router.get("/api/admin/submissions", dependencies=[Depends(RequireRole(["admin"]))])
def admin_get_submissions(db: Session = Depends(get_db)):
    from app.services.media_tickets import preview_url

    subs = db.query(GoalSubmission).order_by(GoalSubmission.id.desc()).all()
    pids = [s.player_id for s in subs if s.player_id]
    p_names = {}
    if pids:
        for p in db.query(Player).filter(Player.id.in_(pids)).all():
            p_names[p.id] = p.full_name
    return [
        {
            "id": s.id,
            "player_id": s.player_id,
            "player_name": p_names.get(s.player_id),
            "video_url": preview_url(s.video_url),
            "is_goal": bool(getattr(s, "is_goal", False)),
            "description": s.description,
            "status": s.status.value if hasattr(s.status, "value") else str(s.status),
            "is_ai_processed": s.is_ai_processed,
            "highlight_url": s.highlight_url,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
        for s in subs
    ]

@router.post("/admin/submissions/{sub_id}/approve", dependencies=[Depends(RequireRole(["admin"]))])
@router.post("/api/admin/submissions/{sub_id}/approve", dependencies=[Depends(RequireRole(["admin"]))])
def admin_approve_submission(sub_id: int, goal: bool = False, db: Session = Depends(get_db)):
    from app.services.media_tickets import moderate_submission
    moderate_submission(db, sub_id, VerificationStatus.APPROVED, is_goal=goal)
    return {"status": "approved", "is_goal": goal}

@router.post("/admin/submissions/{sub_id}/reject", dependencies=[Depends(RequireRole(["admin"]))])
@router.post("/api/admin/submissions/{sub_id}/reject", dependencies=[Depends(RequireRole(["admin"]))])
def admin_reject_submission(sub_id: int, db: Session = Depends(get_db)):
    from app.services.media_tickets import moderate_submission
    moderate_submission(db, sub_id, VerificationStatus.REJECTED, is_goal=False)
    return {"status": "rejected"}


@router.patch("/api/admin/tournaments/{t_id}", dependencies=[Depends(RequireRole(["admin"]))])
def admin_update_tournament(t_id: int, data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.models import AuditLog
    t = db.query(Tournament).filter(Tournament.id == t_id).first()
    if not t:
        raise HTTPException(status_code=404)
        
    # Check frozen
    if t.status in ["completed", "yakunlangan", "Aktiv emas"]:
        if not data.get("emergency_reason"):
            raise HTTPException(status_code=400, detail="Muzlatilgan (yakunlangan) turnirni faqat 'emergency_reason' kõrsatib õzgartiriş mumkin!")
        log = AuditLog(
            admin_id=current_user.id,
            action=f"Muzlatilgan turnir õzgartirildi. Sabab: {data['emergency_reason']}",
            target_entity=f"Tournament_{t_id}"
        )
        db.add(log)
        
    # Example update
    if "status" in data: t.status = data["status"]
    if "name" in data: t.name = data["name"]
    db.commit()
    return {"message": "Muvaffaqiyatli saqlandi", "tournament": t.id}

@router.post("/admin/tournaments", dependencies=[Depends(RequireRole(["admin"]))])
@router.post("/api/admin/tournaments", dependencies=[Depends(RequireRole(["admin"]))])
def admin_create_tournament(data: dict, db: Session = Depends(get_db)):
    from app.models import Tournament
    t = Tournament(
        name=data.get("name", ""),
        description=data.get("description", ""),
        prize=data.get("prize", ""),
        status=data.get("status", "Aktiv"),
        image=data.get("image", ""),
        teams_count=data.get("teams_count", 16),
        start_date=data.get("start_date", ""),
        location=data.get("location", "")
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return t



# --- TOURNAMENT ENDPOINTS ---
from app.schemas import TournamentCreate, TournamentOut, TournamentParticipantCreate, TournamentParticipantOut
from app.models import Tournament, TournamentParticipant

@router.post("/tournaments", response_model=TournamentOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_tournament(tournament_data: TournamentCreate, db: Session = Depends(get_db)):
    tournament = Tournament(**tournament_data.model_dump())
    db.add(tournament)
    db.commit()
    db.refresh(tournament)
    return tournament

@router.get("/tournaments", response_model=list[TournamentOut])
def get_tournaments(db: Session = Depends(get_db)):
    return db.query(Tournament).all()


@router.get("/api/my-tournaments")
def get_my_tournaments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    player_ids = [
        p.id for p in db.query(Player.id).filter(Player.user_id == current_user.id).all()
    ]
    if not player_ids:
        return []
    return (
        db.query(Tournament)
        .join(TournamentParticipant, TournamentParticipant.tournament_id == Tournament.id)
        .filter(TournamentParticipant.player_id.in_(player_ids))
        .distinct()
        .all()
    )

@router.post("/tournaments/{tournament_id}/join", response_model=TournamentParticipantOut)
def join_tournament(tournament_id: int, participant_data: TournamentParticipantCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from sqlalchemy.exc import IntegrityError
    from app.core.security import check_ownership

    tournament = db.get(Tournament, tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Turnir topilmadi")

    player = db.get(Player, participant_data.player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")
    check_ownership(player.user_id, current_user, "o'yinchi")

    existing = db.query(TournamentParticipant).filter(
        TournamentParticipant.tournament_id == tournament_id,
        TournamentParticipant.player_id == participant_data.player_id,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Bu o'yinchi turnirda allaqachon ro'yxatdan o'tgan")

    participant = TournamentParticipant(
        tournament_id=tournament_id,
        player_id=participant_data.player_id
    )
    db.add(participant)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Bu o'yinchi turnirda allaqachon ro'yxatdan o'tgan")
    db.refresh(participant)
    return participant

@router.get("/tournaments/{tournament_id}/participants", response_model=list[TournamentParticipantOut])
def get_tournament_participants(tournament_id: int, db: Session = Depends(get_db)):
    return db.query(TournamentParticipant).filter(TournamentParticipant.tournament_id == tournament_id).all()


# --- FUTURE TRIALS ---
@router.post("/api/trials", response_model=FutureTrialOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_future_trial(
    data: FutureTrialCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deadline = data.application_deadline
    if deadline.tzinfo is not None:
        deadline = deadline.astimezone(timezone.utc).replace(tzinfo=None)
    if deadline <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Ariza muddatini kelajakdagi sana sifatida belgilang")
    if data.min_age is not None and data.max_age is not None and data.min_age > data.max_age:
        raise HTTPException(status_code=400, detail="Minimal yosh maksimal yoshdan katta bo'lishi mumkin emas")

    trial = FutureTrial(
        creator_user_id=current_user.id,
        organization_name=data.organization_name,
        title=data.title,
        description=data.description,
        location=data.location,
        positions=data.positions,
        min_age=data.min_age,
        max_age=data.max_age,
        application_deadline=deadline,
        status="open",
    )
    db.add(trial)
    db.commit()
    db.refresh(trial)
    return trial


@router.get("/api/trials", response_model=list[FutureTrialOut])
def get_future_trials(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    trials = (
        db.query(FutureTrial)
        .filter(FutureTrial.status == "open")
        .filter(FutureTrial.application_deadline > now)
        .order_by(FutureTrial.application_deadline.asc())
        .all()
    )
    return trials


@router.post("/api/trials/{trial_id}/applications", response_model=FutureTrialApplicationOut)
def apply_to_future_trial(
    trial_id: int,
    data: FutureTrialApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trial = db.query(FutureTrial).filter(FutureTrial.id == trial_id).first()
    if not trial or trial.status != "open":
        raise HTTPException(status_code=404, detail="Saralash topilmadi yoki yopilgan")
    if trial.application_deadline <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Saralash uchun ariza muddati tugagan")

    player = db.query(Player).filter(Player.id == data.player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolchi topilmadi")
    check_ownership(player.user_id, current_user, "saralash arizasi")

    if trial.min_age is not None and (player.age is None or player.age < trial.min_age):
        raise HTTPException(status_code=400, detail="Futbolchi minimal yosh talabiga mos emas")
    if trial.max_age is not None and (player.age is None or player.age > trial.max_age):
        raise HTTPException(status_code=400, detail="Futbolchi maksimal yosh talabiga mos emas")

    existing = (
        db.query(FutureTrialApplication)
        .filter(
            FutureTrialApplication.trial_id == trial_id,
            FutureTrialApplication.player_id == player.id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Bu saralashga ariza topshirilgan")

    application = FutureTrialApplication(
        trial_id=trial.id,
        player_id=player.id,
        user_id=current_user.id,
        note=data.note,
        status="pending",
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/api/trials/{trial_id}/applications", response_model=list[FutureTrialApplicationOut], dependencies=[Depends(RequireRole(["admin"]))])
def review_future_trial_applications(trial_id: int, db: Session = Depends(get_db)):
    trial = db.query(FutureTrial).filter(FutureTrial.id == trial_id).first()
    if not trial:
        raise HTTPException(status_code=404, detail="Saralash topilmadi")
    return (
        db.query(FutureTrialApplication)
        .filter(FutureTrialApplication.trial_id == trial_id)
        .order_by(FutureTrialApplication.created_at.desc())
        .all()
    )


@router.patch("/api/trials/applications/{application_id}", response_model=FutureTrialApplicationOut, dependencies=[Depends(RequireRole(["admin"]))])
def review_future_trial_application(application_id: int, data: dict, db: Session = Depends(get_db)):
    application = db.query(FutureTrialApplication).filter(FutureTrialApplication.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Ariza topilmadi")
    status = data.get("status")
    if status not in ("accepted", "rejected"):
        raise HTTPException(status_code=400, detail="Holat accepted yoki rejected bo'lishi kerak")
    application.status = status
    application.review_note = data.get("review_note")
    application.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(application)
    return application


