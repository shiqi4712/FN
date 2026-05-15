from sqlalchemy import Integer, ForeignKey, Boolean, String, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
from app.models.enums import ResolutionStatus


class ScriptFeedback(Base):
    __tablename__ = "script_feedback"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    script_id: Mapped[int] = mapped_column(ForeignKey("scripts.id"), nullable=False)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False)
    is_copied: Mapped[bool] = mapped_column(Boolean, default=False)
    is_referenced: Mapped[bool] = mapped_column(Boolean, default=False)
    resolution_status: Mapped[ResolutionStatus] = mapped_column(Enum(ResolutionStatus), nullable=True)
    comment: Mapped[str] = mapped_column(Text, default="")
