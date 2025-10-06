import asyncio
import aiohttp
import json
from typing import Dict, Optional
from datetime import datetime, timedelta
import logging
from ..models.calculation import ExchangeRates, Currency

logger = logging.getLogger(__name__)


class CurrencyService:
    """Service for handling currency conversion and exchange rates"""
    
    def __init__(self):
        self.cache: Optional[ExchangeRates] = None
        self.cache_ttl = timedelta(hours=4)  # Cache for 4 hours
        self.api_url = "https://api.exchangerate-api.io/v4/latest/USD"
        
        # Fallback static rates (used if API is unavailable)
        self.fallback_rates = {
            "USD": 1.0,
            "EUR": 0.85,
            "GBP": 0.73,
            "CAD": 1.35,
            "AUD": 1.45,
            "JPY": 110.0,
            "CHF": 0.92,
            "SEK": 10.5,
            "NOK": 10.8,
            "DKK": 6.3
        }
        
        self.supported_currencies = [
            Currency(code="USD", name="US Dollar", symbol="$"),
            Currency(code="EUR", name="Euro", symbol="€"),
            Currency(code="GBP", name="British Pound", symbol="£"),
            Currency(code="CAD", name="Canadian Dollar", symbol="C$"),
            Currency(code="AUD", name="Australian Dollar", symbol="A$"),
            Currency(code="JPY", name="Japanese Yen", symbol="¥"),
            Currency(code="CHF", name="Swiss Franc", symbol="CHF"),
            Currency(code="SEK", name="Swedish Krona", symbol="kr"),
            Currency(code="NOK", name="Norwegian Krone", symbol="kr"),
            Currency(code="DKK", name="Danish Krone", symbol="kr"),
        ]
    
    async def get_exchange_rates(self) -> ExchangeRates:
        """Get current exchange rates, using cache if available"""
        
        # Check cache first
        if (self.cache and 
            datetime.utcnow() - self.cache.updated_at < self.cache_ttl):
            return self.cache
        
        # Try to fetch from API
        try:
            rates = await self._fetch_rates_from_api()
            if rates:
                self.cache = ExchangeRates(
                    base="USD",
                    rates=rates,
                    updated_at=datetime.utcnow()
                )
                return self.cache
        except Exception as e:
            logger.warning(f"Failed to fetch exchange rates from API: {e}")
        
        # Fall back to static rates
        logger.info("Using fallback exchange rates")
        self.cache = ExchangeRates(
            base="USD",
            rates=self.fallback_rates,
            updated_at=datetime.utcnow()
        )
        return self.cache
    
    async def _fetch_rates_from_api(self) -> Optional[Dict[str, float]]:
        """Fetch exchange rates from external API"""
        try:
            timeout = aiohttp.ClientTimeout(total=10)  # 10 second timeout
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(self.api_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Filter to only supported currencies
                        supported_codes = {c.code for c in self.supported_currencies}
                        filtered_rates = {
                            code: rate for code, rate in data.get("rates", {}).items()
                            if code in supported_codes
                        }
                        
                        # Ensure USD is included
                        filtered_rates["USD"] = 1.0
                        
                        return filtered_rates
                    else:
                        logger.warning(f"Exchange rate API returned status {response.status}")
                        return None
        except asyncio.TimeoutError:
            logger.warning("Exchange rate API request timed out")
            return None
        except Exception as e:
            logger.error(f"Error fetching exchange rates: {e}")
            return None
    
    def get_supported_currencies(self) -> list[Currency]:
        """Get list of supported currencies"""
        return self.supported_currencies
    
    def convert_amount(self, amount: float, from_currency: str, to_currency: str, 
                     rates: Optional[ExchangeRates] = None) -> float:
        """Convert amount between currencies"""
        if from_currency == to_currency:
            return amount
        
        if not rates:
            # Use cached rates if available, otherwise fallback
            rates_data = self.cache.rates if self.cache else self.fallback_rates
        else:
            rates_data = rates.rates
        
        # Convert to USD first, then to target currency
        from_rate = rates_data.get(from_currency, 1.0)
        to_rate = rates_data.get(to_currency, 1.0)
        
        usd_amount = amount / from_rate
        return usd_amount * to_rate
    
    def format_currency(self, amount: float, currency_code: str) -> str:
        """Format amount with appropriate currency symbol"""
        currency = next(
            (c for c in self.supported_currencies if c.code == currency_code), 
            None
        )
        
        if not currency:
            return f"{amount:,.2f} {currency_code}"
        
        if currency_code == "JPY":
            # Japanese Yen doesn't use decimal places
            return f"{currency.symbol}{amount:,.0f}"
        else:
            return f"{currency.symbol}{amount:,.2f}"


# Global instance
currency_service = CurrencyService()