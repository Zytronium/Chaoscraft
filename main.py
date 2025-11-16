#!/usr/bin/env python3
"""
24/7 Minecraft Chaos Script
Triggers random events on the server at random intervals
"""
import random
import sys
import os
import time
import multiprocessing
from datetime import datetime

# Get the parent directory of the current script's location
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Pycraft_Rcon"))
sys.path.insert(0, parent_dir)

from pycraftCommands import *


# ========== REUSED FUNCTIONS FROM BOT ==========

def give_random_gear(player):
    """
    Gives a player 1 to 4 random pieces of randomly enchanted diamond gear
    :param player: Username of player
    :return: List of items given (minus the enchantments)
    """
    if player == "@r":
        player = get_random_player()

    # Define available diamond gear
    diamond_gear = [
        "enchanted_golden_apple",
        "enchanted_golden_apple",
        "diamond_helmet",
        "diamond_chestplate",
        "diamond_leggings",
        "diamond_boots",
        "diamond_sword",
        "diamond_pickaxe",
        "diamond_axe",
        "diamond_shovel",
        "diamond_hoe"
    ]

    # Sample enchantments per item type
    enchantments_by_item = {
        "enchanted_golden_apple": [""],
        "diamond_helmet": ["vanishing_curse", "binding_curse", "protection", "aqua_affinity", "respiration", "unbreaking", "mending"],
        "diamond_chestplate": ["vanishing_curse", "binding_curse", "protection", "thorns", "blast_protection", "unbreaking", "mending"],
        "diamond_leggings": ["vanishing_curse", "binding_curse", "protection", "fire_protection", "unbreaking", "mending"],
        "diamond_boots": ["vanishing_curse", "binding_curse", "feather_falling", "depth_strider", "protection", "unbreaking", "mending"],
        "diamond_sword": ["vanishing_curse", "sharpness", "looting", "unbreaking", "fire_aspect", "knockback", "mending"],
        "diamond_pickaxe": ["vanishing_curse", "efficiency", "fortune", "unbreaking", "silk_touch", "mending"],
        "diamond_axe": ["vanishing_curse", "sharpness", "efficiency", "unbreaking", "fortune", "mending"],
        "diamond_shovel": ["vanishing_curse", "efficiency", "unbreaking", "fortune", "silk_touch", "mending"],
        "diamond_hoe": ["vanishing_curse", "efficiency", "unbreaking", "fortune", "silk_touch", "mending"]
    }

    # Function to build item_data string with random enchantments
    def random_item_data(item_name, max_enchants=3):
        enchantments = enchantments_by_item.get(item_name, [])
        chosen = random.sample(enchantments, k=random.randint(1, min(max_enchants, len(enchantments))))
        nbt_enchants = ",".join(f"'{ench}':{1 if ench in ["silk_touch", "mending", "vanishing_curse", "binding_curse"] else random.randint(1, 5)}" for ench in chosen)
        return f'[enchantments={{{nbt_enchants}}}]'

    chosen_items = random.sample(diamond_gear, k=random.randint(1, 4))
    for item in chosen_items:
        item_data = random_item_data(item)
        give(player, item, item_data=item_data if item != "enchanted_golden_apple" else "")

    return chosen_items


# ========== RANDOM EVENT HANDLERS ==========

def event_smite(player):
    """Smite a player"""
    printmc(f"The gods have chosen {player} for divine punishment!", color="yellow", itallic=True)
    smite(player)
    return f"Smited {player}"


def event_nuke(player):
    """Launch a nuke at a player"""
    t_minus = random.randint(15, 30)
    printmc(f"ALERT: Nuclear strike inbound on {player}! T-minus {t_minus} seconds!", color="red", bold=True)
    multiprocessing.Process(target=nuke_countdown, args=(player, t_minus, 10)).start()
    return f"Nuclear strike on {player} (T-{t_minus}s)"


def event_bats(player):
    """Summon bats on a player"""
    count = random.randint(5, 25)
    printmc(f"A swarm of bats descends upon {player}!", color="gray", itallic=True)
    for _ in range(count):
        summon("bat", player)
    return f"Summoned {count} bats on {player}"


def event_silverfish(player):
    """Summon silverfish on a player"""
    count = random.randint(3, 15)
    printmc(f"The ground erupts with silverfish beneath {player}!", color="gray", itallic=True)
    for _ in range(count):
        summon("silverfish", player)
    return f"Summoned {count} silverfish on {player}"


def event_zombie_raid(player):
    """Summon zombie horde on a player"""
    count = random.randint(5, 20)
    printmc(f"It's the zombie apocalypse! At least for {player}!", color="dark_green", itallic=True)
    for _ in range(count):
        zombie_type = random.choice(["zombie", "husk", "drowned"])
        summon(zombie_type, player)
    return f"Summoned {count} zombies on {player}"


def event_creeper(player):
    """Summon a creeper on a player"""
    printmc(f"That'ssss a nice health bar you have there, {player}...", color="green", itallic=True)
    summon("creeper", player)
    return f"Summoned creeper on {player}"


