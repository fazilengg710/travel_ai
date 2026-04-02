from pydantic import BaseModel, Field, field_validator
from typing import List, Optional


# ── Travel Package Model ──────────────────────────────────────────────────────

class TravelPackage(BaseModel):
    id: int
    destination: str
    type: str
    price_per_person: int
    days: int
    highlights: List[str]
    best_season: str


# ── Request / Response Models ─────────────────────────────────────────────────

class TravelChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=10,
        description="Travel query (minimum 10 characters)",
        examples=["I want a beach vacation under ₹1000 per person"],
    )
    budget: Optional[int] = Field(
        None,
        gt=0,
        description="Maximum budget per person in USD (positive integer)",
        examples=[1000],
    )
    travelers: Optional[int] = Field(
        None,
        gt=0,
        description="Number of travelers (positive integer)",
        examples=[2],
    )

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("message must not be blank or whitespace only")
        return v.strip()


class TravelChatResponse(BaseModel):
    user_message: str
    budget: Optional[int]
    travelers: Optional[int]
    filtered_packages_count: int
    ai_suggestion: str
    total_cost: Optional[float] = Field(
        None,
        description="Estimated total cost (price_per_person × travelers × days) if travelers provided",
    )
    recommended_package: Optional[TravelPackage] = None


class PackageListResponse(BaseModel):
    total: int
    budget_filter_applied: bool
    packages: List[TravelPackage]
