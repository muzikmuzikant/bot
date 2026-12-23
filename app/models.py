from datetime import datetime, timezone
from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

def now_utc():
    return datetime.now(timezone.utc)

class Employee(Base):
    __tablename__ = "employees"
    id: Mapped[int] = mapped_column(primary_key=True)
    discord_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    roblox_username: Mapped[str] = mapped_column(String(64))
    character_name: Mapped[str] = mapped_column(String(100))
    department: Mapped[str] = mapped_column(String(80), default="Не призначено")
    position: Mapped[str] = mapped_column(String(80), default="Стажист")
    status: Mapped[str] = mapped_column(String(20), default="active")
    hired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    total_minutes: Mapped[int] = mapped_column(Integer, default=0)

class Application(Base):
    __tablename__ = "applications"
    id: Mapped[int] = mapped_column(primary_key=True)
    discord_id: Mapped[int] = mapped_column(BigInteger, index=True)
    roblox_username: Mapped[str] = mapped_column(String(64))
    character_name: Mapped[str] = mapped_column(String(100))
    department: Mapped[str] = mapped_column(String(80))
    motivation: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    reviewed_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

class Shift(Base):
    __tablename__ = "shifts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    department: Mapped[str] = mapped_column(String(80))
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    capacity: Mapped[int] = mapped_column(Integer)
    organizer_id: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(20), default="open")

class ShiftMember(Base):
    __tablename__ = "shift_members"
    __table_args__ = (UniqueConstraint("shift_id", "discord_id", name="uq_shift_member"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    shift_id: Mapped[int] = mapped_column(ForeignKey("shifts.id", ondelete="CASCADE"))
    discord_id: Mapped[int] = mapped_column(BigInteger, index=True)
    attendance: Mapped[str] = mapped_column(String(20), default="registered")
    minutes_worked: Mapped[int] = mapped_column(Integer, default=0)
    confirmed_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int] = mapped_column(BigInteger, index=True)
    action: Mapped[str] = mapped_column(String(80))
    target: Mapped[str] = mapped_column(String(120))
    details: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
