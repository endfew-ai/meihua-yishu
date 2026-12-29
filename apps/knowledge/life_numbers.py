"""Re-export life number engine from `meihua_yishu.knowledge`."""

from meihua_yishu.knowledge import (
    LIFE_NUMBER_ALGORITHM_VERSION,
    LIFE_NUMBER_ARCHETYPES,
    calculate_life_number,
)

__all__ = [
    "LIFE_NUMBER_ALGORITHM_VERSION",
    "LIFE_NUMBER_ARCHETYPES",
    "calculate_life_number",
]
