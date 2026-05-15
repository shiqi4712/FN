from sqlalchemy import String, Integer, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
from app.models.enums import Stage


class ObjectionType(Base):
    __tablename__ = "objection_types"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stage: Mapped[Stage] = mapped_column(Enum(Stage), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(default=True)
