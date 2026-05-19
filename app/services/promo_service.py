"""
Business logic for promo code operations
"""

import os
import hmac
import hashlib
import secrets
from datetime import date
from typing import List, Dict

from app.storage import storage
from app.storage.memory_storage import PromoCodeData


class PromoCodeService:
    """Service class for promo code operations"""

    @staticmethod
    def _get_secret_key() -> bytes:
        """Get SECRET_KEY from environment variables"""
        secret = os.getenv("SECRET_KEY")
        if not secret:
            raise ValueError("SECRET_KEY not found in environment variables")
        return secret.encode("utf-8")

    @staticmethod
    def generate_code() -> str:
        """
        Generate a secure promo code with HMAC signature
        Format: RANDOM-SIGNATURE (e.g., ABC123-XY45)
        """
        secret_key = PromoCodeService._get_secret_key()

        # Generate random part (6 characters)
        random_part = secrets.token_hex(3).upper()

        # Generate HMAC signature (first 4 chars)
        signature = (
            hmac.new(secret_key, random_part.encode("utf-8"), hashlib.sha256)
            .hexdigest()[:4]
            .upper()
        )

        # Combine: RANDOM-SIGNATURE
        code = f"{random_part}-{signature}"

        # Ensure code doesn't already exist
        if storage.code_exists(code):
            return PromoCodeService.generate_code()

        return code

    @staticmethod
    def verify_code_signature(code: str) -> bool:
        """Verify that promo code has valid HMAC signature"""
        try:
            secret_key = PromoCodeService._get_secret_key()

            # Split code into parts
            parts = code.split("-")
            if len(parts) != 2:
                return False

            random_part, provided_signature = parts

            # Calculate expected signature
            expected_signature = (
                hmac.new(secret_key, random_part.encode("utf-8"), hashlib.sha256)
                .hexdigest()[:4]
                .upper()
            )

            # Compare signatures securely
            return hmac.compare_digest(provided_signature, expected_signature)
        except Exception:
            return False

    @staticmethod
    def create_promo_code(
        discount_percent: int, expiration_date: date, usage_limit: int
    ) -> PromoCodeData:
        """Create a new promo code and store it"""
        # Business rule: validate expiration date is in the future
        if expiration_date < date.today():
            raise ValueError("Expiration date must be in the future")

        code = PromoCodeService.generate_code()

        promo_data = PromoCodeData(
            code=code,
            discount_percent=discount_percent,
            expiration_date=expiration_date,
            usage_limit=usage_limit,
        )

        storage.add_promo_code(promo_data)
        return promo_data

    @staticmethod
    def validate_promo_code(code: str) -> Dict[str, any]:
        """
        Validate a promo code and return validation result

        Returns:
            dict with keys: valid, message, discount_percent, remaining_uses
        """
        # Verify code signature first
        if not PromoCodeService.verify_code_signature(code):
            return {
                "valid": False,
                "message": "Invalid promo code format or signature",
                "discount_percent": None,
                "remaining_uses": None,
            }

        # Check if code exists
        promo = storage.get_promo_code(code)
        if not promo:
            return {
                "valid": False,
                "message": "Promo code not found",
                "discount_percent": None,
                "remaining_uses": None,
            }

        # Check if expired
        if promo.expiration_date < date.today():
            return {
                "valid": False,
                "message": "Promo code has expired",
                "discount_percent": promo.discount_percent,
                "remaining_uses": 0,
            }

        # Check usage limit
        if promo.times_used >= promo.usage_limit:
            return {
                "valid": False,
                "message": "Promo code usage limit reached",
                "discount_percent": promo.discount_percent,
                "remaining_uses": 0,
            }

        # Code is valid
        remaining = promo.usage_limit - promo.times_used
        return {
            "valid": True,
            "message": "Promo code is valid",
            "discount_percent": promo.discount_percent,
            "remaining_uses": remaining,
        }

    @staticmethod
    def use_promo_code(code: str) -> bool:
        """Mark a promo code as used (increment usage counter)"""
        return storage.increment_usage(code)

    @staticmethod
    def get_all_promo_codes() -> List[PromoCodeData]:
        """Get all promo codes"""
        return storage.get_all_promo_codes()
