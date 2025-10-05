import uuid
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Text, Float, Integer, DateTime, Enum, JSON, func
from shared.enums import SubscriptionPlan, CenterBillingMode
from shared.database import Base

class BillingPlan(Base):
    __tablename__ = "billing_plans"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    billing_mode: Mapped[CenterBillingMode] = mapped_column(Enum(CenterBillingMode), nullable=False)
    plan: Mapped[SubscriptionPlan | None] = mapped_column(Enum(SubscriptionPlan), nullable=True)
    title: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    subtitle: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    features: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())