"""
player.py
Petani Indonesia bergaya Stardew Valley untuk Pygame:
6 alat (Cangkul, Bibit, Siram, Panen, Kapak, Pancing), kapasitas air gembor
(isi di Sumur/Sungai), inventory lengkap semua produk, & memasak.
"""

import math
import pygame
from config import (
    ALL_SEED_ORDER,
    CropDB,
    GRID_OFFSET_X,
    GRID_OFFSET_Y,
    ITEM_ORDER,
    ItemDB,
    MAX_STAMINA,
    MAX_WATER,
    PLAYER_SIZE,
    PLAYER_SPEED,
    START_COINS,
    START_SEEDS,
    TILE_SIZE,
    TOOL_HOE,
    TOOLS_INFO,
    TreeSeedDB,
    WORLD_HEIGHT,
    WORLD_WIDTH,
    load_pixel_sprite,
)


class Player:
    def __init__(self):
        self.size = PLAYER_SIZE
        self.speed = PLAYER_SPEED
        self.max_stamina = MAX_STAMINA
        self.max_water = MAX_WATER
        self.sprites = {}
        self.tool_sprites = {}
        self._load_sprites()
        self.reset()

    def _load_sprites(self):
        for d in ("down", "up", "left", "right"):
            for f in (0, 1, 2):
                self.sprites[f"{d}_{f}"] = load_pixel_sprite(f"farmer_{d}_{f}", (40, 60))
        for tid, info in TOOLS_INFO.items():
            self.tool_sprites[tid] = load_pixel_sprite(info["icon"], (20, 20))

    def reset(self):
        self.x = GRID_OFFSET_X + 4 * TILE_SIZE + TILE_SIZE / 2
        self.y = GRID_OFFSET_Y + TILE_SIZE / 2
        self.facing = (0, 1)
        self.stamina = self.max_stamina
        self.max_water = MAX_WATER
        self.water_level = self.max_water
        self.hoe_range = 1
        self.water_range = 1
        self.unlocked_upgrades = {}
        self.coins = START_COINS
        self.active_tool = TOOL_HOE
        self.selected_seed = ALL_SEED_ORDER[0]
        self.walk_timer = 0.0
        self.walk_frame = 0
        self.action_timer = 0.0
        self.idle_timer = 0.0

        self.seed_inventory = {sid: START_SEEDS.get(sid, 0) for sid in ALL_SEED_ORDER}
        self.item_inventory = {iid: 0 for iid in ITEM_ORDER}

    def trigger_action_anim(self):
        self.action_timer = 0.16

    def get_rect(self):
        half = self.size / 2
        return pygame.Rect(int(self.x - half), int(self.y - half), self.size, self.size)

    def update(self, dt, keys, obstacles):
        self.idle_timer += dt
        if self.action_timer > 0.0:
            self.action_timer = max(0.0, self.action_timer - dt)

        mx = (-1 if (keys[pygame.K_a] or keys[pygame.K_LEFT]) else 0) + (1 if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) else 0)
        my = (-1 if (keys[pygame.K_w] or keys[pygame.K_UP]) else 0) + (1 if (keys[pygame.K_s] or keys[pygame.K_DOWN]) else 0)
        if mx == 0 and my == 0:
            self.walk_frame = 0
            self.walk_timer = 0.0
            return

        if my != 0 and mx == 0:
            self.facing = (0, my)
        elif mx != 0 and my == 0:
            self.facing = (mx, 0)
        elif self.facing[0] != mx and self.facing[1] != my:
            self.facing = (mx, 0)

        ln = math.hypot(mx, my)
        self._move_and_collide((mx / ln) * self.speed * dt, 0, obstacles)
        self._move_and_collide(0, (my / ln) * self.speed * dt, obstacles)
        self.walk_timer += dt * 8.0
        self.walk_frame = (1, 0, 2, 0)[int(self.walk_timer) % 4]

    def _move_and_collide(self, dx, dy, obstacles):
        half = self.size / 2
        old_x, old_y = self.x, self.y
        self.x = max(40 + half, min(WORLD_WIDTH - 40 - half, self.x + dx))
        self.y = max(76 + half, min(WORLD_HEIGHT - 44 - half, self.y + dy))
        r = self.get_rect()
        for obs in obstacles:
            if r.colliderect(obs):
                self.x, self.y = old_x, old_y
                break

    def get_target_tile(self):
        return math.floor((self.x - GRID_OFFSET_X) / TILE_SIZE) + self.facing[0], math.floor((self.y - GRID_OFFSET_Y) / TILE_SIZE) + self.facing[1]

    def get_interaction_point(self):
        return (self.x + self.facing[0] * self.size * 1.35, self.y + self.facing[1] * self.size * 1.35)

    def has_stamina(self, amt):
        return self.stamina >= amt

    def use_stamina(self, amt):
        if self.stamina < amt:
            return False
        self.stamina = max(0, self.stamina - amt)
        return True

    def add_stamina(self, amt):
        self.stamina = min(self.max_stamina, self.stamina + amt)

    def restore_stamina(self):
        self.stamina = self.max_stamina

    def use_water(self):
        if self.water_level <= 0:
            return False
        self.water_level -= 1
        return True

    def refill_water(self):
        self.water_level = self.max_water

    def select_tool(self, tid):
        self.active_tool = tid

    def select_seed(self, sid):
        if sid in ALL_SEED_ORDER:
            self.selected_seed = sid

    def cycle_seed(self):
        idx = ALL_SEED_ORDER.index(self.selected_seed)
        self.selected_seed = ALL_SEED_ORDER[(idx + 1) % len(ALL_SEED_ORDER)]

    def get_seed_info(self, sid):
        return CropDB[sid] if sid in CropDB else TreeSeedDB[sid]

    def buy_seed(self, sid):
        if sid not in ALL_SEED_ORDER:
            return False, "Bibit tidak ditemukan."
        info = self.get_seed_info(sid)
        price = info["seed_price"]
        if self.coins < price:
            return False, f"Koin kurang! Butuh {price} Koin."
        self.coins -= price
        self.seed_inventory[sid] = self.seed_inventory.get(sid, 0) + 1
        return True, f"Beli 1 {info['name']} (-{price} Koin)."

    def consume_seed(self, sid):
        if self.seed_inventory.get(sid, 0) <= 0:
            return False
        self.seed_inventory[sid] -= 1
        return True

    def add_item(self, iid, qty=1):
        if iid in self.item_inventory:
            self.item_inventory[iid] += qty

    def can_cook(self, recipe):
        return all(self.item_inventory.get(k, 0) >= v for k, v in recipe["ingredients"].items())

    def cook_recipe(self, recipe, eat_now=True):
        if not self.can_cook(recipe):
            return False, f"Bahan kurang! Butuh: {recipe['desc']}"
        for k, v in recipe["ingredients"].items():
            self.item_inventory[k] -= v
        if eat_now:
            self.add_stamina(recipe["stamina"])
            return True, f"Masak & makan {recipe['name']}! (+{recipe['stamina']} Stamina)"
        self.add_item(recipe["id"], 1)
        return True, f"Masak {recipe['name']} berhasil! Siap dijual ({recipe['sell_price']}k)."

    def can_buy_upgrade(self, upg):
        if self.unlocked_upgrades.get(upg["id"], False):
            return False
        return (
            self.coins >= upg["coins"]
            and self.item_inventory.get("kayu", 0) >= upg.get("wood", 0)
            and self.item_inventory.get("besi", 0) >= upg.get("iron", 0)
            and self.item_inventory.get("emas", 0) >= upg.get("gold_ore", 0)
        )

    def buy_upgrade(self, upg):
        uid = upg["id"]
        if self.unlocked_upgrades.get(uid, False):
            return False, None, f"{upg['name']} sudah dimiliki!"
        wood_req = upg.get("wood", 0)
        iron_req = upg.get("iron", 0)
        gold_req = upg.get("gold_ore", 0)
        if self.item_inventory.get("kayu", 0) < wood_req:
            return False, None, f"Kayu kurang! Tebang pohon di Hutan [5] (butuh {wood_req} Kayu)."
        if self.item_inventory.get("besi", 0) < iron_req:
            return False, None, f"Bijih Besi kurang! Tambang batu di Gua Utara [7] (butuh {iron_req} Besi)."
        if self.item_inventory.get("emas", 0) < gold_req:
            return False, None, f"Emas kurang! Tambang bijih emas di Gua Utara [7] (butuh {gold_req} Emas)."
        if self.coins < upg["coins"]:
            return False, None, f"Koin kurang! Butuh {upg['coins']} Koin."
        self.item_inventory["kayu"] -= wood_req
        self.item_inventory["besi"] -= iron_req
        self.item_inventory["emas"] -= gold_req
        self.coins -= upg["coins"]
        self.unlocked_upgrades[uid] = True
        if uid == "hoe_iron":
            self.hoe_range = max(self.hoe_range, 3)
        elif uid == "water_iron":
            self.water_range = max(self.water_range, 3)
            self.max_water = max(self.max_water, 24)
            self.water_level = self.max_water
        elif uid == "gold_tools":
            self.hoe_range = 9
            self.water_range = 9
            self.max_water = 30
            self.water_level = self.max_water
        return True, uid, f"Upgrade {upg['name']} berhasil dipasang!"

    def get_total_inventory_value(self, multiplier=1.0):
        raw = sum(self.item_inventory.get(iid, 0) * ItemDB[iid]["sell_price"] for iid in ITEM_ORDER)
        return int(round(raw * multiplier))

    def sell_all_items(self, multiplier=1.0):
        count = sum(self.item_inventory.values())
        if count == 0:
            return 0, 0
        earned = self.get_total_inventory_value(multiplier)
        self.coins += earned
        for iid in ITEM_ORDER:
            self.item_inventory[iid] = 0
        return earned, count

    def _get_dir_name(self):
        return {(0, -1): "up", (-1, 0): "left", (1, 0): "right"}.get(self.facing, "down")

    def draw(self, surface, cam_x, cam_y):
        dir_name = self._get_dir_name()
        sprite = self.sprites[f"{dir_name}_{self.walk_frame}"]
        bob_y = (-3 if self.walk_frame in (1, 2) else 0) + (-1 if (self.walk_frame == 0 and int(self.idle_timer * 2.5) % 2 == 0) else 0) + (-3 if self.action_timer > 0 else 0)
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        surface.blit(sprite, (sx - 20, sy - 52 + bob_y))

        tsp = self.tool_sprites.get(self.active_tool)
        if tsp is not None:
            sw = 6 if self.action_timer > 0 else 0
            pos = {"left": (sx - 28 - sw, sy - 22), "up": (sx + 10, sy - 28 - sw), "right": (sx + 10 + sw, sy - 22)}.get(dir_name, (sx + 10, sy - 18 + sw))
            surface.blit(tsp, pos)
