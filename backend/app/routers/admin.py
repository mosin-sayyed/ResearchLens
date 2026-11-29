from datetime import datetime, time, timedelta, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.admin_auth import require_admin
from app.database import get_db
from app.models.saved_paper import SavedPaper
from app.models.search_history import SearchHistory
from app.models.user import User
from app.schemas.admin import AdminStats, AdminUserOut, DailyCount, SetAdminRequest

router = APIRouter(prefix="/admin", tags=["admin"])


def _utc_date(dt):
    """Calendar date of a timestamp, in UTC."""
    if dt.tzinfo is None:
        return dt.date()
    return dt.astimezone(timezone.utc).date()


def _user_out(user: User, saved_count: int, search_count: int) -> AdminUserOut:
    return AdminUserOut(
        id=user.id,
        username=user.username,
        email=user.email,
        is_admin=user.is_admin,
        created_at=user.created_at,
        saved_count=saved_count,
        search_count=search_count,
    )


@router.get("/stats", response_model=AdminStats)
def get_stats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    today = datetime.now(timezone.utc).date()
    first_day = today - timedelta(days=6)
    week_start = datetime.combine(first_day, time.min, tzinfo=timezone.utc)

    total_users = db.query(func.count(User.id)).scalar() or 0
    total_admins = db.query(func.count(User.id)).filter(User.is_admin.is_(True)).scalar() or 0
    total_saved = db.query(func.count(SavedPaper.id)).scalar() or 0
    total_searches = db.query(func.count(SearchHistory.id)).scalar() or 0

    saved_7d = (
        db.query(func.count(SavedPaper.id)).filter(SavedPaper.saved_at >= week_start).scalar() or 0
    )
    searches_7d = (
        db.query(func.count(SearchHistory.id)).filter(SearchHistory.created_at >= week_start).scalar() or 0
    )

    per_day = {first_day + timedelta(days=i): 0 for i in range(7)}
    for (created,) in db.query(User.created_at).filter(User.created_at >= week_start).all():
        day = _utc_date(created)
        if day in per_day:
            per_day[day] += 1

    return {
        "total_users": total_users,
        "total_admins": total_admins,
        "total_saved_papers": total_saved,
        "total_searches": total_searches,
        "new_users_7d": sum(per_day.values()),
        "saved_papers_7d": saved_7d,
        "searches_7d": searches_7d,
        "signups_by_day": [DailyCount(date=d.isoformat(), count=c) for d, c in per_day.items()],
    }


@router.get("/users", response_model=List[AdminUserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    users = db.query(User).order_by(User.created_at.desc(), User.id.desc()).limit(500).all()

    saved_counts = dict(
        db.query(SavedPaper.user_id, func.count(SavedPaper.id)).group_by(SavedPaper.user_id).all()
    )
    search_counts = dict(
        db.query(SearchHistory.user_id, func.count(SearchHistory.id)).group_by(SearchHistory.user_id).all()
    )

    return [
        _user_out(u, saved_counts.get(u.id, 0), search_counts.get(u.id, 0)) for u in users
    ]


@router.patch("/users/{user_id}/admin", response_model=AdminUserOut)
def set_admin_role(
    user_id: int,
    payload: SetAdminRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You can't change your own admin role.")

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")

    user.is_admin = payload.is_admin
    db.commit()
    db.refresh(user)

    saved_count = db.query(func.count(SavedPaper.id)).filter(SavedPaper.user_id == user.id).scalar() or 0
    search_count = db.query(func.count(SearchHistory.id)).filter(SearchHistory.user_id == user.id).scalar() or 0
    return _user_out(user, saved_count, search_count)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You can't delete your own account.")

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")
    if user.is_admin:
        raise HTTPException(status_code=400, detail="Remove this user's admin role before deleting them.")

    # the user's own data has to go first (it points at the user)
    db.query(SavedPaper).filter(SavedPaper.user_id == user_id).delete(synchronize_session=False)
    db.query(SearchHistory).filter(SearchHistory.user_id == user_id).delete(synchronize_session=False)
    db.query(User).filter(User.id == user_id).delete(synchronize_session=False)
    db.commit()