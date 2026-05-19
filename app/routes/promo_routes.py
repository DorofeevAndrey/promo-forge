"""
API routes for promo code operations
"""
from fastapi import APIRouter, HTTPException
from typing import List

from app.models import (
    PromoCodeCreate,
    PromoCodeValidate,
    PromoCodeResponse,
    ValidationResponse
)
from app.services import PromoCodeService

router = APIRouter(prefix="/api", tags=["promo"])


@router.post("/generate", response_model=PromoCodeResponse)
async def generate_promo_code(data: PromoCodeCreate):
    """
    Generate a new promo code

    Args:
        data: PromoCodeCreate model with discount_percent, expiration_date, usage_limit

    Returns:
        PromoCodeResponse with generated code and details
    """
    try:
        promo = PromoCodeService.create_promo_code(
            discount_percent=data.discount_percent,
            expiration_date=data.expiration_date,
            usage_limit=data.usage_limit
        )
        return PromoCodeResponse(**promo.to_dict())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate promo code: {str(e)}")


@router.post("/validate", response_model=ValidationResponse)
async def validate_promo_code(data: PromoCodeValidate):
    """
    Validate a promo code

    Args:
        data: PromoCodeValidate model with code

    Returns:
        ValidationResponse with validation status and details
    """
    try:
        result = PromoCodeService.validate_promo_code(data.code.upper())
        return ValidationResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to validate promo code: {str(e)}")


@router.get("/promo-codes", response_model=List[PromoCodeResponse])
async def get_all_promo_codes():
    """
    Get all promo codes

    Returns:
        List of PromoCodeResponse objects
    """
    try:
        promos = PromoCodeService.get_all_promo_codes()
        return [PromoCodeResponse(**promo.to_dict()) for promo in promos]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve promo codes: {str(e)}")
