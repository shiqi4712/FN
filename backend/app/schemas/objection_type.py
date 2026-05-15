from pydantic import BaseModel, ConfigDict


class ObjectionTypeCreate(BaseModel):
    stage: str
    name: str
    description: str = ""
    sort_order: int = 0


class ObjectionTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stage: str
    name: str
    description: str
    sort_order: int
