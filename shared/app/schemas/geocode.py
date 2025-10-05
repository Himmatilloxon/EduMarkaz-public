from pydantic import BaseModel


class AddressRequest(BaseModel):
    address: str


class CoordinatesRequest(BaseModel):
    latitude: float
    longitude: float