from pydantic import BaseModel, ConfigDict, Field


class ProfileIn(BaseModel):
    monthly_income: float = Field(gt=0, description="EGP per month, must be above zero")
    monthly_essentials: float = Field(ge=0, description="EGP per month, cannot be negative")
    onboarding_done: bool = True


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    monthly_income: float
    monthly_essentials: float
    currency: str = "EGP"
    onboarding_done: bool
