from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models.objection_type import ObjectionType
from app.models.enums import Stage

router = APIRouter()


@router.get("")
def list_objection_types(stage: str = None, db: Session = Depends(get_db)):
    query = db.query(ObjectionType).filter(ObjectionType.is_active == True)
    if stage and stage in ["课前", "课中", "结转"]:
        query = query.filter(ObjectionType.stage == Stage(stage))
    items = query.order_by(ObjectionType.sort_order).all()
    return {
        "code": 0,
        "data": [
            {
                "id": item.id,
                "stage": item.stage.value,
                "name": item.name,
                "description": item.description,
                "sort_order": item.sort_order,
            }
            for item in items
        ],
        "message": "ok",
    }
