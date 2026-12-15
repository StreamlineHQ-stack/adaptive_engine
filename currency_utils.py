from typing import Dict, Optional
import requests
import streamlit as st

FX_API_URL = "https://open.er-api.com/v6/latest/USD"

# Fallback rates anchored near current market rates if external FX lookup times out
FALLBACK_RATES: Dict[str, float] = {
    "USD": 1.0,
    "INR": 91.99,
    "EUR": 0.92,
    "GBP": 0.79,
    "AED": 3.67,
    "CAD": 1.38,
    "AUD": 1.52,
}

CURRENCY_META: Dict[str, Dict[str, str]] = {
    "USD": {"symbol": "$", "label": "USD ($)"},
    "INR": {"symbol": "₹", "label": "INR (₹)"},
    "EUR": {"symbol": "€", "label": "EUR (€)"},
    "GBP": {"symbol": "£", "label": "GBP (£)"},
    "AED": {"symbol": "AED ", "label": "AED"},
    "CAD": {"symbol": "CA$", "label": "CAD (CA$)"},
    "AUD": {"symbol": "A$", "label": "AUD (A$)"},
}


@st.cache_data(ttl=21600, show_spinner=False)
def get_usd_rates() -> Dict[str, float]:
    """Fetches live USD-based FX rates (cached for 6 hours) with safe fallbacks."""
    rates = dict(FALLBACK_RATES)
    try:
        resp = requests.get(FX_API_URL, timeout=6)
        if resp.status_code == 200:
            payload = resp.json().get("rates", {})
            for code in rates:
                val = payload.get(code)
                if isinstance(val, (int, float)) and val > 0:
                    rates[code] = float(val)
    except Exception:
        pass
    return rates


def convert_from_usd(usd_amount: float, currency: str = "USD", rates: Optional[Dict[str, float]] = None) -> float:
    active_rates = rates or get_usd_rates()
    rate = active_rates.get(currency, 1.0)
    return float(usd_amount) * rate


def format_usd_price(
    usd_amount: float,
    currency: str = "USD",
    rates: Optional[Dict[str, float]] = None,
    show_usd_ref: bool = True,
) -> str:
    """Formats a USD base price in the selected currency, optionally showing the USD anchor."""
    active_rates = rates or get_usd_rates()
    meta = CURRENCY_META.get(currency, CURRENCY_META["USD"])
    sym = meta["symbol"]

    if currency == "USD":
        if float(usd_amount).is_integer():
            return f"{sym}{int(usd_amount):,}"
        return f"{sym}{usd_amount:,.2f}"

    converted = convert_from_usd(usd_amount, currency, active_rates)
    if currency == "INR":
        local_str = f"{sym}{round(converted):,}"
    else:
        local_str = f"{sym}{converted:,.2f}"

    if show_usd_ref:
        usd_str = f"${int(usd_amount):,}" if float(usd_amount).is_integer() else f"${usd_amount:,.2f}"
        return f"{local_str} ({usd_str})"
    return local_str


def format_usd_range(
    low_usd: float,
    high_usd: float,
    suffix: str = "",
    currency: str = "USD",
    rates: Optional[Dict[str, float]] = None,
) -> str:
    """Formats a USD price range (e.g. $150–$250/mo) converted dynamically."""
    left = format_usd_price(low_usd, currency, rates, show_usd_ref=False)
    right = format_usd_price(high_usd, currency, rates, show_usd_ref=False)
    if currency == "USD":
        return f"{left}–{right}{suffix}"
    return f"{left}–{right}{suffix} (${int(low_usd)}–${int(high_usd)}{suffix})"