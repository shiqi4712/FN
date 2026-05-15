from sqlalchemy import String, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
from app.models.enums import AdminRole


class Admin(Base):
    __tablename__ = "admin_users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(50), default="")
    role: Mapped[AdminRole] = mapped_column(Enum(AdminRole), default=AdminRole.OPERATOR)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
