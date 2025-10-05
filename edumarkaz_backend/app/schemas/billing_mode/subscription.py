from datetime import datetime, timezone
from uuid import UUID
from pydantic import BaseModel, ConfigDict, computed_field

from shared.enums import CenterBillingMode
from edumarkaz_backend.app.models.billing_mods.subscription import SubscriptionPlan


class SubscriptionCreate(BaseModel):
    center_id: UUID
    billing_mode: CenterBillingMode
    plan: SubscriptionPlan | None = None
    is_trial: bool = False


class SubscriptionOut(BaseModel):
    id: UUID
    center_id: UUID
    plan: SubscriptionPlan
    start_date: datetime
    is_trial: bool = False
    end_date: datetime | None
    is_active: bool

    @computed_field
    @property
    def current_date(self) -> datetime:
        return datetime.now(timezone.utc)

    model_config = ConfigDict(from_attributes=True)