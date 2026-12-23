import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

def parse_ids(value: str) -> set[int]:
    return {int(x.strip()) for x in value.replace(";", ",").split(",") if x.strip().isdigit()}

def normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+asyncpg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url

@dataclass(frozen=True)
class Settings:
    token: str = os.getenv("DISCORD_TOKEN", "")
    guild_id: int = int(os.getenv("GUILD_ID", "0") or 0)
    database_url: str = normalize_database_url(os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./kyiv_metro.db"))
    application_channel_id: int = int(os.getenv("APPLICATION_REVIEW_CHANNEL_ID", "0") or 0)
    audit_channel_id: int = int(os.getenv("AUDIT_CHANNEL_ID", "0") or 0)
    employee_role_id: int = int(os.getenv("EMPLOYEE_ROLE_ID", "0") or 0)
    hr_role_ids: set[int] = None
    management_role_ids: set[int] = None
    shift_manager_role_ids: set[int] = None

settings = Settings(
    hr_role_ids=parse_ids(os.getenv("HR_ROLE_IDS", "")),
    management_role_ids=parse_ids(os.getenv("MANAGEMENT_ROLE_IDS", "")),
    shift_manager_role_ids=parse_ids(os.getenv("SHIFT_MANAGER_ROLE_IDS", "")),
)
