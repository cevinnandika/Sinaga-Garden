"""
grid.py
Peta desa Nusantara lengkap (1632x1056) untuk Pygame:
Kebun Rempah 10x8, Hutan Kayu, Peternakan, Kebun Pohon Buah, Sumur Air,
Tungku Masak, Sungai + Jembatan, Y-Sorting 2.5D, partikel & kupu-kupu.
"""

import math
import random
import pygame
from config import (
    BARN_COLLIDER,
    BARN_RECT,
    BIN_COLLIDER,
    BIN_RECT,
    BRIDGE_Y_END,
    BRIDGE_Y_START,
    CAVE_RECT,
    COLORS,
    CropDB,
    GRID_COLS,
    GRID_OFFSET_X,
    GRID_OFFSET_Y,
    GRID_ROWS,
    HOUSE_COLLIDER,
    HOUSE_RECT,
    ItemDB,
    PASTURE_RECT,
    QUEST_BOARD_RECT,
    RIVER_X_END,
    RIVER_X_START,
    SHOP_COLLIDER,
    SHOP_RECT,
    STOVE_COLLIDER,
    STOVE_RECT,
    TILE_SIZE,
    TROUGH_RECT,
    WELL_COLLIDER,
    WELL_RECT,
    WORLD_HEIGHT,
    WORLD_WIDTH,
    load_pixel_sprite,
)
from world_systems import WorldSystems


class Tile:
    def __init__(self):
        self.is_tilled = False
        self.is_watered = False
        self.crop_id = None
        self.growth_stage = 0

    def is_ready_to_harvest(self):
        if self.crop_id is None:
            return False
        return self.growth_stage >= CropDB[self.crop_id]["max_stage"]


