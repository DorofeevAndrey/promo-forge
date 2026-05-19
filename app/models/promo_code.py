"""
Pydantic models for promo code data validation
"""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class PromoCodeCreate(BaseModel):
    """Model for creating a new promo code"""

    discount_percent: int = Field(
        ..., ge=1, le=100, description="Discount percentage (1-100)"
    )
    expiration_date: date = Field(
        ..., description="Expiration date in YYYY-MM-DD format"
    )
    usage_limit: int = Field(..., ge=1, description="Maximum number of uses")

    @field_validator("expiration_date")
    @classmethod
    def validate_expiration_date(cls, v: date) -> date:
        """Validate that expiration date is in the future"""
        if v < date.today():
            raise ValueError("Expiration date must be today or in the future")
        return v


class PromoCodeValidate(BaseModel):
    """Model for validating a promo code"""

    code: str = Field(..., min_length=1, description="Promo code to validate")


class PromoCodeResponse(BaseModel):
    """Model for promo code response"""

    code: str
    discount_percent: int
    expiration_date: date
    usage_limit: int
    times_used: int
    is_active: bool
    created_at: str


class ValidationResponse(BaseModel):
    """Model for validation response"""

    valid: bool
    message: str
    discount_percent: Optional[int] = None
    remaining_uses: Optional[int] = None
