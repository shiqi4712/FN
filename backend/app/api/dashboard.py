from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.dependencies import get_db, get_current_user
from app.models.script import Script
from app.models.script_feedback import ScriptFeedback
from app.models.teacher import Teacher

router = APIRouter()


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_scripts = db.query(Script).filter(Script.is_active == True).count()
    total_teachers = db.query(Teacher).filter(Teacher.is_active == True).count()
    total_feedback = db.query(ScriptFeedback).count()
    active_teachers = (
        db.query(func.count(func.distinct(ScriptFeedback.teacher_id)))
        .scalar()
    ) or 0
    usage_rate = round(active_teachers / total_teachers * 100, 2) if total_teachers > 0 else 0
    return {
        "code": 0,
        "data": {
            "total_scripts": total_scripts,
            "total_teachers": total_teachers,
            "total_feedback": total_feedback,
            "usage_rate": usage_rate,
        },
        "message": "ok",
    }


@router.get("/hot")
def hot_objections(days: int = 7, db: Session = Depends(get_db)):
    # Top objections by feedback count
    top = (
        db.query(Script.objection_type_id, func.count(ScriptFeedback.id).label("cnt"))
        .join(ScriptFeedback, Script.id == ScriptFeedback.script_id)
        .group_by(Script.objection_type_id)
        .order_by(func.count(ScriptFeedback.id).desc())
        .limit(20)
        .all()
    )

    # Missing alerts (script_id = 0 means missing application)
    missing = (
        db.query(ScriptFeedback)
        .filter(ScriptFeedback.script_id == 0)
        .order_by(ScriptFeedback.created_at.desc())
        .limit(10)
        .all()
    )

    return {
        "code": 0,
        "data": {
            "top_objections": [{"objection_type_id": t[0], "count": t[1]} for t in top],
            "missing_alerts": [{"id": m.id, "description": m.comment, "created_at": str(m.created_at)} for m in missing],
        },
        "message": "ok",
    }


@router.get("/script-rank")
def script_rank(
    stage: Optional[str] = None,
    days: int = 30,
    db: Session = Depends(get_db),
):
    query = db.query(Script).filter(Script.is_active == True)
    if stage:
        query = query.filter(Script.stage == stage)

    scripts = query.order_by(Script.use_count.desc(), Script.reference_count.desc()).limit(50).all()
    total_copies = sum(s.use_count for s in scripts) or 1

    return {
        "code": 0,
        "data": [
            {
                "script_id": s.id,
                "content": s.content[:50] + "..." if len(s.content) > 50 else s.content,
                "copy_rate": round(s.use_count / total_copies * 100, 2),
                "reference_count": s.reference_count,
                "ranking": idx + 1,
            }
            for idx, s in enumerate(scripts)
        ],
        "message": "ok",
    }


@router.get("/campus-report")
def campus_report(
    campus: Optional[str] = None,
    db: Session = Depends(get_db),
):
    teacher_query = db.query(Teacher)
    if campus:
        teacher_query = teacher_query.filter(Teacher.campus == campus)

    total_teachers = teacher_query.count()

    # Usage rate approximation: teachers who gave feedback
    active_teachers = (
        db.query(func.count(func.distinct(ScriptFeedback.teacher_id)))
        .join(Teacher, ScriptFeedback.teacher_id == Teacher.id)
    )
    if campus:
        active_teachers = active_teachers.filter(Teacher.campus == campus)

    active_count = active_teachers.scalar() or 0
    usage_rate = round(active_count / total_teachers * 100, 2) if total_teachers > 0 else 0

    return {
        "code": 0,
        "data": {
            "usage_rate": usage_rate,
            "total_teachers": total_teachers,
            "active_teachers": active_count,
            "top_objections": [],
            "script_effectiveness": [],
        },
        "message": "ok",
    }
