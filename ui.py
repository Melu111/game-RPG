# -*- coding: utf-8 -*-
"""ui.py — меню и сообщения игрока."""

import story


def show_start():
    print()
    print("=" * 52)
    print("   Последний рубеж")
    print("   зомби-апокалипсис мини-RPG")
    print("=" * 52)
    print()
    for line in story.INTRO:
        print(line)
    print()


def show_location(location, index, total):
    print()
    print(f"--- Локация {index}/{total}: {location.name} ---")
    print(location.description)
    print()


def show_status(hero, loc):
    print(f"Здоровье: {hero.hp}/{hero.max_hp}   Атака: {hero.attack}   Защита: {hero.defense}   Уровень: {hero.level}   Опыт: {hero.xp}/{hero.xp_required()}")
    if loc.enemies:
        e = loc.enemies[0]
        print(f"Враг: {e.name}   Здоровье: {e.hp}/{e.max_hp}")
    else:
        print("Врагов нет.")


def show_inventory(hero):
    if not hero.inventory:
        print("Инвентарь пуст.")
        return False
    print("Инвентарь:")
    for i, item in enumerate(hero.inventory, start=1):
        print(f"  {i}. {item}")
    return True


def show_use_result(item_name, result_text):
    print(result_text)


def show_victory(hero):
    print()
    print("=" * 52)
    print(story.VICTORY)
    print("=" * 52)
    print(f"Герой: {hero.name}   Уровень: {hero.level}   Опыт: {hero.xp}")


def show_defeat(hero):
    print()
    print("=" * 52)
    print(story.DEFEAT)
    print("=" * 52)
    print(f"Герой: {hero.name}   Здоровье: 0   Уровень: {hero.level}")


def ask_name():
    while True:
        name = input("Введите имя героя: ").strip()
        if name:
            return name
        print("Имя не может быть пустым. Попробуй ещё раз.")


def ask(prompt="Команда: "):
    return input(prompt).strip().lower()


def ask_yes_no(prompt):
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("да", "y", "yes", "1"):
            return True
        if answer in ("нет", "n", "no", "0"):
            return False
        print("Ответь 'да' или 'нет'.")


def show_message(text):
    print(text)
