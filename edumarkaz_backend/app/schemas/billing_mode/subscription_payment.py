from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID

from shared.enums import PaymentStatus


class SubscriptionPaymentCreate(BaseModel):
    subscription_id: UUID
    amount: int
    provider: str  # e.g., "click", "stripe"
    transaction_id: str | None = None
    status: PaymentStatus = PaymentStatus.success

class SubscriptionPaymentOut(BaseModel):
    id: UUID
    subscription_id: UUID
    amount: int
    provider: str
    transaction_id: str | None
    status: PaymentStatus
    paid_at: datetime

    model_config = ConfigDict(from_attributes=True)
