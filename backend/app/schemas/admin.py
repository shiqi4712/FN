from pydantic import BaseModel, ConfigDict


class AdminCreate(BaseModel):
    username: str
    password: str
    name: str = ""
    role: str = "operator"


class AdminResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    name: str
    role: str
    is_active: bool
