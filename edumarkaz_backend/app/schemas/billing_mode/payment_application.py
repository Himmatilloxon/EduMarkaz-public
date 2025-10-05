from pydantic import BaseModel, ConfigDict, UUID4
from datetime import datetime
from typing import Optional
from shared.enums import PaymentStatus, SubscriptionPlan


class PaymentApplicationCreate(BaseModel):
    plan: SubscriptionPlan | None = None
    amount_paid: float
    path: Optional[str] = None  # filled after upload

class PaymentApplicationOut(BaseModel):
    id: UUID4
    applicant_id: UUID4
    plan: SubscriptionPlan | None = None
    amount_paid: float
    paid_at: datetime
    path: Optional[str]
    status: PaymentStatus

    model_config = ConfigDict(from_attributes=True)

class PaymentApplicationUpdateStatus(BaseModel):
    status: PaymentStatus