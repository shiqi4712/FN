from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.script import Script
from app.models.enums import Stage, EmotionTag


class ScriptService:
    @staticmethod
    def recommend_scripts(
        db: Session,
        stage: str,
        objection_type_id: int,
        emotion: Optional[str] = None,
        campus: Optional[str] = None,
        limit: int = 5,
    ) -> List[Script]:
        query = db.query(Script).filter(
            Script.stage == Stage(stage),
            Script.objection_type_id == objection_type_id,
            Script.is_active == True,
            Script.review_status == "approved",
        )

        if emotion:
            query = query.filter(Script.emotion_tag == EmotionTag(emotion))

        if campus:
            query = query.filter((Script.target_campus == campus) | (Script.target_campus == ""))

        return query.order_by(desc(Script.score), desc(Script.use_count)).limit(limit).all()

    @staticmethod
    def get_top_scripts_by_stage(db: Session, stage: str, limit: int = 10) -> List[Script]:
        return (
            db.query(Script)
            .filter(Script.stage == Stage(stage), Script.is_active == True, Script.review_status == "approved")
            .order_by(desc(Script.use_count))
            .limit(limit)
            .all()
        )


script_service = ScriptService()
