# -*- coding: utf-8 -*-
"""models.py — классы игры: Hero, Enemy (подклассы-типы зомби), Item, Inventory, Location."""

import random

import config


class Item:
    """Предмет инвентаря."""

    def __init__(self, name):
        self.name = name
        spec = config.ITEM_SPEC.get(name, {})
        self.heal = spec.get("heal", 0)
        self.damage = spec.get("damage", 0)


class Inventory:
    """Инвентарь героя: список предметов."""

    def __init__(self):
        self.items = []

    def add(self, item_name):
        self.items.append(item_name)

    def remove(self, index):
        item = self.items[index]
        self.items.pop(index)
        return item

    def is_empty(self):
        return len(self.items) == 0

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(self.items)


class Hero:
    """Персонаж: имя, здоровье, атака, защита, уровень, опыт, инвентарь."""

    def __init__(self, name):
        self.name = name
        self.hp = config.HERO_HP
        self.max_hp = config.HERO_HP
        self.attack = config.HERO_ATTACK
        self.defense = config.HERO_DEFENSE
        self.level = 1
        self.xp = 0
        self.inventory = Inventory()

    def xp_required(self):
        return self.level * config.XP_PER_LEVEL

    def add_xp(self, amount):
        """Добавляет опыт, повышает уровень (если хватило). Возвращает True, если повысились."""
        self.xp += amount
        leveled_up = False
        while self.xp >= self.xp_required():
            self.xp -= self.xp_required()
            self.level += 1
            self.max_hp += config.HP_PER_LEVEL
            self.hp = min(self.max_hp, self.hp + config.HP_PER_LEVEL)
            self.attack += config.ATTACK_PER_LEVEL
            self.defense += config.DEFENSE_PER_LEVEL
            leveled_up = True
        return leveled_up

    def add_item(self, item_name):
        self.inventory.add(item_name)

    def use_item(self, index):
        """Использует предмет по индексу. Возвращает Item или None."""
        if index < 0 or index >= len(self.inventory):
            return None
        name = self.inventory.remove(index)
        return Item(name)

    def is_dead(self):
        return self.hp <= 0


class Enemy:
    """Зомби: здоровье, урон, опыт."""

    def __init__(self, type_id):
        spec = config.ZOMBIE_TYPES[type_id]
        self.type_id = type_id
        self.name = spec["name"]
        self.hp = spec["hp"]
        self.max_hp = spec["hp"]
        self.attack_min = spec["attack_min"]
        self.attack_max = spec["attack_max"]
        self.xp = spec["xp"]

    def deal_damage(self):
        return random.randint(self.attack_min, self.attack_max)

    def is_dead(self):
        return self.hp <= 0


class Location:
    """Локация: описание, враги, дроп."""

    def __init__(self, spec, index):
        self.index = index
        self.name = spec["name"]
        self.description = spec["description"]
        self.drops = list(spec["drops"])
        self.traps = spec.get("traps", False)
        self.enemies = [Enemy(t) for t in spec["enemies"]]

    def is_cleared(self):
        return len(self.enemies) == 0

    def current_enemy(self):
        return self.enemies[0] if self.enemies else None
