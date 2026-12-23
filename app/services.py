from sqlalchemy import select, func
from app.db import Session
from app.models import AuditLog, Employee, Shift, ShiftMember

async def write_audit(actor_id: int, action: str, target: str, details: str = ""):
    async with Session() as session:
        session.add(AuditLog(actor_id=actor_id, action=action, target=target, details=details))
        await session.commit()

async def find_employee(discord_id: int):
    async with Session() as session:
        return await session.scalar(select(Employee).where(Employee.discord_id == discord_id))

async def create_shift(title, department, starts_at, capacity, organizer_id):
    async with Session() as session:
        row = Shift(title=title, department=department, starts_at=starts_at, capacity=capacity, organizer_id=organizer_id)
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row.id

async def register_for_shift(shift_id: int, discord_id: int):
    async with Session() as session:
        shift = await session.get(Shift, shift_id)
        if not shift or shift.status != "open":
            return "closed"
        existing = await session.scalar(select(ShiftMember).where(ShiftMember.shift_id == shift_id, ShiftMember.discord_id == discord_id))
        if existing:
            return "already"
        count = await session.scalar(select(func.count()).select_from(ShiftMember).where(ShiftMember.shift_id == shift_id))
        if count >= shift.capacity:
            return "full"
        session.add(ShiftMember(shift_id=shift_id, discord_id=discord_id))
        await session.commit()
        return "ok"

async def record_attendance(shift_id: int, discord_id: int, minutes: int, manager_id: int):
    async with Session() as session:
        member = await session.scalar(select(ShiftMember).where(ShiftMember.shift_id == shift_id, ShiftMember.discord_id == discord_id))
        if not member or member.attendance == "confirmed":
            return False
        employee = await session.scalar(select(Employee).where(Employee.discord_id == discord_id))
        if not employee:
            return False
        member.attendance = "confirmed"
        member.minutes_worked = minutes
        member.confirmed_by = manager_id
        employee.total_minutes += minutes
        await session.commit()
        return True
