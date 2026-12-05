from pydantic import BaseModel, ConfigDict, Field


class LocationConsentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enabled: bool


class LocationSampleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_m: float = Field(ge=0, le=5000)
