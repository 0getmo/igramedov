from enum import Enum
from dataclasses import dataclass
from typing import Tuple


class SmileyState(Enum):
    NEUTRAL = 0
    HAPPY = 1
    VERY_HAPPY = 2
    ORGASM = 3


@dataclass
class Achievement:
    """Система достижений"""
    id: str
    name: str
    description: str
    target_value: int
    unlocked: bool = False
    badge_color: Tuple[int, int, int] = (255, 200, 100)