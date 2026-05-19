"""
In-memory storage for promo codes using Python dictionaries
"""

from datetime import date, datetime
from typing import Dict, List, Optional


class PromoCodeData:
    """Data class to store promo code information"""

    def __init__(
        self, code: str, discount_percent: int, expiration_date: date, usage_limit: int
    ):
        self.code = code
        self.discount_percent = discount_percent
        self.expiration_date = expiration_date
        self.usage_limit = usage_limit
        self.times_used = 0
        self.created_at = datetime.now().isoformat()

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        is_active = (
            self.times_used < self.usage_limit
            and self.expiration_date >= datetime.now().date()
        )

        return {
            "code": self.code,
            "discount_percent": self.discount_percent,
            "expiration_date": self.expiration_date,
            "usage_limit": self.usage_limit,
            "times_used": self.times_used,
            "is_active": is_active,
            "created_at": self.created_at,
        }


class MemoryStorage:
    """In-memory storage for promo codes"""

    def __init__(self):
        # Dictionary to store promo codes: {code: PromoCodeData}
        self._promo_codes: Dict[str, PromoCodeData] = {}

    def add_promo_code(self, promo_data: PromoCodeData) -> None:
        """Add a new promo code to storage"""
        self._promo_codes[promo_data.code] = promo_data

    def get_promo_code(self, code: str) -> Optional[PromoCodeData]:
        """Get a promo code by its code"""
        return self._promo_codes.get(code)

    def get_all_promo_codes(self) -> List[PromoCodeData]:
        """Get all promo codes sorted by creation date (newest first)"""
        codes = list(self._promo_codes.values())
        codes.sort(key=lambda x: x.created_at, reverse=True)
        return codes

    def increment_usage(self, code: str) -> bool:
        """Increment the usage count for a promo code"""
        promo = self._promo_codes.get(code)
        if promo:
            promo.times_used += 1
            return True
        return False

    def code_exists(self, code: str) -> bool:
        """Check if a promo code exists"""
        return code in self._promo_codes


# Global storage instance
storage = MemoryStorage()