def event_anvil(player):
    """Drop anvil on a player"""
    printmc(f"Stay still, {player}, or you may blow up!", color="red", bold=True)
    x, y, z = get_entity_coordinates(player)
    y += 10
    summon("falling_block", x, y, z, dimension=get_entity_dimension(player),
           custom_data={"BlockState": {"Name": "minecraft:anvil"}, "NoGravity": "0b", "Time": 1,
                       "DropItem": "0b", "CancelDrop": "0b", "HurtEntities": "1b",
                       "FallHurtMax": 1500, "fall_distance": "0f", "FallHurtAmount": "2f"})
    sleep(2)
    printmc(f"Just kidding!", color="gray", itallic=True)

    return f"Dropped anvil on {player}"


def event_heal(player):
    """Heal a player"""
    printmc(f"Divine light heals {player}'s wounds.", color="gold", itallic=True)
    run(f"effect give {player} minecraft:instant_health 5 250 true")
    return f"Healed {player}"


def event_feed(player):
    """Feed a player"""
    printmc(f"A feast appears before {player}!", color="gold", itallic=True)
    run(f"effect give {player} minecraft:saturation 5 250 true")
    return f"Fed {player}"


def event_launch(player):
    """Launch a player into the air"""
    printmc(f"{player} suddenly feels lighter than air!", color="aqua", itallic=True)
    run(f"effect give {player} minecraft:levitation 1 {random.randint(30, 200)} true")
    return f"Launched {player} into the sky"


def event_bless(player):
    """Give player enchanted gear"""
    printmc(f"{player} has been blessed by the heavens!", color="light_purple", itallic=True)
    gear = give_random_gear(player)
    return f"Blessed {player} with {len(gear)} items"


async def event_orbital_blast(player):
    """Trigger orbital laser"""
    intensity = random.uniform(3.0, 25.0)
    printmc(f"An orbital space laser strike has been authorized on {player}!", color="red", bold=True)
    try:
        x, y, z = get_entity_coordinates(player)
        await orbital_laser(player, intensity, (x, y, z))
        printmc(f"Orbital laser hit {player} with intensity {intensity:.1f}!", color="red")
    except Exception as e:
        printmc(f"The orbital space laser satellite has malfunctioned. {player} has been spared.", color="gray", itallic=True)
        print(f"Warning: Could not trigger orbital blast: {e}")
    return f"Orbital blast on {player} (intensity: {intensity:.1f})"


def event_herobrine():
    """Summon Herobrine message"""
    printmc("He is coming...")
    sleep(5)
    herobrine(True)
    return "Summoned Herobrine"


# ========== EVENT CONFIGURATION ==========

# Weighted list of events: (function, weight, is_positive)
# Higher weight = more likely to occur
# is_positive determines if it's a helpful or harmful event
EVENTS = [
    (event_smite, 8, False),
    (event_nuke, 3, False),
    (event_bats, 5, False),
    (event_silverfish, 4, False),
    (event_zombie_raid, 6, False),
    (event_creeper, 8, False),
    (event_anvil, 9, False),
    (event_heal, 12, True),
    (event_feed, 12, True),
    (event_launch, 8, False),
    (event_bless, 7, True),
    (event_orbital_blast, 5, False),
    (event_herobrine, 2, False),
]


# ========== MAIN SCRIPT LOGIC ==========

def get_weighted_event():
    """Select a random event based on weights"""
    functions, weights, _ = zip(*EVENTS)
    return random.choices(functions, weights=weights, k=1)[0]


async def trigger_random_event():
    """Trigger a random event on a random player"""
    try:
        # Get online players
        players = get_player_list()

        if not players:
            return None

        # Pick random player
        player = random.choice(players)

        # Pick random event
        event_func = get_weighted_event()

        # Special case for Herobrine (doesn't need a player)
        if event_func == event_herobrine:
            result = event_func()
        # Handle async events
        elif event_func == event_orbital_blast:
            result = await event_func(player)
        else:
            result = event_func(player)

        return result

    except Exception as e:
        print(f"Error triggering event: {e}")
        return None


def log(message):
    """Print timestamped log message"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


async def main_loop():
    """Main 24/7 loop"""
    log("=== Minecraft Chaos Script Started ===")
    printmc("Chaos mode activated is now active. Expect the unexpected!", color="red", bold=True)

    consecutive_errors = 0
    max_consecutive_errors = 5

    while True:
        try:
            # Check if players are online
            players = get_player_list()

            if not players:
                log("No players online. Waiting...")
                consecutive_errors = 0  # Reset error counter
                time.sleep(30)  # Check every 30 seconds
                continue

            # Players are online, wait random interval
            wait_time = random.uniform(15, 120)  # 15 seconds to 2 minutes
            log(f"{len(players)} player(s) online. Next event in {wait_time:.1f}s")
            time.sleep(wait_time)

            # Trigger event
            result = await trigger_random_event()
            if result:
                log(f"Event triggered: {result}")
                consecutive_errors = 0  # Reset error counter on success
            else:
                log("Event trigger returned None (no players or error)")

        except KeyboardInterrupt:
            log("Shutting down...")
            printmc("Chaos script deactivated. For now...", color="red", itallic=True)
            break

        except Exception as e:
            consecutive_errors += 1
            log(f"Error in main loop: {e}")

            if consecutive_errors >= max_consecutive_errors:
                log(f"Too many consecutive errors ({consecutive_errors}). Shutting down.")
                printmc("Chaos mode encountered critical errors and shut down.", color="red")
                break

            # Wait before retrying
            time.sleep(10)


if __name__ == "__main__":
    try:
        import asyncio
        asyncio.run(main_loop())
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
