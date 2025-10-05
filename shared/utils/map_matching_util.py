from typing import Optional

from shared.enums import UzbRegions
from shared.utils.normalize_unicode import normalize


def match_uzb_region(region_name: str, city_name: Optional[str] = None) -> UzbRegions:
    """Maps region names (from Google Maps) to UzbRegions enum."""

    if not region_name:
        return UzbRegions.unknown

    region_name = normalize(region_name.strip().lower().replace("viloyati", "").strip())
    city_name = normalize(city_name.strip().lower() if city_name else "")

    print(f"DEBUG: normalized_region = {region_name}")
    print(f"DEBUG: normalized_city = {city_name}")

    mapping = {
        "toshkent": UzbRegions.tashkent,
        "andijon": UzbRegions.andijan,
        "namangan": UzbRegions.namangan,
        "farg'ona": UzbRegions.fergana,
        "fergana": UzbRegions.fergana,
        "samarqand": UzbRegions.samarkand,
        "samarkand": UzbRegions.samarkand,
        "buxoro": UzbRegions.bukhara,
        "bukhara": UzbRegions.bukhara,
        "xorazm": UzbRegions.khorezm,
        "khorezm": UzbRegions.khorezm,
        "navoiy": UzbRegions.navoi,
        "navoi": UzbRegions.navoi,
        "jizzax": UzbRegions.jizzakh,
        "jizzakh": UzbRegions.jizzakh,
        "sirdaryo": UzbRegions.syrdarya,
        "syrdarya": UzbRegions.syrdarya,
        "surxondaryo": UzbRegions.surkhandarya,
        "surkhandarya": UzbRegions.surkhandarya,
        "qashqadaryo": UzbRegions.kashkadarya,
        "kashkadarya": UzbRegions.kashkadarya,
        "qarakalpakstan": UzbRegions.karakalpakstan,
        "karakalpakstan": UzbRegions.karakalpakstan,
    }

    # Special case for Tashkent City
    if city_name == "tashkent":
        return UzbRegions.tashkentCity

    for key, val in mapping.items():
        if key in region_name:
            return val

    return UzbRegions.unknown

