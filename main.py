# -*- coding: utf-8 -*-
"""
mini_rpg — зомби-апокалипсис мини-RPG.

"""

import combat
import story
import ui
from models import Hero
from world import GameWorld

def run_game():
    """Главный игровой цикл: заставка, герой, карта, бой."""
    ui.show_start()
    hero = Hero(ui.ask_name())
    world = GameWorld()

    # главный цикл: локация зачищена — переход; иначе — бой
    while True:
        loc = world.current

        if loc.is_cleared():
            if world.is_last():
                ui.show_victory(hero)
                return
            print()
            print(f"  ▶ {loc.name} зачищена. Переход...")
            print()
            world.advance()
            continue

        # показать локацию и начать цикл боя до полной зачистки
        ui.show_location(loc, world.current_index + 1, len(world.locations))

        while loc.enemies:
            ui.show_status(hero, loc)
            print("Команды: 1 (атака) | 2 (защита) | 3 (инвентарь) | 4 (выйти)")
            cmd = ui.ask("Команда: ")

            # --- команда: атака (1 / «атака») ---
            if cmd in ("атака", "1"):
                trap_check(hero, loc, "атака")
                if hero.is_dead():
                    ui.show_defeat(hero)
                    return
                enemy = loc.current_enemy()
                damage = combat.hero_damage(hero)
                enemy.hp -= damage
                print(f"Атака: {damage} урона по {enemy.name}.")
                if enemy.hp <= 0:
                    print(f"{enemy.name} уничтожен!")
                    loc.enemies.pop(0)
                    on_enemy_death(hero, loc, enemy)
                else:
                    deal_enemy_turn(hero, loc, enemy)
                    if hero.is_dead():
                        ui.show_defeat(hero)
                        return

            # --- команда: защита (2 / «защита») ---
            elif cmd in ("защита", "2"):
                enemy = loc.current_enemy()
                damage = combat.enemy_damage(enemy, hero, defend=True)
                hero.hp -= damage
                print(f"Защита: {enemy.name} наносит {damage} урона.")
                if hero.is_dead():
                    ui.show_defeat(hero)
                    return
                # бонус защиты: герой восстанавливает 10 HP (остановка в бою)
                before = hero.hp
                hero.hp = min(hero.max_hp, hero.hp + 10)
                if hero.hp > before:
                    print(f"Герой восстанавливает 10 HP: {before} → {hero.hp}.")

            # --- команда: инвентарь (3 / «инвентарь») ---
            elif cmd in ("инвентарь", "3"):
                result = use_item_menu(hero, loc)
                if result is None:
                    continue
                if result == "heal":
                    if loc.enemies:
                        enemy = loc.current_enemy()
                        deal_enemy_turn(hero, loc, enemy)
                        if hero.is_dead():
                            ui.show_defeat(hero)
                            return
                elif isinstance(result, tuple) and result[0] == "grenade":
                    trap_check(hero, loc, "граната")
                    if hero.is_dead():
                        ui.show_defeat(hero)
                        return
                    _, damage = result
                    enemy = loc.current_enemy()
                    enemy.hp -= damage
                    print(f"Граната: {damage} урона по {enemy.name}.")
                    if enemy.hp <= 0:
                        print(f"{enemy.name} уничтожен!")
                        loc.enemies.pop(0)
                        on_enemy_death(hero, loc, enemy)
                    else:
                        deal_enemy_turn(hero, loc, enemy)
                if hero.is_dead():
                    ui.show_defeat(hero)
                    return

            # --- пропуск раунда: пусто / «отмена» / 0 ---
            elif cmd in ("", "отмена", "0"):
                continue

            # --- команда: выход (4 / «выйти») ---
            elif cmd in ("выйти", "выход", "exit", "quit", "4"):
                if ui.ask_yes_no("Вы действительно хотите выйти? (да/нет): "):
                    print("Выход из игры...")
                    return

            else:
                print("Неизвестная команда. Попробуй 1 (атака), 2 (защита) или 3 (инвентарь).")

            print()

            if loc.is_cleared():
                break

        if loc.is_cleared():
            if world.is_last():
                ui.show_victory(hero)
                return
            print()
            print(f"  ▶ {loc.name} зачищена. Переход...")
            print()
            world.advance()

def trap_check(hero, loc, _cmd):
    """Ловушка в локации: случайное срабатывание (при атаке / гранате)."""
    if loc.traps and combat.trap_triggers():
        damage = combat.trap_damage()
        hero.hp -= damage
        print(f"Ловушка! Героя ранят на {damage}.")

def deal_enemy_turn(hero, loc, enemy):
    """Зомби наносит урон герою в текущем раунде."""
    damage = combat.enemy_damage(enemy, hero, defend=False)
    hero.hp -= damage
    print(f"{enemy.name} наносит {damage} урона.")

def on_enemy_death(hero, loc, enemy):
    """При смерти зомби: выдаём опыт, при зачистке локации — дропы."""
    leveled = hero.add_xp(enemy.xp)
    print(f"Добыто опыта: {enemy.xp} (уровень {hero.level}).")
    if leveled:
        print(f"Уровень повышения! {hero.level}. HP={hero.max_hp}, ATK={hero.attack}, DEF={hero.defense}.")

    if loc.is_cleared():
        for item_name in loc.drops:
            hero.add_item(item_name)
            print(f"Локация зачищена. Получен предмет: {item_name}.")

def use_item_menu(hero, loc):
    """Меню предметов. Возвращает None, 'heal' или ('grenade', damage)."""
    if not hero.inventory:
        print("Инвентарь пуст.")
        return None

    print("Инвентарь:")
    for i, item in enumerate(hero.inventory, start=1):
        print(f"  {i}. {item}")
    print("  0. назад")

    choice = ui.ask("Выбери предмет (номер): ")
    try:
        idx = int(choice)
    except ValueError:
        print("Неизвестная команда.")
        return None

    if idx == 0:
        return None

    if 1 <= idx <= len(hero.inventory):
        item = hero.use_item(idx - 1)
        from config import ITEM_SPEC
        spec = ITEM_SPEC[item.name]

        if spec.get("heal"):
            heal = spec["heal"]
            before = hero.hp
            hero.hp = min(hero.max_hp, hero.hp + heal)
            print(f"{item.name}: здоровье {before} → {hero.hp} (+{heal}).")
            return "heal"

        if spec.get("damage"):
            damage = spec["damage"]
            print(f"{item.name}: готов нанести {damage} урона.")
            return ("grenade", damage)

    print("Не то. Попробуй ещё раз.")
    return None

# --- точка входа: перехват прерывания (Ctrl+C / EOF) ---
if __name__ == "__main__":
    # дать пользователю время прочитать финальный экран,
    # пока окно .exe не закроется само (именно поэтому в .bat есть pause)
    try:
        run_game()
    except EOFError:
        print()
        print("Игра прервана.")
    except KeyboardInterrupt:
        print()
        print("Игра прервана.")
    finally:
        try:
            input("Нажмите Enter для выхода...")
        except EOFError:
            pass
