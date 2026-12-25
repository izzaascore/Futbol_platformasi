import re
from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator, model_validator
from datetime import datetime, timezone
from app.models.models import VerificationStatus, UserRole, UserStatus

class UserBase(BaseModel):
    first_name: str
    last_name: str
    age: int | None = None
    address: str | None = None
    email: str | None = None
    phone: str | None = None

class TelegramAuthRequest(BaseModel):
    id: int
    first_name: str
    last_name: str | None = None
    username: str | None = None
    photo_url: str | None = None
    init_data: str | None = None

class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.PLAYER
    kyc_document_url: str | None = None
    profile_image: str | None = None
    # Player fields
    city: str | None = None
    position: str | None = None
    height: int | None = None
    weight: int | None = None
    preferred_foot: str | None = None
    team: str | None = None
    video_link: str | None = None
    # Scout fields
    organization: str | None = None
    license_url: str | None = None

class UserLogin(BaseModel):
    identifier: str | None = None
    firstName: str | None = None
    lastName: str | None = None
    password: str

class UserOut(UserBase):
    id: int
    telegram_id: int | None = None
    role: UserRole
    status: UserStatus
    kyc_document_url: str | None = None
    profile_image: str | None = None
    discipline_score: int = 100
    streak: int = 0
    hardcore_mode: bool = False
    last_training_date: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserProfileImageUpdate(BaseModel):
    profile_image: str

class UserVideoBase(BaseModel):
    video_url: str
    title: str | None = None
    duration: str | None = "00:00"
    telegram_file_id: str | None = None
    is_ai_processed: bool = False
    highlight_url: str | None = None

class UserVideoOut(UserVideoBase):
    id: int
    user_id: int
    status: VerificationStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PlayerBase(BaseModel):
    telegram_id: int | None = None
    full_name: str
    age: int | None = None
    city: str | None = None
    position: str | None = None
    preferred_foot: str | None = None
    team: str | None = None
    photo_url: str | None = None
    user_id: int | None = None
    goals_claimed: int = 0
    height: int | None = None
    weight: int | None = None
    pass_accuracy: int | None = None
    sprint_speed: float | None = None
    stamina: int | None = None
    
    # Psixologik va Jismoniy baholar
    mental_score: int = 50
    physical_discipline_score: int = 50
    # Karyera Jamg'armasi
    fund_goal: int = 0
    fund_raised: int = 0
    fund_description: str | None = None
    
    # B2B & Analytics
    academy_id: int | None = None
    xg_total: float = 0.0
    xa_total: float = 0.0
    top_speed_kmh: float = 0.0
    distance_covered_km: float = 0.0

class CareerHistoryBase(BaseModel):
    team_name: str
    start_year: int
    end_year: int | None = None
    matches_played: int = 0
    goals: int = 0
    assists: int = 0
    trophies: str | None = None

class CareerHistoryCreate(CareerHistoryBase):
    pass

class CareerHistoryOut(CareerHistoryBase):
    id: int
    player_id: int

    model_config = ConfigDict(from_attributes=True)

class PlayerCreate(PlayerBase):
    pass

class BadgeBase(BaseModel):
    name: str
    description: str
    icon_url: str

