from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models.objection_type import ObjectionType
from app.models.script import Script
from app.services.script_service import script_service
from app.services.ai_service import ai_service

router = APIRouter()


@router.post("/recognize")
async def recognize_objection(payload: dict, db: Session = Depends(get_db)):
    stage = payload.get("stage", "")
    description = payload.get("description", "")

    # Try AI first
    try:
        if ai_service.api_key:
            result = await ai_service.recognize_objection(stage, description)
            if result and not result.get("fallback"):
                # Find closest objection type by name
                obj_type = db.query(ObjectionType).filter(ObjectionType.name.contains(result["objection_type"]["name"])).first()
                if not obj_type:
                    obj_type = db.query(ObjectionType).filter(ObjectionType.stage == stage).first()
                return {
                    "code": 0,
                    "data": {
                        "objection_type": {"id": obj_type.id, "name": obj_type.name} if obj_type else None,
                        "emotion": result.get("emotion", "平和"),
                        "keywords": result.get("keywords", []),
                        "fallback": False,
                    },
                    "message": "ok",
                }
    except Exception:
        pass

    # Fallback: match by keyword against objection types
    obj_types = db.query(ObjectionType).filter(ObjectionType.stage == stage).all()
    matched = None
    for ot in obj_types:
        if ot.name in description or ot.description in description:
            matched = ot
            break
    if not matched and obj_types:
        matched = obj_types[0]

    return {
        "code": 0,
        "data": {
            "objection_type": {"id": matched.id, "name": matched.name} if matched else None,
            "emotion": "平和",
            "keywords": [],
            "fallback": True,
        },
        "message": "ok",
    }


@router.post("/recommend")
def recommend_scripts(payload: dict, db: Session = Depends(get_db)):
    stage = payload.get("stage", "")
    objection_type_id = payload.get("objection_type_id")
    emotion = payload.get("emotion")
    campus = payload.get("campus", "")

    if not objection_type_id:
        # Return top scripts for stage
        scripts = script_service.get_top_scripts_by_stage(db, stage, limit=5)
    else:
        scripts = script_service.recommend_scripts(
            db, stage, objection_type_id, emotion=emotion, campus=campus, limit=5
        )

    return {
        "code": 0,
        "data": [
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
                "variables": [m.group(0) for m in __import__('re').finditer(r'\{[^}]+\}', s.content)],
            }
            for s in scripts
        ],
        "message": "ok",
    }
