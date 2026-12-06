"""SQLite schema v1. Future changes must use explicit numbered migrations."""
from datetime import datetime, timezone
from sqlalchemy import create_engine, event, String, Text, Integer, Float, Boolean, ForeignKey, CheckConstraint, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

def now():
    return datetime.now(timezone.utc).isoformat()

class Base(DeclarativeBase):
    pass

class Site(Base):
    __tablename__ = 'sites'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    locations: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(default=now)
    updated_at: Mapped[str] = mapped_column(default=now, onupdate=now)

class Setting(Base):
    __tablename__ = 'settings'
    id: Mapped[int] = mapped_column(primary_key=True)
    values: Mapped[dict] = mapped_column(JSON)
    updated_at: Mapped[str] = mapped_column(default=now, onupdate=now)

class Inspection(Base):
    __tablename__ = 'inspections'
    __table_args__ = (CheckConstraint("outcome IN ('Pending Review','Inconclusive','Verified Compliant','Verified Non-Compliant')"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    request_key: Mapped[str] = mapped_column(String(80), unique=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[str] = mapped_column(default=now, index=True)
    updated_at: Mapped[str] = mapped_column(default=now, onupdate=now)
    saved: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    site_id: Mapped[int] = mapped_column(ForeignKey('sites.id'))
    site_name: Mapped[str] = mapped_column(String(120))
    location: Mapped[str] = mapped_column(String(120))
    notes: Mapped[str] = mapped_column(Text, default='')
    config: Mapped[dict] = mapped_column(JSON)
    model_version: Mapped[str] = mapped_column(String(120))
    model_sha256: Mapped[str] = mapped_column(String(64))
    confidence: Mapped[float] = mapped_column(Float)
    inference_ms: Mapped[float] = mapped_column(Float)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    original: Mapped[str] = mapped_column(String(80))
    annotated: Mapped[str] = mapped_column(String(80))
    ai_assessment: Mapped[str] = mapped_column(String(300))
    outcome: Mapped[str] = mapped_column(String(30), default='Pending Review', index=True)
    finalized: Mapped[bool] = mapped_column(Boolean, default=False)
    current_outcome: Mapped[str] = mapped_column(String(40), default='Pending Review', index=True)
    verification_outcome: Mapped[str | None] = mapped_column(String(40), nullable=True)
    detections: Mapped[list['Detection']] = relationship(cascade='all, delete-orphan')
    violations: Mapped[list['Violation']] = relationship(cascade='all, delete-orphan')
    reviews: Mapped[list['Review']] = relationship(cascade='all, delete-orphan', order_by='Review.created_at')

class Detection(Base):
    __tablename__ = 'detections'
    id: Mapped[int] = mapped_column(primary_key=True)
    inspection_id: Mapped[str] = mapped_column(ForeignKey('inspections.id'), index=True)
    class_name: Mapped[str] = mapped_column(String(30))
    confidence: Mapped[float] = mapped_column(Float)
    box: Mapped[list] = mapped_column(JSON)

class Violation(Base):
    __tablename__ = 'violations'
    __table_args__ = (
        CheckConstraint("category IN ('Hardhat','Safety Vest')"),
        CheckConstraint("source IN ('AI','Human')"),
        CheckConstraint("review_status IN ('Pending Review','Confirmed','Rejected')"),
        CheckConstraint("resolution_status IS NULL OR (review_status = 'Confirmed' AND resolution_status IN ('Open','In Progress','Resolved'))"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    inspection_id: Mapped[str] = mapped_column(ForeignKey('inspections.id'), index=True)
    detection_id: Mapped[int | None] = mapped_column(ForeignKey('detections.id'), nullable=True)
    category: Mapped[str] = mapped_column(String(30))
    source: Mapped[str] = mapped_column(String(10), default='AI')
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    review_status: Mapped[str] = mapped_column(String(30), default='Pending Review', index=True)
    resolution_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default='')
    rejection_reason: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewer: Mapped[str] = mapped_column(String(120), default='')
    created_at: Mapped[str] = mapped_column(default=now)
    reviewed_at: Mapped[str | None] = mapped_column(nullable=True)
    resolved_at: Mapped[str | None] = mapped_column(nullable=True)
    updated_at: Mapped[str] = mapped_column(default=now, onupdate=now)
    actions: Mapped[list['CorrectiveAction']] = relationship(cascade='all, delete-orphan', order_by='CorrectiveAction.created_at')

class Review(Base):
    __tablename__ = 'reviews'
    id: Mapped[int] = mapped_column(primary_key=True)
    inspection_id: Mapped[str] = mapped_column(ForeignKey('inspections.id'), index=True)
    reviewer: Mapped[str] = mapped_column(String(120))
    decision: Mapped[str] = mapped_column(String(100))
    notes: Mapped[str] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(default=now)

class CorrectiveAction(Base):
    __tablename__ = 'corrective_actions'
    id: Mapped[int] = mapped_column(primary_key=True)
    violation_id: Mapped[int] = mapped_column(ForeignKey('violations.id'), index=True)
    description: Mapped[str] = mapped_column(Text)
    enforcement: Mapped[str | None] = mapped_column(String(120), nullable=True)
    corrective_option: Mapped[str | None] = mapped_column(String(120), nullable=True)
    responsible: Mapped[str] = mapped_column(String(120))
    target_date: Mapped[str | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String(20))
    resolution_notes: Mapped[str] = mapped_column(Text, default='')
    reviewer: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[str] = mapped_column(default=now)

DEFAULTS = {'organization': 'SafeSite AI', 'confidence': 0.25, 'image_size': 640,
            'require_hardhat': True, 'require_vest': True, 'reviewer_name': '', 'page_size': 20}

def initialize(data):
    (data / 'database').mkdir(parents=True, exist_ok=True)
    for folder in ('uploads', 'annotated'):
        (data / folder).mkdir(exist_ok=True)
    from .migrations import migrate_v1
    db_path = data / 'database' / 'safesite.db'
    if db_path.exists():
        migrate_v1(db_path)
    engine = create_engine(f'sqlite:///{db_path.as_posix()}', connect_args={'check_same_thread': False, 'timeout': 20})
    @event.listens_for(engine, 'connect')
    def configure(connection, _):
        connection.execute('PRAGMA foreign_keys=ON')
        connection.execute('PRAGMA journal_mode=WAL')
        connection.execute('PRAGMA busy_timeout=20000')
    with engine.begin() as conn:
        version = conn.exec_driver_sql('PRAGMA user_version').scalar()
        if version not in (0, 2):
            raise RuntimeError('Unsupported database schema version; preserve database and upgrade application')
        Base.metadata.create_all(conn)
        conn.exec_driver_sql('PRAGMA user_version=2')
    sessions = sessionmaker(engine, expire_on_commit=False)
    with sessions.begin() as db:
        if not db.get(Setting, 1):
            db.add(Setting(id=1, values=DEFAULTS.copy()))
        if not db.get(Site, 1):
            db.add(Site(id=1, name='Main Construction Site', locations=['Main Entrance', 'Gate B', 'Loading Area']))
    return engine, sessions

