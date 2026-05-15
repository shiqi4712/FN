from pydantic import BaseModel, ConfigDict
from typing import Optional


class ScriptCreate(BaseModel):
    stage: str
    objection_type_id: int
    emotion_tag: str = "平和"
    content: str
    key_logic: str = ""
    taboo: str = ""
    upgrade_strategy: str = ""
    target_campus: str = ""


class ScriptUpdate(BaseModel):
    stage: Optional[str] = None
    objection_type_id: Optional[int] = None
    emotion_tag: Optional[str] = None
    content: Optional[str] = None
    key_logic: Optional[str] = None
    taboo: Optional[str] = None
    upgrade_strategy: Optional[str] = None
    target_campus: Optional[str] = None
    is_active: Optional[bool] = None


class ScriptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stage: str
    objection_type_id: int
    emotion_tag: str
    content: str
    key_logic: str
    taboo: str
    upgrade_strategy: str
    target_campus: str
    score: float
    use_count: int
    reference_count: int
    is_active: bool