class BadgeOut(BadgeBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class PlayerBadgeOut(BaseModel):
    id: int
    badge: BadgeOut
    earned_at: datetime
    model_config = ConfigDict(from_attributes=True)

class RecoveryLogOut(BaseModel):
    id: int
    log_date: datetime
    sleep_hours: float
    water_liters: float
    ai_feedback: str | None = None
    model_config = ConfigDict(from_attributes=True)

class MentalTestResultOut(BaseModel):
    id: int
    test_name: str
    score: int
    ai_analysis: str | None = None
    taken_at: datetime
    model_config = ConfigDict(from_attributes=True)

class PlayerOut(PlayerBase):
    id: int
    goals_verified: int
    rating: int = 0
    ovr: int = 0
    career_history: list[CareerHistoryOut] = []
    badges: list[PlayerBadgeOut] = []
    recovery_logs: list[RecoveryLogOut] = []
    mental_tests: list[MentalTestResultOut] = []

    model_config = ConfigDict(from_attributes=True)


class PlayerPublic(BaseModel):
    """Ochiq /players javobi: shaxsiy telegram_id, user_id va telefon raqamlarisiz."""
    id: int
    full_name: str
    age: int | None = None
    city: str | None = None
    position: str | None = None
    height: int | None = None
    weight: int | None = None
    preferred_foot: str | None = None
    team: str | None = None
    photo_url: str | None = None
    goals_verified: int = 0
    rating: int = 0
    ovr: int = 0
    pass_accuracy: int | None = None
    sprint_speed: float | None = None
    stamina: int | None = None
    dribbling: int | None = None
    shooting: int | None = None
    defending: int | None = None

    model_config = ConfigDict(from_attributes=True)


class GoalSubmissionCreate(BaseModel):
    video_url: str
    description: str | None = None
    is_ai_processed: bool = False
    highlight_url: str | None = None


class GoalSubmissionOut(GoalSubmissionCreate):
    id: int
    player_id: int
    status: VerificationStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- SCOUT SCHEMAS ---
class ScoutBase(BaseModel):
    full_name: str
    organization: str | None = None
    contact_info: str | None = None
    is_pro: bool = False

class ScoutCreate(ScoutBase):
    pass

class ScoutOut(ScoutBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- SCOUT INVITATION SCHEMAS ---
class ScoutInvitationCreate(BaseModel):
    player_id: int
    club_name: str
    title: str = "Rasmiy Ko'rikka Taklifnoma"
    tryout_date: str
    location: str
    message: str
    contact_phone: str | None = None

class ScoutInvitationOut(BaseModel):
    id: int
    scout_id: int
    player_id: int
    club_name: str
    title: str
    tryout_date: str
    location: str
    message: str
    contact_phone: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- TOURNAMENT SCHEMAS ---
class TournamentBase(BaseModel):
    name: str
    description: str | None = None
    prize: str | None = None
    status: str = "upcoming"

class TournamentCreate(TournamentBase):
    pass

class TournamentOut(TournamentBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TournamentParticipantCreate(BaseModel):
    player_id: int

class TournamentParticipantOut(BaseModel):
    id: int
    tournament_id: int
    player_id: int
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- MATCH SCHEMAS ---
class MatchEventBase(BaseModel):
    minute: str
    event_type: str
    description: str | None = None
    team: str
    player_id: int | None = None
    related_player_id: int | None = None

class MatchEventCreate(MatchEventBase):
    pass

class MatchEventOut(MatchEventBase):
    id: int
    match_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PlayerMatchStatBase(BaseModel):
    player_id: int
    rating: float = 6.0
    passes: int = 0
    saves: int = 0
    tackles: int = 0
    goals: int = 0
    assists: int = 0

class PlayerMatchStatOut(PlayerMatchStatBase):
    id: int
    match_id: int

    model_config = ConfigDict(from_attributes=True)


class MatchBase(BaseModel):
    tournament_id: int | None = None
    home_team: str
    away_team: str
    home_score: int = 0
    away_score: int = 0
    status: str = "scheduled"
    current_minute: str | None = None
    start_time: datetime | None = None
    home_formation: str | None = "4-3-3"
    away_formation: str | None = "4-3-3"
    possession_home: int = 50
    possession_away: int = 50
    shots_on_target_home: int = 0
    shots_on_target_away: int = 0
    corners_home: int = 0
    corners_away: int = 0
    fouls_home: int = 0
    fouls_away: int = 0

class MatchCreate(MatchBase):
    pass

class MatchOut(MatchBase):
    id: int
    created_at: datetime
    events: list[MatchEventOut] = []
    player_stats: list[PlayerMatchStatOut] = []

    model_config = ConfigDict(from_attributes=True)

# --- DAILY DRILLS SCHEMAS ---
class DailyDrillBase(BaseModel):
    title: str
    description: str
    duration: str | None = None
    animation_url: str | None = None
    dos: str | None = None
    donts: str | None = None

class DailyDrillOut(DailyDrillBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- NEW SCHEMAS FOR ADDED FEATURES ---

class ScoutReportBase(BaseModel):
    player_id: int
    report_text: str
    is_hidden: bool = True

class ScoutReportCreate(ScoutReportBase):
    pass

class ScoutReportOut(ScoutReportBase):
    id: int
    scout_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ShowcaseEventBase(BaseModel):
    title: str
    description: str
    location: str
    event_date: datetime
    stream_url: str | None = None

class ShowcaseEventCreate(ShowcaseEventBase):
    pass

class ShowcaseEventOut(ShowcaseEventBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class VideoBattleBase(BaseModel):
    title: str
    description: str
    is_active: bool = True

class VideoBattleCreate(VideoBattleBase):
    pass

class VideoBattleOut(VideoBattleBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class VideoBattleEntryBase(BaseModel):
    battle_id: int
    player_id: int
    video_url: str

class VideoBattleEntryCreate(VideoBattleEntryBase):
    pass

class VideoBattleEntryOut(VideoBattleEntryBase):
    id: int
    votes: int
    created_at: datetime
    player: PlayerOut | None = None

    model_config = ConfigDict(from_attributes=True)

class RefereeBase(BaseModel):
    name: str
    rating: float = 0.0
    rating_count: int = 0

class RefereeCreate(RefereeBase):
    pass

class RefereeOut(RefereeBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class AcademyBase(BaseModel):
    name: str
    subdomain: str | None = None
    location: str
    rating: float = 0.0
    rating_count: int = 0

class AcademyCreate(AcademyBase):
    pass

class AcademyOut(AcademyBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class FanTokenInvestmentBase(BaseModel):
    player_id: int
    amount_invested: float
    equity_percentage: float

class FanTokenInvestmentCreate(FanTokenInvestmentBase):
    pass

class FanTokenInvestmentOut(FanTokenInvestmentBase):
    id: int
    investor_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TournamentCreate(BaseModel):
    name: str
    description: str | None = None
    prize: str | None = None
    status: str | None = "Aktiv"
    image: str | None = None
    teams_count: int = 16
    start_date: str | None = None
    location: str | None = None
    
class TournamentOut(TournamentCreate):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class FutureTrialCreate(BaseModel):
    organization_name: str = Field(min_length=2, max_length=150)
    title: str = Field(min_length=3, max_length=150)
    description: str | None = Field(default=None, max_length=3000)
    location: str = Field(min_length=2, max_length=150)
    positions: str = Field(default="Ixtiyoriy", max_length=255)
    min_age: int | None = Field(default=None, ge=6, le=40)
    max_age: int | None = Field(default=None, ge=6, le=50)
    application_deadline: datetime


class FutureTrialOut(FutureTrialCreate):
    id: int
    creator_user_id: int
    status: str
    created_at: datetime
    cancelled_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class FutureTrialApplicationCreate(BaseModel):
    player_id: int = Field(gt=0)
    note: str | None = Field(default=None, max_length=1000)


class FutureTrialApplicationOut(BaseModel):
    id: int
    trial_id: int
    player_id: int
    user_id: int
    note: str | None = None
    status: str
    review_note: str | None = None
    created_at: datetime
    reviewed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)



# --- AI PRE-MATCH PREDICTION & SOS MATCHMAKER SCHEMAS ---

class MatchPredictionCreate(BaseModel):
    predicted_home_score: int = Field(ge=0, le=50)
    predicted_away_score: int = Field(ge=0, le=50)

class MatchPredictionOut(BaseModel):
    id: int
    match_id: int
    user_id: int
    predicted_home_score: int
    predicted_away_score: int
    points_awarded: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PreMatchAnalysisOut(BaseModel):
    match_id: int
    home_team: str
    away_team: str
    insufficient_data: bool = False
    win_probability_home: int = 0
    draw_probability: int = 0
    win_probability_away: int = 0
    home_attack_rating: int = 0
    away_attack_rating: int = 0
    home_defense_rating: int = 0
    away_defense_rating: int = 0
    ai_tactical_breakdown: str
    community_votes: dict

    @model_validator(mode="after")
    def sync_insufficient_data_flag(self):
        if (
            self.win_probability_home == 0
            and self.draw_probability == 0
            and self.win_probability_away == 0
        ):
            self.insufficient_data = True
            if "yetarli" not in (self.ai_tactical_breakdown or "").lower():
                self.ai_tactical_breakdown = (
                    f"{self.home_team} va {self.away_team} jamoalari bo'yicha tasdiqlangan tarixiy o'yin statistikasi yetarli emas."
                )
        return self

class CalloutResponseCreate(BaseModel):
    note: str | None = Field(default=None, max_length=255)

class CalloutResponseOut(BaseModel):
    id: int
    callout_id: int
    user_id: int
    note: str | None = None
    status: str
    created_at: datetime
    applicant_name: str | None = None

    model_config = ConfigDict(from_attributes=True)

class CalloutApplicationDecision(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_decision(cls, value: str) -> str:
        if value not in {"accepted", "rejected"}:
            raise ValueError("Ariza holati accepted yoki rejected bo‘lishi kerak")
        return value

class MatchCalloutCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    city: str = Field(min_length=2, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    stadium_name: str = Field(min_length=2, max_length=150)
    match_time: str | None = Field(default=None, max_length=100)
    match_at: datetime | None = None
    players_needed: int = Field(default=1, ge=1, le=50)
    position_needed: str = Field(default="Ixtiyoriy", min_length=2, max_length=50)
    price_per_person: int = Field(default=0, ge=0)

    @field_validator("match_at")
    @classmethod
    def normalize_match_at(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("match_at vaqt zonasini o‘z ichiga olishi kerak")
        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def require_match_time(self):
        if not self.match_time and self.match_at is None:
            raise ValueError("match_time yoki vaqt zonasi ko‘rsatilgan match_at talab qilinadi")
        return self

class MatchCalloutOut(BaseModel):
    id: int
    creator_id: int
    title: str
    city: str
    district: str | None = None
    stadium_name: str
    match_time: str
    match_at: datetime | None = None
    players_needed: int
    position_needed: str
    price_per_person: int
    status: str
    created_at: datetime
    joined_count: int = 0
    pending_count: int = 0

    model_config = ConfigDict(from_attributes=True)

    @field_serializer("match_at")
    def serialize_match_at(self, value: datetime | None) -> str | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            value = value.replace(tzinfo=timezone.utc)
        else:
            value = value.astimezone(timezone.utc)
        return value.isoformat().replace("+00:00", "Z")


class StadiumCreate(BaseModel):
    name: str
    region: str = "Farg'ona"
    district: str | None = None
    address: str | None = None
    latitude: float
    longitude: float
    price_per_hour: int = 150000
    turf_type: str = "Sun'iy maysa (FIFA Quality)"
    has_lights: bool = True
    is_indoor: bool = False
    phone_number: str
    image_url: str | None = None
    rating: float = 4.8
    features: str | None = "Dush, Kiyinish xonasi, Avtoturargoh, Qahvaxona"


class StadiumOut(BaseModel):
    id: int
    name: str
    region: str
    district: str | None = None
    address: str | None = None
    latitude: float
    longitude: float
    price_per_hour: int
    turf_type: str
    has_lights: bool
    is_indoor: bool
    phone_number: str
    image_url: str | None = None
    rating: float
    features: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeedbackCreate(BaseModel):
    text: str = Field(min_length=3, max_length=15000000)
    page: str | None = Field(default=None, max_length=100)

    @field_validator("text")
    @classmethod
    def clean_text(cls, v: str) -> str:
        v = v.strip()
        words = [w for w in v.split() if w]
        if len(v) < 3:
            raise ValueError("Fikr juda qisqa")
        if len(words) > 1000000:
            raise ValueError("Fikr ko'pi bilan 1 000 000 ta so'zdan iborat bo'lishi kerak")
        return v


class BotFeedbackCreate(BaseModel):
    text: str = Field(min_length=3, max_length=15000000)
    telegram_id: int | None = None
