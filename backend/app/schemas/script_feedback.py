from pydantic import BaseModel
from typing import Optional


class ScriptFeedbackCreate(BaseModel):
    script_id: int
    is_copied: bool = False
    is_referenced: bool = False
    resolution_status: Optional[str] = None
    comment: str = ""


class ScriptFeedbackResponse(BaseModel):
    id: int
    script_id: int
    teacher_id: int
    is_copied: bool
    is_referenced: bool
    resolution_status: Optional[str]
    comment: str


class MissingApplicationCreate(BaseModel):
    stage: str
    description: str
