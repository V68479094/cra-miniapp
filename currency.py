from config import STAR_TO_RUB

STAR_SYMBOL = "⭐"


def format_stars(value: float, with_symbol: bool = True) -> str:
    try:
        formatted = f"{float(value):.2f}"
    except Exception:
        return str(value)
    return f"{formatted} {STAR_SYMBOL}" if with_symbol else formatted


def format_rub(value: float) -> str:
    try:
        return f"{float(value):.2f} ₽"
    except Exception:
        return str(value)


def rub_to_stars(amount_rub: float) -> float:
    if STAR_TO_RUB <= 0:
        return 0.0
    return amount_rub / STAR_TO_RUB


def stars_to_rub(stars: float) -> float:
    return stars * STAR_TO_RUB

