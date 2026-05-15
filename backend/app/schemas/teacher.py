from pydantic import BaseModel, ConfigDict
from typing import Optional, List


class TeacherCreate(BaseModel):
    username: str
    name: str
    phone: str = ""
    campus: str = ""
    group_name: str = ""
    role: str = "teacher"
    initial_password: str


class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    campus: Optional[str] = None
    group_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class TeacherResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    name: str
    phone: str
    campus: str
    group_name: str
    role: str
    is_active: bool


class TeacherBulkImportResult(BaseModel):
    total: int
    success: int
    failed: int
    errors: List[dict]
