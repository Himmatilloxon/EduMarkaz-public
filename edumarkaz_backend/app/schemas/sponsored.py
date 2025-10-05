from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime
from shared.enums import AdStatus, AdSource, SponsoredTargetType, SponsoredTagType


class SponsoredAdBase(BaseModel):
    title: Optional[str]
    target_id: Optional[UUID] = None
    target_type: Optional[SponsoredTargetType] = None
    amount_paid: float
    start_date: datetime
    end_date: datetime
    source: Optional[AdSource] = AdSource.external
    tag_type: Optional[SponsoredTagType] = SponsoredTagType.new


class SponsoredAdCreate(SponsoredAdBase):
    pass


class SponsoredAdUpdate(BaseModel):
    title: Optional[str] = None
    amount_paid: Optional[float] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[AdStatus] = None
    source: Optional[AdSource] = None
    priority_score: Optional[float] = None
    tag_type: Optional[SponsoredTagType] = None


class SponsoredAdOut(SponsoredAdBase):
    id: UUID
    status: AdStatus
    clicks: int
    impressions: int
    priority_score: float
    view_count: int
    created_by_id: Optional[UUID]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SponsoredAdShortResponse(BaseModel):
    id: UUID
    title: str
    target_id: UUID
    target_type: SponsoredTargetType
    tag_type: SponsoredTagType
    view_count: int