class FarmGrid:
    def __init__(self, cols=GRID_COLS, rows=GRID_ROWS):
        self.cols = cols
        self.rows = rows
        self.tiles = [[Tile() for _ in range(self.cols)] for _ in range(self.rows)]
        self.systems = WorldSystems()
        self.sprites = {}
        self.font_plate = pygame.font.SysFont("segoeui", 11, bold=True)
        self.font_sign = pygame.font.SysFont("segoeui", 12, bold=True)
        self.font_popup = pygame.font.SysFont("segoeui", 15, bold=True)
        self.anim_time = 0.0
        self.particles = []
        self.popups = []
        self.butterflies = []
        self.raindrops = [{"x": random.uniform(0, 960), "y": random.uniform(0, 640), "spd": random.uniform(360, 520)} for _ in range(75)]
        self.static_props = []
        self.obstacles = []
        self._load_sprites()
        self._build_world_props()
        self._init_butterflies()

    def _load_sprites(self):
        ts = (TILE_SIZE, TILE_SIZE)
        for name in (
            "grass_0", "grass_1", "grass_2", "tile_grass", "tile_grass_1",
            "soil_dry", "soil_wet", "soil_dry_fill", "soil_wet_fill",
            "water_0", "water_1", "bridge_h",
        ):
            self.sprites[name] = load_pixel_sprite(name, ts)

        self.sprites["path_tile"] = load_pixel_sprite("path_tile", (TILE_SIZE, 46))
        self.sprites["fence_h"] = load_pixel_sprite("fence_h", (TILE_SIZE, 14))
        self.sprites["fence_v"] = load_pixel_sprite("fence_v", (14, TILE_SIZE))
        self.sprites["fence_post"] = load_pixel_sprite("fence_post", (14, 14))

        self.sprites["house_joglo"] = load_pixel_sprite("house_joglo", HOUSE_RECT.size)
        self.sprites["kitchen_stove"] = load_pixel_sprite("kitchen_stove", STOVE_RECT.size)
        self.sprites["village_well"] = load_pixel_sprite("village_well", WELL_RECT.size)
        self.sprites["shipping_bin"] = load_pixel_sprite("shipping_bin", BIN_RECT.size)
        self.sprites["shop_warung"] = load_pixel_sprite("shop_warung", SHOP_RECT.size)
        self.sprites["quest_board"] = load_pixel_sprite("quest_board", QUEST_BOARD_RECT.size)
        self.sprites["animal_barn"] = load_pixel_sprite("animal_barn", BARN_RECT.size)
        self.sprites["cave_arch"] = load_pixel_sprite("cave_arch", CAVE_RECT.size)
        for rk in ("ore_stone", "ore_iron", "ore_gold"):
            self.sprites[rk] = load_pixel_sprite(rk, (44, 40))
        for mk in ("machine_coffee", "machine_jamu", "machine_cheese"):
            self.sprites[mk] = load_pixel_sprite(mk, (44, 52))
        self.sprites["sprinkler"] = load_pixel_sprite("sprinkler", (32, 32))
        self.sprites["pak_lurah"] = load_pixel_sprite("pak_lurah", (38, 56))
        for f in (0, 1):
            ct = load_pixel_sprite(f"cat_{f}", (34, 34))
            self.sprites[f"cat_{f}"] = ct
            self.sprites[f"cat_{f}_flip"] = pygame.transform.flip(ct, True, False)
            mb = load_pixel_sprite(f"mbok_jamu_{f}", (38, 56))
            self.sprites[f"mbok_jamu_{f}"] = mb
            self.sprites[f"mbok_jamu_{f}_flip"] = pygame.transform.flip(mb, True, False)
        for aik in ("icon_kopi_bubuk", "icon_jamu", "icon_keju"):
            self.sprites[aik] = load_pixel_sprite(aik, (20, 20))

        self.sprites["coconut_tree"] = load_pixel_sprite("coconut_tree", (96, 132))
        self.sprites["tropical_bush"] = load_pixel_sprite("tropical_bush", (44, 44))
        self.sprites["rock_moss"] = load_pixel_sprite("rock_moss", (38, 38))

        self.sprites["forest_tree"] = load_pixel_sprite("forest_tree", (90, 124))
        self.sprites["tree_stump"] = load_pixel_sprite("tree_stump", (44, 44))
        self.sprites["orchard_spot"] = load_pixel_sprite("orchard_spot", (52, 34))
        self.sprites["orchard_spot_wet"] = load_pixel_sprite("orchard_spot_wet", (52, 34))
        for nm in ("fruit_stage_0", "fruit_stage_1", "fruit_stage_2", "fruit_tree_sapling", "mango_tree_grown", "mango_tree_ripe", "banana_tree_grown", "banana_tree_ripe"):
            self.sprites[nm] = load_pixel_sprite(nm, (88, 110))
        for rf in (0, 1):
            self.sprites[f"river_fish_{rf}"] = load_pixel_sprite(f"river_fish_{rf}", (32, 24))

        for f in (0, 1):
            c = load_pixel_sprite(f"chicken_{f}", (36, 36))
            self.sprites[f"chicken_{f}"] = c
            self.sprites[f"chicken_{f}_flip"] = pygame.transform.flip(c, True, False)
            w = load_pixel_sprite(f"cow_{f}", (56, 46))
            self.sprites[f"cow_{f}"] = w
            self.sprites[f"cow_{f}_flip"] = pygame.transform.flip(w, True, False)

        self.sprites["icon_egg"] = load_pixel_sprite("icon_egg", (20, 20))
        self.sprites["icon_milk"] = load_pixel_sprite("icon_milk", (20, 20))
        self.sprites["icon_heart"] = load_pixel_sprite("icon_heart", (14, 14))
        self.sprites["ground_egg"] = load_pixel_sprite("ground_egg", (30, 30))
        self.sprites["feed_trough_empty"] = load_pixel_sprite("feed_trough_empty", TROUGH_RECT.size)
        self.sprites["feed_trough_full"] = load_pixel_sprite("feed_trough_full", TROUGH_RECT.size)

        for name in (
            "crop_seed_0", "jahe_1", "jahe_2",
            "kunyit_1", "kunyit_2", "kunyit_3",
            "kopi_1", "kopi_2", "kopi_3", "kopi_4",
        ):
            self.sprites[name] = load_pixel_sprite(name, (48, 60))

    def _build_world_props(self):
        self.static_props = []
        gx, gy = GRID_OFFSET_X, GRID_OFFSET_Y
        gw, gh = self.cols * TILE_SIZE, self.rows * TILE_SIZE
        pr = PASTURE_RECT
        self.obstacles = [
            HOUSE_COLLIDER, STOVE_COLLIDER, WELL_COLLIDER, BIN_COLLIDER, SHOP_COLLIDER, BARN_COLLIDER,
            # Tebing atas Gua Tambang
            pygame.Rect(CAVE_RECT.left + 6, CAVE_RECT.top + 6, CAVE_RECT.width - 12, 54),
            # Pagar Kebun Rempah 10x8 SOLID (gerbang terbuka: Utara c=4..5, Barat r=3..4, Timur r=3..4)
            pygame.Rect(gx - 12, gy - 12, 4 * TILE_SIZE + 12, 14),
            pygame.Rect(gx + 6 * TILE_SIZE, gy - 12, 4 * TILE_SIZE + 12, 14),
            pygame.Rect(gx - 12, gy + gh - 2, gw + 24, 14),
            pygame.Rect(gx - 12, gy - 12, 14, 3 * TILE_SIZE + 12),
            pygame.Rect(gx - 12, gy + 5 * TILE_SIZE, 14, 3 * TILE_SIZE + 12),
            pygame.Rect(gx + gw - 2, gy - 12, 14, 3 * TILE_SIZE + 12),
            pygame.Rect(gx + gw - 2, gy + 5 * TILE_SIZE, 14, 3 * TILE_SIZE + 12),
            # Pagar Kandang Peternakan SOLID (pintu masuk terbuka di sisi kanan atas)
            pygame.Rect(pr.left - 6, pr.top, 12, pr.height),
            pygame.Rect(pr.left - 6, pr.bottom - 6, pr.width + 12, 12),
            pygame.Rect(pr.right - 6, pr.top + 96, 12, pr.height - 96),
            # Sungai (selain Jembatan)
            pygame.Rect(RIVER_X_START + 6, 0, RIVER_X_END - RIVER_X_START - 12, BRIDGE_Y_START),
            pygame.Rect(RIVER_X_START + 6, BRIDGE_Y_END, RIVER_X_END - RIVER_X_START - 12, WORLD_HEIGHT - BRIDGE_Y_END),
        ]

        for key, rect in (
            ("house_joglo", HOUSE_RECT), ("kitchen_stove", STOVE_RECT),
            ("village_well", WELL_RECT), ("shipping_bin", BIN_RECT),
            ("shop_warung", SHOP_RECT), ("quest_board", QUEST_BOARD_RECT), ("animal_barn", BARN_RECT),
            ("cave_arch", CAVE_RECT),
        ):
            self.static_props.append((key, rect.centerx, rect.bottom, False))

        for x, y in ((560, 880), (880, 885), (1015, 290), (1020, 745), (1545, 180), (1560, 860), (1290, 895)):
            self.static_props.append(("coconut_tree", x, y, True))
            self.obstacles.append(pygame.Rect(x - 14, y - 20, 28, 20))

        for x, y in ((445, 830), (720, 855), (1005, 625), (1285, 210), (1545, 560), (1410, 830)):
            self.static_props.append(("tropical_bush", x, y, False))
        for x, y in ((490, 760), (1042, 360), (1042, 690), (1265, 760)):
            self.static_props.append(("rock_moss", x, y, False))

    def _init_butterflies(self):
        cols = [(255, 224, 88), (255, 248, 220), (255, 168, 92)]
        self.butterflies = [
            {"ox": 260 + i * 210, "oy": 260 + (i % 3) * 230, "phase": i * 1.35, "speed": 0.65 + (i % 3) * 0.18, "color": cols[i % len(cols)]}
            for i in range(6)
        ]

    def update(self, dt, is_raining=False, player_pos=None, hr_delta=0.0):
        self.anim_time += dt
        self.systems.update(dt, player_pos, hr_delta)
        if is_raining:
            for rd in self.raindrops:
                rd["y"] += rd["spd"] * dt
                rd["x"] -= 95.0 * dt
                if rd["y"] > 640:
                    rd["y"] = -14
                    rd["x"] = random.uniform(0, 1020)
                if rd["x"] < -20:
                    rd["x"] = 980
        for p in self.particles[:]:
            p["life"] -= dt
            if p["life"] <= 0:
                self.particles.remove(p)
            else:
                p["vy"] += p["g"] * dt
                p["x"] += p["vx"] * dt
                p["y"] += p["vy"] * dt
        for pop in self.popups[:]:
            pop["life"] -= dt
            if pop["life"] <= 0:
                self.popups.remove(pop)
            else:
                pop["y"] -= 32.0 * dt

    def spawn_particles(self, wx, wy, kind, crop_color=None):
        if kind == "soil":
            cols, count, g = [(168, 110, 62), (124, 76, 38), (204, 146, 94)], 10, 320
        elif kind == "seed":
            cols, count, g = [(236, 212, 138), (122, 206, 84), (186, 152, 86)], 8, 260
        elif kind == "water":
            cols, count, g = [(116, 206, 245), (66, 162, 224), (210, 242, 255)], 14, 280
        else:
            cols, count, g = [crop_color or (255, 224, 88), (255, 242, 120), (255, 255, 255)], 14, 220
        for i in range(count):
            self.particles.append({
                "x": wx + random.uniform(-12, 12), "y": wy + random.uniform(-6, 6),
                "vx": random.uniform(-75, 75), "vy": random.uniform(-125, -45),
                "g": g, "life": random.uniform(0.28, 0.52), "size": random.randint(3, 5), "color": cols[i % len(cols)],
            })

    def spawn_floating_text(self, wx, wy, text, color):
        self.popups.append({"x": wx, "y": wy, "text": text, "color": color, "life": 1.05})

    def get_tile_center(self, col, row):
        return (GRID_OFFSET_X + col * TILE_SIZE + TILE_SIZE * 0.5, GRID_OFFSET_Y + row * TILE_SIZE + TILE_SIZE * 0.5)

    def is_valid_pos(self, col, row):
        return 0 <= col < self.cols and 0 <= row < self.rows

    def get_tile(self, col, row):
        return self.tiles[row][col] if self.is_valid_pos(col, row) else None

    def till(self, col, row):
        tile = self.get_tile(col, row)
        if tile is None:
            return False, "Target di luar area kebun."
        if tile.crop_id is not None:
            return False, "Ada tanaman di petak ini!"
        if tile.is_tilled:
            return False, "Tanah sudah dicangkul."
        tile.is_tilled = True
        return True, "Tanah berhasil dicangkul."

    def plant(self, col, row, crop_id):
        tile = self.get_tile(col, row)
        if tile is None:
            return False, "Target di luar area kebun."
        if crop_id not in CropDB:
            return False, "Bibit pohon buah ditanam di Kebun Buah (timur jembatan)!"
        if not tile.is_tilled:
            return False, "Cangkul tanah dulu [1] sebelum menanam!"
        if tile.crop_id is not None:
            return False, "Petak ini sudah ada tanamannya."
        tile.crop_id = crop_id
        tile.growth_stage = 0
        return True, f"Menanam bibit {CropDB[crop_id]['name']}."

    def water(self, col, row):
        tile = self.get_tile(col, row)
        if tile is None:
            return False, "Target di luar area kebun."
        if not tile.is_tilled:
            return False, "Cangkul tanah dulu sebelum menyiram."
        if tile.is_watered:
            return False, "Petak ini sudah disiram hari ini."
        tile.is_watered = True
        return True, "Petak berhasil disiram."

    def harvest(self, col, row):
        tile = self.get_tile(col, row)
        if tile is None:
            return None, "Target di luar area kebun."
        if tile.crop_id is None:
            return None, "Tidak ada tanaman untuk dipanen."
        if not tile.is_ready_to_harvest():
            crop = CropDB[tile.crop_id]
            return None, f"{crop['name']} belum matang ({tile.growth_stage}/{crop['max_stage']})."
        hid = tile.crop_id
        tile.is_tilled = True
        tile.crop_id = None
        tile.growth_stage = 0
        return hid, f"Panen {CropDB[hid]['name']} berhasil! Masuk inventory."

    def apply_sprinklers(self):
        if not self.systems.sprinklers_unlocked:
            return
        for sc, sr in ((2, 2), (7, 5)):
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    tc, tr = sc + dc, sr + dr
                    if self.is_valid_pos(tc, tr) and self.tiles[tr][tc].is_tilled:
                        self.tiles[tr][tc].is_watered = True

    def next_day(self, next_day_num=2, is_raining_today=False):
        grown = 0
        for r in range(self.rows):
            for c in range(self.cols):
                t = self.tiles[r][c]
                if t.crop_id is not None and t.is_watered:
                    if t.growth_stage < CropDB[t.crop_id]["max_stage"]:
                        t.growth_stage += 1
                        grown += 1
                t.is_watered = is_raining_today and t.is_tilled
        self.apply_sprinklers()
        self.systems.next_day(next_day_num)
        return grown

    def draw_ground(self, surface, cam_x, cam_y, target_tile=None, current_day=1):
        sw, sh = surface.get_size()
        start_x = max(0, (int(cam_x) // TILE_SIZE) * TILE_SIZE)
        start_y = max(0, (int(cam_y) // TILE_SIZE) * TILE_SIZE)
        end_x = min(WORLD_WIDTH, int(cam_x + sw) + TILE_SIZE)
        end_y = min(WORLD_HEIGHT, int(cam_y + sh) + TILE_SIZE)

        for y in range(start_y, end_y, TILE_SIZE):
            for x in range(start_x, end_x, TILE_SIZE):
                gx_i, gy_i = x // TILE_SIZE, y // TILE_SIZE
                h_val = (gx_i * 7 + gy_i * 17 + (gx_i ^ gy_i) * 3) % 11
                g_key = "grass_2" if h_val == 0 else ("grass_1" if h_val % 2 == 0 else "grass_0")
                surface.blit(self.sprites[g_key], (x - cam_x, y - cam_y))

        # Sungai & Jembatan
        w_key = "water_0" if int(self.anim_time * 2.0) % 2 == 0 else "water_1"
        pygame.draw.rect(surface, (136, 102, 62), (RIVER_X_START - 6 - cam_x, -cam_y, RIVER_X_END - RIVER_X_START + 12, WORLD_HEIGHT))
        for y in range(start_y, end_y, TILE_SIZE):
            for x in range(RIVER_X_START, RIVER_X_END, TILE_SIZE):
                surface.blit(self.sprites[w_key], (x - cam_x, y - cam_y))
        for bx in range(RIVER_X_START - 12, RIVER_X_END + 12, TILE_SIZE):
            for by in range(BRIDGE_Y_START, BRIDGE_Y_END, TILE_SIZE):
                surface.blit(self.sprites["bridge_h"], (bx - cam_x, by - cam_y))

        # Ikan-ikan berenang di Sungai Nusantara!
        rfk = f"river_fish_{int(self.anim_time * 3.0) % 2}"
        for fi, base_y in enumerate((220.0, 355.0, 610.0, 775.0)):
            fx = (RIVER_X_START + 42) + math.sin(self.anim_time * 1.1 + fi * 1.9) * 32.0
            fy = base_y + math.cos(self.anim_time * 0.9 + fi * 1.3) * 18.0
            surface.blit(self.sprites[rfk], (int(fx - 16 - cam_x), int(fy - 12 - cam_y)))

        # Area Peternakan & Lubang Kebun Buah
        pr = PASTURE_RECT
        past = pygame.Surface(pr.size, pygame.SRCALPHA)
        past.fill((122, 166, 78, 120))
        surface.blit(past, (pr.left - cam_x, pr.top - cam_y))
        for px in range(pr.left, pr.right, 48):
            surface.blit(self.sprites["fence_h"], (px - cam_x, pr.bottom - 6 - cam_y))
        for py in range(pr.top, pr.bottom, 48):
            surface.blit(self.sprites["fence_v"], (pr.left - 6 - cam_x, py - cam_y))
            if py > pr.top + 80:
                surface.blit(self.sprites["fence_v"], (pr.right - 6 - cam_x, py - cam_y))
        # Palung Pakan Jerami Harvest Moon
        t_key = "feed_trough_full" if self.systems.feed_trough_filled else "feed_trough_empty"
        surface.blit(self.sprites[t_key], (TROUGH_RECT.left - cam_x, TROUGH_RECT.top - cam_y))
        self._draw_nameplate(surface, TROUGH_RECT, "Palung Pakan", cam_x, cam_y)

        for o in self.systems.orchard_spots:
            skey = "orchard_spot_wet" if o.get("watered") else "orchard_spot"
            surface.blit(self.sprites[skey], (o["x"] - 26 - cam_x, o["y"] - 18 - cam_y))
            lbl = "Kosong [T/Y]"
            if o["type"]:
                gd = o["grow_days"]
                if o["has_fruit"]:
                    lbl = "PANEN! [4]"
                elif o["age"] < gd:
                    lbl = f"{self.systems.get_orchard_stage_name(o)} ({gd - o['age']} hr)"
                else:
                    lbl = f"Buah: {max(1, o['regrow'])} hr"
            self._draw_nameplate(surface, pygame.Rect(o["x"] - 42, o["y"] - 6, 84, 16), lbl, cam_x, cam_y)

        # Jalan setapak
        for px in range(400, 1060, TILE_SIZE):
            surface.blit(self.sprites["path_tile"], (px - cam_x, 226 - cam_y))
        for px in range(948, RIVER_X_START, TILE_SIZE):
            surface.blit(self.sprites["path_tile"], (px - cam_x, 460 - cam_y))
        for px in range(360, 444, TILE_SIZE):
            surface.blit(self.sprites["path_tile"], (px - cam_x, 460 - cam_y))

        # Pagar bambu kebun
        gx, gy = GRID_OFFSET_X, GRID_OFFSET_Y
        gw, gh = self.cols * TILE_SIZE, self.rows * TILE_SIZE
        for c in range(self.cols):
            fx = gx + c * TILE_SIZE - cam_x
            if c not in (4, 5):
                surface.blit(self.sprites["fence_h"], (fx, gy - 12 - cam_y))
            surface.blit(self.sprites["fence_h"], (fx, gy + gh - 2 - cam_y))
        for r in range(self.rows):
            fy = gy + r * TILE_SIZE - cam_y
            if r not in (3, 4):
                surface.blit(self.sprites["fence_v"], (gx - 12 - cam_x, fy))
                surface.blit(self.sprites["fence_v"], (gx + gw - 2 - cam_x, fy))

        # Auto-tiled petak kebun 10x8
        for r in range(self.rows):
            for c in range(self.cols):
                tile = self.tiles[r][c]
                sx, sy = gx + c * TILE_SIZE - cam_x, gy + r * TILE_SIZE - cam_y
                if not tile.is_tilled:
                    surface.blit(self.sprites["tile_grass_1" if ((c * 7 + r * 11) % 3 == 0) else "tile_grass"], (sx, sy))
                    continue
                surface.blit(self.sprites["soil_wet_fill" if tile.is_watered else "soil_dry_fill"], (sx, sy))
                bd = (58, 34, 16) if tile.is_watered else (116, 70, 36)
                bh = (118, 76, 44) if tile.is_watered else (204, 144, 92)
                if not (self.is_valid_pos(c, r - 1) and self.tiles[r - 1][c].is_tilled):
                    pygame.draw.rect(surface, bd, (sx, sy, TILE_SIZE, 3))
                    pygame.draw.rect(surface, bh, (sx + 2, sy + 3, TILE_SIZE - 4, 2))
                if not (self.is_valid_pos(c, r + 1) and self.tiles[r + 1][c].is_tilled):
                    pygame.draw.rect(surface, bd, (sx, sy + TILE_SIZE - 3, TILE_SIZE, 3))
                if not (self.is_valid_pos(c - 1, r) and self.tiles[r][c - 1].is_tilled):
                    pygame.draw.rect(surface, bd, (sx, sy, 3, TILE_SIZE))
                if not (self.is_valid_pos(c + 1, r) and self.tiles[r][c + 1].is_tilled):
                    pygame.draw.rect(surface, bd, (sx + TILE_SIZE - 3, sy, 3, TILE_SIZE))

        # Label bangunan & zona
        for rect, lbl in (
            (HOUSE_RECT, "[N] Rumah"), (STOVE_RECT, "[C] Masak"), (WELL_RECT, "Sumur Air"),
            (BIN_RECT, "[J] Jual"), (SHOP_RECT, "[B] Warung"), (QUEST_BOARD_RECT, "Misi [P]"), (BARN_RECT, "Peternakan [4]"),
        ):
            self._draw_nameplate(surface, rect, lbl, cam_x, cam_y)
        self._draw_zone_sign(surface, (202, 18), "TAMBANG [7] Beliung", cam_x, cam_y)
        self._draw_zone_sign(surface, (215, 204), "HUTAN [5] Kapak", cam_x, cam_y)
        self._draw_zone_sign(surface, (382, 266), "ARTISAN", cam_x, cam_y)
        self._draw_zone_sign(surface, (1152, 412), "SUNGAI [6] Pancing", cam_x, cam_y)
        self._draw_zone_sign(surface, (1405, 224), "KEBUN BUAH [T/Y] Tanam", cam_x, cam_y)

        # Lampion & Umbul-umbul Festival Panen Raya (Hari ke-5 & kelipatan 5)!
        if self.systems.is_festival_day(current_day):
            pygame.draw.line(surface, (230, 190, 90), (390 - cam_x, 266 - cam_y), (1070 - cam_x, 266 - cam_y), 2)
            for lx in range(420, 1060, 64):
                lcol = (232, 54, 48) if ((lx // 64) % 2 == 0) else (255, 214, 64)
                pygame.draw.rect(surface, lcol, (lx - 6 - cam_x, 268 - cam_y, 12, 14))
                pygame.draw.rect(surface, (64, 24, 16), (lx - 6 - cam_x, 268 - cam_y, 12, 14), 1)
            self._draw_nameplate(surface, pygame.Rect(int(self.systems.lurah_x) - 45, int(self.systems.lurah_y) - 12, 90, 16), "Pak Lurah", cam_x, cam_y)

        # Sprinkler Bambu aktif di petak (2,2) & (7,5)
        if self.systems.sprinklers_unlocked:
            ang = self.anim_time * 5.0
            for sc, sr in ((2, 2), (7, 5)):
                cpx, cpy = self.get_tile_center(sc, sr)
                surface.blit(self.sprites["sprinkler"], (int(cpx) - 16 - cam_x, int(cpy) - 18 - cam_y))
                pygame.draw.circle(surface, COLORS["water_blue"], (int(cpx + math.cos(ang) * 14 - cam_x), int(cpy + math.sin(ang) * 14 - cam_y)), 3)
                pygame.draw.circle(surface, COLORS["water_blue"], (int(cpx - math.cos(ang) * 14 - cam_x), int(cpy - math.sin(ang) * 14 - cam_y)), 3)

        # Highlight target tile
        if target_tile is not None and self.is_valid_pos(*target_tile):
            tc, tr = target_tile
            rx, ry = gx + tc * TILE_SIZE - cam_x, gy + tr * TILE_SIZE - cam_y
            c_len, col_h, shd = 12, COLORS["highlight"], COLORS["highlight_shadow"]
            for (px, py), (vx, vy), (wx, wy) in (
                ((rx, ry), (c_len, 0), (0, c_len)), ((rx + TILE_SIZE, ry), (-c_len, 0), (0, c_len)),
                ((rx, ry + TILE_SIZE), (c_len, 0), (0, -c_len)), ((rx + TILE_SIZE, ry + TILE_SIZE), (-c_len, 0), (0, -c_len)),
            ):
                pygame.draw.line(surface, shd, (px, py + 1), (px + vx, py + vy + 1), 3)
                pygame.draw.line(surface, shd, (px + 1, py), (px + wx + 1, py + wy), 3)
                pygame.draw.line(surface, col_h, (px, py), (px + vx, py + vy), 3)
                pygame.draw.line(surface, col_h, (px, py), (px + wx, py + wy), 3)

    def _draw_nameplate(self, surface, rect, label, cam_x, cam_y):
        tw = self.font_plate.size(label)[0]
        pw = max(rect.width - 12, tw + 14)
        plate = pygame.Rect(rect.centerx - pw // 2 - cam_x, rect.bottom + 2 - cam_y, pw, 17)
        bg = pygame.Surface(plate.size, pygame.SRCALPHA)
        bg.fill(COLORS["nameplate_bg"])
        surface.blit(bg, plate.topleft)
        pygame.draw.rect(surface, COLORS["hud_border"], plate, 1)
        txt = self.font_plate.render(label, True, COLORS["text_light"])
        surface.blit(txt, (plate.centerx - txt.get_width() // 2, plate.centery - txt.get_height() // 2))

    def _draw_zone_sign(self, surface, center, label, cam_x, cam_y):
        tw = self.font_sign.size(label)[0]
        plate = pygame.Rect(center[0] - tw // 2 - 10 - cam_x, center[1] - 10 - cam_y, tw + 20, 20)
        bg = pygame.Surface(plate.size, pygame.SRCALPHA)
        bg.fill(COLORS["hud_bg"])
        surface.blit(bg, plate.topleft)
        pygame.draw.rect(surface, COLORS["gold"], plate, 1)
        txt = self.font_sign.render(label, True, COLORS["gold"])
        surface.blit(txt, (plate.left + 10, plate.centery - txt.get_height() // 2))

    def draw_ysorted_world(self, surface, player, cam_x, cam_y, current_day=1):
        drawables = []
        pulse = 1 if int(self.anim_time * 3.0) % 2 == 0 else 0

        for key, fx, fy, sway in self.static_props:
            sp = self.sprites[key]
            dx = int(math.sin(self.anim_time * 1.7 + fx * 0.02) * 2.0) if sway else 0
            drawables.append((fy, "img", sp, fx - sp.get_width() // 2 + dx, fy - sp.get_height(), None))

        # Batu & Bijih Tambang
        for r in self.systems.mine_rocks:
            if not r["broken"]:
                sp = self.sprites[f"ore_{r['kind']}"]
                shk = int(math.sin(self.anim_time * 60.0) * 3.5 * r["shake"]) if r["shake"] > 0 else 0
                drawables.append((r["y"], "img", sp, int(r["x"]) - sp.get_width() // 2 + shk, int(r["y"]) - sp.get_height(), None))

        # Mesin Pengolah Artisan (Gilingan Kopi, Tong Jamu, Alat Keju)
        for m in self.systems.artisan_machines:
            sp = self.sprites[m["tex"]]
            shk = int(math.sin(self.anim_time * 24.0) * 1.5) if m["working"] else 0
            badge = None
            if m["ready"]:
                badge = ("icon", ItemDB[m["output"]]["icon"], m["x"] - 10, m["y"] - 72 - pulse)
            elif m["working"]:
                prog = max(0.0, min(1.0, 1.0 - m["hours_left"] / 1.5))
                badge = ("bar", m["x"], m["y"] - 60, prog)
            drawables.append((m["y"], "img", sp, int(m["x"]) - sp.get_width() // 2 + shk, int(m["y"]) - sp.get_height(), badge))

        # Pohon Hutan
        for t in self.systems.forest_trees:
            sp = self.sprites["tree_stump" if t["is_cut"] else "forest_tree"]
            shk = int(math.sin(self.anim_time * 55.0) * 4.0 * t["shake"]) if t["shake"] > 0 else 0
            sw = int(math.sin(self.anim_time * 1.6 + t["x"] * 0.02) * 2.0) if not t["is_cut"] else 0
            drawables.append((t["y"], "img", sp, t["x"] - sp.get_width() // 2 + shk + sw, t["y"] - sp.get_height(), None))

        # Pohon Buah (Orchard)
        # Palung Pakan Jerami Harvest Moon
        t_key = "feed_trough_full" if self.systems.feed_trough_filled else "feed_trough_empty"
        surface.blit(self.sprites[t_key], (TROUGH_RECT.left - cam_x, TROUGH_RECT.top - cam_y))
        self._draw_nameplate(surface, TROUGH_RECT, "Palung Pakan", cam_x, cam_y)

        for o in self.systems.orchard_spots:
            if o["type"]:
                gd = max(1, o["grow_days"])
                age = o["age"]
                if age >= gd:
                    if o["type"] == "mangga_tree":
                        key = "mango_tree_ripe" if o["has_fruit"] else "mango_tree_grown"
                    else:
                        key = "banana_tree_ripe" if o["has_fruit"] else "banana_tree_grown"
                elif age == 0:
                    key = "fruit_stage_0"
                elif (age / gd) < 0.5:
                    key = "fruit_stage_1"
                else:
                    key = "fruit_stage_2"
                sp = self.sprites[key]
                sw = int(math.sin(self.anim_time * 1.8 + o["x"] * 0.02) * 1.8)
                drawables.append((o["y"], "img", sp, o["x"] - sp.get_width() // 2 + sw, o["y"] - sp.get_height(), ("star", o["x"] + 22, o["y"] - 88 - pulse) if o["has_fruit"] else None))

        # Telur Ayam fisik di sarang tanah (Harvest Moon)
        for e in self.systems.ground_eggs:
            sp = self.sprites["ground_egg"]
            drawables.append((e["y"], "img", sp, int(e["x"]) - sp.get_width() // 2, int(e["y"]) - sp.get_height(), ("star", e["x"] + 8, e["y"] - 26 - pulse)))

        # Hewan Ternak (Botol Susu di atas Sapi siap perah, Hati di atas hewan kenyang)
        for a in self.systems.animals:
            moving = abs(a["vx"]) + abs(a["vy"]) > 1.0
            fi = int(self.anim_time * 5.0 + a["phase"]) % 2 if moving else 0
            key = f"{a['kind']}_{fi}" + ("_flip" if a["flip"] else "")
            sp = self.sprites[key]
            badge = None
            if a["kind"] == "cow" and a["can_milk"]:
                badge = ("icon", "icon_milk", a["x"] - 10, a["y"] - 62 - pulse)
            elif a["fed"]:
                badge = ("icon", "icon_heart", a["x"] - 7, a["y"] - 54 - pulse)
            drawables.append((a["y"], "img", sp, int(a["x"]) - sp.get_width() // 2, int(a["y"]) - sp.get_height(), badge))

        # Tanaman Rempah Kebun 10x8
        for r in range(self.rows):
            for c in range(self.cols):
                tile = self.tiles[r][c]
                if tile.crop_id is not None:
                    tex_key = "crop_seed_0" if tile.growth_stage == 0 else f"{tile.crop_id}_{min(tile.growth_stage, CropDB[tile.crop_id]['max_stage'])}"
                    sp = self.sprites[tex_key]
                    wx = GRID_OFFSET_X + c * TILE_SIZE
                    wy_foot = GRID_OFFSET_Y + r * TILE_SIZE + TILE_SIZE - 4
                    sw = int(math.sin(self.anim_time * 2.2 + c * 0.7 + r * 0.4) * 1.5) if tile.growth_stage > 0 else 0
                    badge = ("star", wx + TILE_SIZE - 9, GRID_OFFSET_Y + r * TILE_SIZE + 8 - pulse) if tile.is_ready_to_harvest() else None
                    drawables.append((wy_foot, "img", sp, wx + sw, wy_foot - sp.get_height() + 4, badge))

        # NPC Mbok Jamu (dengan tanda seru misi kuning!)
        mfi = int(self.anim_time * 4.0) % 2
        mkey = f"mbok_jamu_{mfi}" + ("_flip" if self.systems.npc_dir < 0 else "")
        msp = self.sprites[mkey]
        mbadge = ("quest_mark", self.systems.npc_x, self.systems.npc_y - 68 - pulse) if not self.systems.quest_completed else None
        drawables.append((self.systems.npc_y, "img", msp, int(self.systems.npc_x) - msp.get_width() // 2, int(self.systems.npc_y) - msp.get_height(), mbadge))

        # Pak Lurah (muncul pada Hari Festival Panen Raya!)
        if self.systems.is_festival_day(current_day):
            lsp = self.sprites["pak_lurah"]
            lbadge = ("star", self.systems.lurah_x, self.systems.lurah_y - 64 - pulse) if not self.systems.festival_claimed else None
            drawables.append((self.systems.lurah_y, "img", lsp, int(self.systems.lurah_x) - lsp.get_width() // 2, int(self.systems.lurah_y) - lsp.get_height(), lbadge))

        # Kucing Oren Peliharaan Setia
        cfi = int(self.anim_time * 7.0) % 2 if self.systems.cat_moving else 0
        ckey = f"cat_{cfi}" + ("_flip" if self.systems.cat_flip else "")
        csp = self.sprites[ckey]
        drawables.append((self.systems.cat_y, "img", csp, int(self.systems.cat_x) - csp.get_width() // 2, int(self.systems.cat_y) - csp.get_height(), None))

        # Player
        drawables.append((player.y, "player", player, 0, 0, None))
        drawables.sort(key=lambda item: item[0])

        for _, kind, obj, x, y, badge in drawables:
            if kind == "player":
                obj.draw(surface, cam_x, cam_y)
            else:
                surface.blit(obj, (x - cam_x, y - cam_y))
                if badge is not None:
                    if badge[0] == "star":
                        sx, sy = badge[1] - cam_x, badge[2] - cam_y
                        pygame.draw.rect(surface, COLORS["ready_star"], (sx - 4, sy - 1, 9, 3))
                        pygame.draw.rect(surface, COLORS["ready_star"], (sx - 1, sy - 4, 3, 9))
                        pygame.draw.rect(surface, (255, 255, 255), (sx - 1, sy - 1, 3, 3))
                    elif badge[0] == "icon":
                        surface.blit(self.sprites[badge[1]], (badge[2] - cam_x, badge[3] - cam_y))
                    elif badge[0] == "bar":
                        bx, by, prog = int(badge[1] - cam_x), int(badge[2] - cam_y), badge[3]
                        pygame.draw.rect(surface, (38, 22, 12), (bx - 16, by, 32, 5))
                        pygame.draw.rect(surface, COLORS["gold"], (bx - 15, by + 1, int(30 * prog), 3))
                    elif badge[0] == "quest_mark":
                        qx, qy = int(badge[1] - cam_x), int(badge[2] - cam_y)
                        pygame.draw.rect(surface, COLORS["gold"], (qx - 3, qy, 6, 10))
                        pygame.draw.rect(surface, COLORS["gold"], (qx - 3, qy + 12, 6, 4))

    def draw_effects(self, surface, cam_x, cam_y, is_raining=False, is_night=False):
        # Lentera malam menyala di Rumah Joglo, Tungku Dapur, & Warung!
        if is_night:
            glow_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            pg = 1.0 + math.sin(self.anim_time * 4.5) * 0.08
            for lx, ly in (
                (HOUSE_RECT.left + 86, HOUSE_RECT.top + 60),
                (STOVE_RECT.centerx, STOVE_RECT.centery),
                (SHOP_RECT.centerx, SHOP_RECT.centery + 10),
            ):
                sx, sy = int(lx - cam_x), int(ly - cam_y)
                pygame.draw.circle(glow_surf, (255, 200, 82, 42), (sx, sy), int(72 * pg))
                pygame.draw.circle(glow_surf, (255, 222, 118, 65), (sx, sy), int(42 * pg))
                pygame.draw.circle(glow_surf, (255, 245, 180, 92), (sx, sy), int(16 * pg))
            surface.blit(glow_surf, (0, 0))

        # Siang: Kupu-kupu | Malam: Kunang-kunang bercahaya!
        if not is_raining:
            for b in self.butterflies:
                t = self.anim_time * b["speed"] + b["phase"]
                bx = b["ox"] + math.sin(t) * 62 - cam_x
                by = b["oy"] + math.cos(t * 1.4) * 38 - cam_y
                if is_night:
                    gl = 0.55 + 0.45 * math.sin(self.anim_time * 5.0 + b["phase"] * 3.0)
                    gs = pygame.Surface((24, 24), pygame.SRCALPHA)
                    pygame.draw.circle(gs, (218, 255, 92, int(72 * gl)), (12, 12), 10)
                    pygame.draw.rect(gs, (245, 255, 145, int(255 * gl)), (10, 10, 4, 4))
                    surface.blit(gs, (int(bx) - 12, int(by) - 12))
                else:
                    wing = int(self.anim_time * 10 + b["phase"] * 4) % 2 == 0
                    c = b["color"]
                    if wing:
                        pygame.draw.rect(surface, c, (bx - 4, by - 2, 3, 4))
                        pygame.draw.rect(surface, c, (bx + 2, by - 2, 3, 4))
                    else:
                        pygame.draw.rect(surface, c, (bx - 2, by - 3, 2, 4))
                        pygame.draw.rect(surface, c, (bx + 1, by - 3, 2, 4))
                    pygame.draw.rect(surface, (45, 28, 16), (bx, by - 1, 2, 3))

        # Hujan Tropis
        if is_raining:
            rs = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            for rd in self.raindrops:
                rx, ry = int(rd["x"]), int(rd["y"])
                pygame.draw.line(rs, (184, 224, 255, 150), (rx, ry), (rx - 4, ry + 14), 2)
            surface.blit(rs, (0, 0))

        for p in self.particles:
            pygame.draw.rect(surface, p["color"], (int(p["x"] - cam_x), int(p["y"] - cam_y), p["size"], p["size"]))

        for pop in self.popups:
            shd = self.font_popup.render(pop["text"], True, (24, 14, 8))
            surf = self.font_popup.render(pop["text"], True, pop["color"])
            px, py = int(pop["x"] - cam_x - surf.get_width() // 2), int(pop["y"] - cam_y)
            surface.blit(shd, (px + 1, py + 1))
            surface.blit(surf, (px, py))
