# -*- coding: utf-8 -*-
"""world.py — Location, GameWorld."""

import config
from models import Location


class GameWorld:
    """Карта локаций и текущая позиция героя."""

    def __init__(self):
        self.locations = [Location(spec, i) for i, spec in enumerate(config.LOCATIONS)]
        self.current_index = 0

    @property
    def current(self):
        return self.locations[self.current_index]

    def is_last(self):
        return self.current_index == len(self.locations) - 1

    def advance(self):
        """Переходит к следующей локации (если врагов нет)."""
        if self.current.is_cleared():
            self.current_index += 1
            return True
        return False
