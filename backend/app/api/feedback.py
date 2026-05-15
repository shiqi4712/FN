from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.script import Script
from app.models.script_feedback import ScriptFeedback
from app.models.enums import ResolutionStatus

router = APIRouter()


@router.post("")
def create_feedback(
    payload: dict,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    teacher_id = current_user.id
    script_id = payload.get("script_id")

    if script_id and script_id != 0:
        script = db.query(Script).filter(Script.id == script_id).first()
        if script:
            if payload.get("is_copied"):
                script.use_count += 1
            if payload.get("is_referenced"):
                script.reference_count += 1

    feedback = ScriptFeedback(
        script_id=script_id,
        teacher_id=teacher_id,
        is_copied=payload.get("is_copied", False),
        is_referenced=payload.get("is_referenced", False),
        resolution_status=ResolutionStatus(payload.get("resolution_status")) if payload.get("resolution_status") else None,
        comment=payload.get("comment", ""),
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return {"code": 0, "data": {"id": feedback.id}, "message": "ok"}


@router.post("/missing-application")
def missing_application(
    payload: dict,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Store missing application as a special feedback record with script_id = 0
    feedback = ScriptFeedback(
        script_id=0,
        teacher_id=current_user.id,
        comment=f"[Missing] stage={payload.get('stage')} | {payload.get('description', '')}",
    )
    db.add(feedback)
    db.commit()
    return {"code": 0, "data": {}, "message": "ok"}
