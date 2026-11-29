from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class DailyCount(BaseModel):
    date: str          # YYYY-MM-DD
    count: int


class AdminStats(BaseModel):
    total_users: int
    total_admins: int
    total_saved_papers: int
    total_searches: int
    new_users_7d: int
    saved_papers_7d: int
    searches_7d: int
    signups_by_day: List[DailyCount]


class AdminUserOut(BaseModel):
    id: int
    username: str
    email: str
    is_admin: bool
    created_at: Optional[datetime] = None
    saved_count: int
    search_count: int


class SetAdminRequest(BaseModel):
    is_admin: bool