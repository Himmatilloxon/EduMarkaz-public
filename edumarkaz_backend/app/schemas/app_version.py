from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional

from shared.enums import PlatformType


class AppVersionBase(BaseModel):
    platform: PlatformType
    version: str
    force_update: Optional[bool] = True
    store_link: Optional[str]

class AppVersionCreate(AppVersionBase):
    pass

class AppVersionUpdate(BaseModel):
    version: Optional[str]
    force_update: Optional[bool]
    store_link: Optional[str]

class AppVersionResponse(AppVersionBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
