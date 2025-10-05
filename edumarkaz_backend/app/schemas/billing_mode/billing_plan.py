from typing import List, Dict, Optional, Union

from pydantic import BaseModel, UUID4

from shared.enums import SubscriptionPlan, CenterBillingMode

class BillingPlanCreate(BaseModel):
    billing_mode: CenterBillingMode
    plan: Optional[SubscriptionPlan] = None
    title: str
    subtitle: Optional[str]
    price: float
    duration_days: int
    features: Optional[Union[List[str], Dict[str, Union[str, bool, int]]]] = None

class BillingPlanUpdate(BaseModel):
    title: Optional[str]
    subtitle: Optional[str]
    price: Optional[float]
    duration_days: Optional[int]
    features: Optional[Union[List[str], Dict[str, Union[str, bool, int]]]]

class BillingPlanOut(BaseModel):
    id: UUID4
    billing_mode: CenterBillingMode
    plan: Optional[SubscriptionPlan] = None
    title: str
    subtitle: Optional[str]
    price: float
    duration_days: int
    features: Optional[Union[List[str], Dict[str, Union[str, bool, int]]]]

    model_config = dict(from_attributes=True)
