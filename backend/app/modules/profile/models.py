from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Profile(Base):
    __tablename__ = "profiles"

    # String foreign key: never import another module's models.
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    monthly_income: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False, default=0)
    monthly_essentials: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False, default=0)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="EGP")
    goal: Mapped[str] = mapped_column(String(10), nullable=False, default="cheapest")
    onboarding_done: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
