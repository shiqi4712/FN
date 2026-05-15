from typing import Optional
from sqlalchemy import String, Integer, Text, Enum, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.enums import Stage, EmotionTag


class Script(Base):
    __tablename__ = "scripts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stage: Mapped[Stage] = mapped_column(Enum(Stage), nullable=False)
    objection_type_id: Mapped[int] = mapped_column(ForeignKey("objection_types.id"), nullable=False)
    emotion_tag: Mapped[EmotionTag] = mapped_column(Enum(EmotionTag), default=EmotionTag.CALM)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    key_logic: Mapped[str] = mapped_column(Text, default="")
    taboo: Mapped[str] = mapped_column(Text, default="")
    upgrade_strategy: Mapped[str] = mapped_column(Text, default="")
    target_campus: Mapped[str] = mapped_column(String(100), default="")
    score: Mapped[float] = mapped_column(Numeric(3, 2), default=5.00)
    use_count: Mapped[int] = mapped_column(Integer, default=0)
    reference_count: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(default=True)

    # 审核流程字段
    review_status: Mapped[str] = mapped_column(String(20), default="approved")
    submitter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("teachers.id"), nullable=True)
    submitter_name: Mapped[str] = mapped_column(String(50), default="")
    rejected_reason: Mapped[str] = mapped_column(Text, default="")

    objection_type: Mapped["ObjectionType"] = relationship("ObjectionType")
