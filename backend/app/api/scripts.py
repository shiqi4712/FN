from typing import Optional
import io
import pandas as pd
from fastapi import APIRouter, Depends, UploadFile, File, Form, Body
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.dependencies import get_db, get_current_user
from app.models.script import Script
from app.models.objection_type import ObjectionType
from app.models.enums import Stage, EmotionTag

router = APIRouter()


@router.get("")
def list_scripts(
    page: int = 1,
    size: int = 20,
    stage: Optional[str] = None,
    objection_type_id: Optional[int] = None,
    emotion_tag: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(Script).filter(Script.is_active == True, Script.review_status == "approved")
    if stage:
        query = query.filter(Script.stage == Stage(stage))
    if objection_type_id:
        query = query.filter(Script.objection_type_id == objection_type_id)
    if emotion_tag:
        query = query.filter(Script.emotion_tag == EmotionTag(emotion_tag))
    if keyword:
        query = query.filter(Script.content.contains(keyword))

    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return {
        "code": 0,
        "data": {
            "total": total,
            "items": [
                {
                    "id": s.id,
                    "stage": s.stage.value,
                    "objection_type_id": s.objection_type_id,
                    "objection_type": {"id": s.objection_type.id, "name": s.objection_type.name} if s.objection_type else None,
                    "emotion_tag": s.emotion_tag.value,
                    "content": s.content,
                    "key_logic": s.key_logic,
                    "taboo": s.taboo,
                    "upgrade_strategy": s.upgrade_strategy,
                    "target_campus": s.target_campus,
                    "score": float(s.score),
                    "use_count": s.use_count,
                    "reference_count": s.reference_count,
                    "is_active": s.is_active,
                }
                for s in items
            ],
        },
        "message": "ok",
    }


@router.post("")
def create_script(
    stage: str = Form(...),
    objection_type_id: int = Form(...),
    emotion_tag: str = Form("平和"),
    content: str = Form(...),
    key_logic: str = Form(""),
    taboo: str = Form(""),
    upgrade_strategy: str = Form(""),
    target_campus: str = Form(""),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    script = Script(
        stage=Stage(stage),
        objection_type_id=objection_type_id,
        emotion_tag=EmotionTag(emotion_tag) if emotion_tag in ["平和", "焦虑", "抵触"] else EmotionTag.CALM,
        content=content,
        key_logic=key_logic,
        taboo=taboo,
        upgrade_strategy=upgrade_strategy,
        target_campus=target_campus,
    )
    db.add(script)
    db.commit()
    db.refresh(script)
    return {"code": 0, "data": {"id": script.id}, "message": "ok"}


@router.put("/{script_id}")
def update_script(
    script_id: int,
    stage: Optional[str] = Form(None),
    objection_type_id: Optional[int] = Form(None),
    emotion_tag: Optional[str] = Form(None),
    content: Optional[str] = Form(None),
    key_logic: Optional[str] = Form(None),
    taboo: Optional[str] = Form(None),
    upgrade_strategy: Optional[str] = Form(None),
    target_campus: Optional[str] = Form(None),
    is_active: Optional[bool] = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        return {"code": 404, "data": {}, "message": "Script not found"}

    if stage:
        script.stage = Stage(stage)
    if objection_type_id is not None:
        script.objection_type_id = objection_type_id
    if emotion_tag:
        script.emotion_tag = EmotionTag(emotion_tag)
    if content is not None:
        script.content = content
    if key_logic is not None:
        script.key_logic = key_logic
    if taboo is not None:
        script.taboo = taboo
    if upgrade_strategy is not None:
        script.upgrade_strategy = upgrade_strategy
    if target_campus is not None:
        script.target_campus = target_campus
    if is_active is not None:
        script.is_active = is_active

    db.commit()
    db.refresh(script)
    return {"code": 0, "data": {"id": script.id}, "message": "ok"}


@router.delete("/{script_id}")
def delete_script(
    script_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        return {"code": 404, "data": {}, "message": "Script not found"}
    script.is_active = False
    db.commit()
    return {"code": 0, "data": {}, "message": "ok"}


@router.post("/bulk-import")
def bulk_import_scripts(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    contents = file.file.read()
    errors = []
    success = 0
    total = 0

    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
    except Exception as e:
        return {"code": 400, "data": {}, "message": f"Failed to parse file: {str(e)}"}

    required_cols = ["stage", "content"]
    for col in required_cols:
        if col not in df.columns:
            return {"code": 400, "data": {}, "message": f"Missing required column: {col}"}

    for idx, row in df.iterrows():
        total += 1
        try:
            stage_val = str(row.get("stage", "")).strip()
            content = str(row.get("content", "")).strip()
            if not stage_val or not content:
                errors.append({"row": idx + 2, "message": "stage and content are required"})
                continue

            script = Script(
                stage=Stage(stage_val) if stage_val in ["课前", "课中", "结转"] else Stage.BEFORE,
                objection_type_id=int(row.get("objection_type_id", 1)),
                emotion_tag=EmotionTag(str(row.get("emotion_tag", "平和")).strip()) if str(row.get("emotion_tag", "平和")).strip() in ["平和", "焦虑", "抵触"] else EmotionTag.CALM,
                content=content,
                key_logic=str(row.get("key_logic", "")).strip(),
                taboo=str(row.get("taboo", "")).strip(),
                upgrade_strategy=str(row.get("upgrade_strategy", "")).strip(),
                target_campus=str(row.get("target_campus", "")).strip(),
            )
            db.add(script)
            success += 1
        except Exception as e:
            errors.append({"row": idx + 2, "message": str(e)})

    db.commit()
    return {"code": 0, "data": {"total": total, "success": success, "failed": len(errors), "errors": errors}, "message": "ok"}


# ---------- 审核流程 ----------

@router.post("/apply")
def apply_script(
    payload: dict = Body(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """老师提交新增话术申请"""
    script = Script(
        stage=Stage(payload.get("stage", "课前")),
        objection_type_id=payload.get("objection_type_id", 1),
        emotion_tag=EmotionTag(payload.get("emotion_tag", "平和")),
        content=payload.get("content", ""),
        key_logic=payload.get("key_logic", ""),
        taboo=payload.get("taboo", ""),
        upgrade_strategy=payload.get("upgrade_strategy", ""),
        target_campus=payload.get("target_campus", ""),
        review_status="pending",
        is_active=False,
        submitter_id=current_user.id,
        submitter_name=getattr(current_user, "name", ""),
    )
    db.add(script)
    db.commit()
    db.refresh(script)
    return {"code": 0, "data": {"id": script.id}, "message": "ok"}


@router.get("/review")
def list_review_scripts(
    status: str = "pending",
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """获取审核列表：pending / gray / approved / rejected"""
    query = db.query(Script).filter(Script.review_status == status)
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return {
        "code": 0,
        "data": {
            "total": total,
            "items": [
                {
                    "id": s.id,
                    "stage": s.stage.value,
                    "objection_type_id": s.objection_type_id,
                    "objection_type": {"id": s.objection_type.id, "name": s.objection_type.name} if s.objection_type else None,
                    "emotion_tag": s.emotion_tag.value,
                    "content": s.content,
                    "key_logic": s.key_logic,
                    "taboo": s.taboo,
                    "upgrade_strategy": s.upgrade_strategy,
                    "target_campus": s.target_campus,
                    "score": float(s.score),
                    "use_count": s.use_count,
                    "reference_count": s.reference_count,
                    "is_active": s.is_active,
                    "review_status": s.review_status,
                    "submitter_id": s.submitter_id,
                    "submitter_name": s.submitter_name,
                    "rejected_reason": s.rejected_reason,
                    "created_at": str(s.created_at) if hasattr(s, "created_at") else "",
                }
                for s in items
            ],
        },
        "message": "ok",
    }


@router.post("/{script_id}/approve")
def approve_script(
    script_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """通过初审 → 进入灰度"""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        return {"code": 404, "data": {}, "message": "Script not found"}
    script.review_status = "gray"
    db.commit()
    return {"code": 0, "data": {"id": script.id, "review_status": "gray"}, "message": "ok"}


@router.post("/{script_id}/reject")
def reject_script(
    script_id: int,
    payload: dict = Body(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """驳回申请"""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        return {"code": 404, "data": {}, "message": "Script not found"}
    script.review_status = "rejected"
    script.rejected_reason = payload.get("reason", "")
    db.commit()
    return {"code": 0, "data": {"id": script.id, "review_status": "rejected"}, "message": "ok"}


@router.post("/{script_id}/gray")
def gray_script(
    script_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """设置为灰度中"""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        return {"code": 404, "data": {}, "message": "Script not found"}
    script.review_status = "gray"
    script.is_active = False
    db.commit()
    return {"code": 0, "data": {"id": script.id, "review_status": "gray"}, "message": "ok"}


@router.post("/{script_id}/publish")
def publish_script(
    script_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """灰度通过，正式上架"""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        return {"code": 404, "data": {}, "message": "Script not found"}
    script.review_status = "approved"
    script.is_active = True
    db.commit()
    return {"code": 0, "data": {"id": script.id, "review_status": "approved"}, "message": "ok"}
