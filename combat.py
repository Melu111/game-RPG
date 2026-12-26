# -*- coding: utf-8 -*-
"""combat.py — расчёт урона и цикл боя."""

import random

import config


def hero_damage(hero):
    """Урон героя в одном раунде."""
    return hero.attack


def enemy_damage(enemy, hero, defend=False):
    """Урон зомби в одном раунде.

    defend=True — раунд защиты: урон снижается в два раза до учёта защиты героя.
    """
    base = enemy.deal_damage()
    if defend:
        base = base // 2
    actual = base - hero.defense
    return max(1, actual)


def trap_triggers():
    return random.random() < config.TRAP_CHANCE


def trap_damage():
    return config.TRAP_DAMAGE
