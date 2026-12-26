"""
world_systems.py
Sistem lingkungan Harvest Moon & Stardew Valley untuk Pygame (sinkron dengan Godot 4):
- Hutan Kayu (tebang pohon pakai Kapak [5])
- Peternakan Harvest Moon: Ayam bertelur fisik di sarang tanah (pungut Telur!),
  Sapi diperah Susunya, Palung Pakan Jerami, sistem Hati (1-3 ♥), & Beli Ternak baru!
- Kebun Pohon Buah (tanam & panen Mangga/Pisang berulang)
- Mini-Game Memancing di Sungai / Jembatan ([6] Pancing)
"""

import math
import random
from config import (
    AnimalShopDB,
    BRIDGE_Y_END,
    BRIDGE_Y_START,
    DAILY_QUESTS,
    ItemDB,
    PASTURE_RECT,
    QUEST_BOARD_RECT,
    RIVER_X_END,
    RIVER_X_START,
    TROUGH_RECT,
    TreeSeedDB,
)


class WorldSystems:
    def __init__(self):
        self.forest_trees = []
        self.animals = []
        self.ground_eggs = []
        self.orchard_spots = []
        self.mine_rocks = []
        self.artisan_machines = []
        self.feed_trough_filled = False
        self.barn_upgraded = False
        self.sprinklers_unlocked = False
        self.cat_x = 615.0
        self.cat_y = 340.0
        self.cat_flip = False
        self.cat_moving = False
        self.cat_gift_today = False
        self.npc_x = 860.0
        self.npc_y = 252.0
        self.npc_dir = -1.0
        self.lurah_x = 655.0
        self.lurah_y = 252.0
        self.festival_claimed = False
        self.active_quest = {}
        self.quest_completed = False
        self.fishing_active = False
        self.fish_pos = (0.0, 0.0)
        self.fish_cursor = 0.0
        self.fish_dir = 1.0
        self.fish_zone_start = 0.36
        self.fish_zone_end = 0.64
        self.reset()

    def reset(self):
        self.fishing_active = False
        self.feed_trough_filled = False
        self.barn_upgraded = False
        self.sprinklers_unlocked = False
        self.festival_claimed = False
        self.cat_x = 615.0
        self.cat_y = 340.0
        self.cat_flip = False
        self.cat_moving = False
        self.cat_gift_today = False
        self.npc_x = 860.0
        self.npc_y = 252.0
        self.npc_dir = -1.0
        self.pick_daily_quest(1)

        # Area Tambang Batu & Bijih (Utara Hutan)
        self.mine_rocks = [
            {"x": x, "y": y, "kind": k, "hp": 2, "broken": False, "shake": 0.0}
            for x, y, k in (
                (88, 128, "stone"), (150, 140, "iron"), (215, 134, "gold"),
                (280, 128, "iron"), (342, 140, "stone"),
                (120, 168, "iron"), (260, 168, "gold"),
            )
        ]

        # Mesin Pengolah Artisan (Teras Barat Kebun)
        self.artisan_machines = [
            {"id": "coffee", "name": "Gilingan Kopi", "tex": "machine_coffee", "x": 404.0, "y": 326.0, "input": "kopi", "output": "kopi_bubuk", "working": False, "ready": False, "hours_left": 0.0},
            {"id": "jamu", "name": "Tong Jamu", "tex": "machine_jamu", "x": 404.0, "y": 388.0, "input": "jahe", "output": "jamu_botol", "working": False, "ready": False, "hours_left": 0.0},
            {"id": "cheese", "name": "Alat Keju", "tex": "machine_cheese", "x": 404.0, "y": 450.0, "input": "susu", "output": "keju", "working": False, "ready": False, "hours_left": 0.0},
        ]

        self.forest_trees = [
            {"x": x, "y": y, "hp": 3, "max_hp": 3, "is_cut": False, "regrow": 0, "shake": 0.0}
            for x, y in (
                (108, 240), (218, 232), (325, 252),
                (105, 345), (215, 355), (315, 380),
                (125, 462), (255, 478),
            )
        ]

        self.animals = []
        self._add_animal("chicken", 160.0, 760.0, False, 1)
        self._add_animal("chicken", 285.0, 790.0, False, 1)
        self._add_animal("cow", 185.0, 865.0, True, 1)
        self._add_animal("cow", 315.0, 875.0, True, 1)

        # 2 Telur fisik siap dipungut dari sarang di Hari ke-1!
        self.ground_eggs = []
        self._spawn_ground_egg(215.0, 745.0, 1)
        self._spawn_ground_egg(318.0, 748.0, 1)

        self.orchard_spots = [
            {"x": 1335, "y": 320, "type": "mangga_tree", "age": 4, "grow_days": 4, "regrow_days": 3, "watered": False, "has_fruit": True, "regrow": 0},
            {"x": 1475, "y": 320, "type": "pisang_tree", "age": 2, "grow_days": 3, "regrow_days": 2, "watered": False, "has_fruit": False, "regrow": 0},
            {"x": 1335, "y": 480, "type": "mangga_tree", "age": 1, "grow_days": 4, "regrow_days": 3, "watered": False, "has_fruit": False, "regrow": 0},
            {"x": 1475, "y": 480, "type": "pisang_tree", "age": 0, "grow_days": 3, "regrow_days": 2, "watered": False, "has_fruit": False, "regrow": 0},
            {"x": 1335, "y": 640, "type": "", "age": 0, "grow_days": 4, "regrow_days": 3, "watered": False, "has_fruit": False, "regrow": 0},
            {"x": 1475, "y": 640, "type": "", "age": 0, "grow_days": 4, "regrow_days": 3, "watered": False, "has_fruit": False, "regrow": 0},
        ]

    def _add_animal(self, kind, x, y, can_milk=False, hearts=1):
        self.animals.append({
            "kind": kind,
            "name": "Ayam Kampung" if kind == "chicken" else "Sapi Desa",
            "x": float(x), "y": float(y), "vx": 0.0, "vy": 0.0,
            "timer": random.uniform(0.8, 2.0),
            "fed": False, "can_milk": can_milk if kind == "cow" else False,
            "hearts": hearts, "flip": False, "phase": len(self.animals) * 1.4,
        })

    def _spawn_ground_egg(self, x, y, qty=1):
        b = PASTURE_RECT.inflate(-60, -60)
        ex = max(b.left, min(b.right, x))
        ey = max(b.top, min(b.bottom, y))
        if TROUGH_RECT.inflate(32, 32).collidepoint(ex, ey):
            ey = TROUGH_RECT.bottom + 28
        self.ground_eggs.append({"x": ex, "y": ey, "qty": qty})

    def count_animals(self, kind):
        return sum(1 for a in self.animals if a["kind"] == kind)

    def get_animal_cap(self, kind):
        return AnimalShopDB[kind]["max_count"] + (2 if self.barn_upgraded else 0)

    def buy_animal(self, kind):
        if kind not in AnimalShopDB:
            return {"ok": False, "msg": "Hewan tidak ditemukan."}
        info = AnimalShopDB[kind]
        cap = self.get_animal_cap(kind)
        if self.count_animals(kind) >= cap:
            return {"ok": False, "msg": f"Kandang {info['name']} sudah penuh (maks {cap})! Upgrade di [U]."}
        b = PASTURE_RECT.inflate(-72, -72)
        px = random.uniform(b.left + 60, b.right)
        py = random.uniform(b.top + 40, b.bottom)
        self._add_animal(kind, px, py, kind == "cow", 1)
        return {"ok": True, "pos": (px, py), "msg": f"{info['name']} baru masuk ke Kandang Peternakan!"}

    def fill_feed_trough(self):
        if self.feed_trough_filled:
            return {"ok": False, "msg": "Palung pakan sudah terisi penuh hari ini!"}
        self.feed_trough_filled = True
        for a in self.animals:
            if not a["fed"]:
                a["fed"] = True
                a["hearts"] = min(3, a["hearts"] + 1)
        return {"ok": True, "msg": f"Palung diisi jerami! Semua {len(self.animals)} ternak kenyang & senang ♥"}

    def try_pickup_egg(self, px, py, ix, iy):
        """Memungut telur terdekat dari posisi player maupun titik depan/klik."""
        best_idx = -1
        best_d = 72.0
        for i, e in enumerate(self.ground_eggs):
            ec_y = e["y"] - 12.0
            d = min(math.hypot(px - e["x"], py - e["y"]), math.hypot(ix - e["x"], iy - ec_y))
            if d < best_d:
                best_d = d
                best_idx = i
        if best_idx >= 0:
            e = self.ground_eggs.pop(best_idx)
            return {"ok": True, "qty": e["qty"], "pos": (e["x"], e["y"]), "msg": f"Memungut +{e['qty']} Telur Ayam Kampung dari sarang!"}
        return {"ok": False}

    def try_interact_animal(self, px, py, ix, iy):
        """Prioritaskan Sapi yang siap diperah, lalu hewan terdekat dari player/klik."""
        best_a = None
        best_score = 9999.0
        for a in self.animals:
            ac_y = a["y"] - 18.0
            d = min(math.hypot(px - a["x"], py - a["y"]), math.hypot(ix - a["x"], iy - ac_y))
            if d <= 72.0:
                # Prioritaskan sapi siap perah agar tidak kalah dengan ayam di dekatnya
                score = d - (40.0 if (a["kind"] == "cow" and a["can_milk"]) else 0.0)
                if score < best_score:
                    best_score = score
                    best_a = a
        if best_a is None:
            return {"ok": False}

        a = best_a
        first_care = not a["fed"]
        a["fed"] = True
        if first_care:
            a["hearts"] = min(3, a["hearts"] + 1)
        if a["kind"] == "cow":
            if a["can_milk"]:
                a["can_milk"] = False
                qty = 2 if a["hearts"] >= 3 else 1
                return {"ok": True, "action": "milk", "qty": qty, "pos": (a["x"], a["y"]), "msg": f"Memerah Sapi Desa ({a['hearts']}♥)! Dapat +{qty} Susu Segar!"}
            if first_care:
                return {"ok": True, "action": "pet", "qty": 0, "pos": (a["x"], a["y"]), "msg": f"Sapi Desa diberi makan & dielus ({a['hearts']}♥)! Besok siap diperah."}
            return {"ok": True, "action": "pet", "qty": 0, "pos": (a["x"], a["y"]), "msg": f"Sapi Desa ({a['hearts']}♥) sudah diperah & kenyang hari ini."}
        if first_care:
            return {"ok": True, "action": "pet", "qty": 0, "pos": (a["x"], a["y"]), "msg": f"Ayam Kampung diberi makan & dielus ({a['hearts']}♥)! Besok bertelur di kandang."}
        return {"ok": True, "action": "pet", "qty": 0, "pos": (a["x"], a["y"]), "msg": f"Ayam Kampung ({a['hearts']}♥) senang! Pungut telur di sarang tanah."}

    def pick_daily_quest(self, day_num):
        self.active_quest = dict(DAILY_QUESTS[(day_num - 1) % len(DAILY_QUESTS)])
        self.quest_completed = False

    def is_near_npc_or_board(self, px, py, ix, iy):
        near_npc = min(math.hypot(px - self.npc_x, py - self.npc_y), math.hypot(ix - self.npc_x, iy - (self.npc_y - 20))) <= 68
        near_board = QUEST_BOARD_RECT.inflate(44, 44).collidepoint(ix, iy) or QUEST_BOARD_RECT.inflate(28, 28).collidepoint(px, py)
        return near_npc or near_board

    def is_festival_day(self, day_num):
        return day_num > 0 and day_num % 5 == 0

    def is_near_lurah(self, px, py, ix, iy, day_num):
        if not self.is_festival_day(day_num):
            return False
        return min(math.hypot(px - self.lurah_x, py - self.lurah_y), math.hypot(ix - self.lurah_x, iy - (self.lurah_y - 20))) <= 68.0

    def update(self, dt, player_pos=None, game_hours_delta=0.0):
        # Kucing Oren setia mengikuti petani!
        if player_pos is not None:
            dx = player_pos[0] - self.cat_x
            dy = player_pos[1] - self.cat_y
            dist = math.hypot(dx, dy)
            if dist > 48.0:
                step = min(dist - 42.0, 145.0 * dt)
                sx = (dx / dist) * step
                sy = (dy / dist) * step
                self.cat_x += sx
                self.cat_y += sy
                self.cat_flip = sx < -0.5
                self.cat_moving = True
            else:
                self.cat_moving = False

        for r in self.mine_rocks:
            if r["shake"] > 0.0:
                r["shake"] = max(0.0, r["shake"] - dt * 6.0)

        for m in self.artisan_machines:
            if m["working"]:
                m["hours_left"] -= game_hours_delta
                if m["hours_left"] <= 0.0:
                    m["working"] = False
                    m["ready"] = True
                    m["hours_left"] = 0.0

        self.npc_x += self.npc_dir * 32.0 * dt
        if self.npc_x < 560.0:
            self.npc_x, self.npc_dir = 560.0, 1.0
        elif self.npc_x > 990.0:
            self.npc_x, self.npc_dir = 990.0, -1.0

        for t in self.forest_trees:
            if t["shake"] > 0.0:
                t["shake"] = max(0.0, t["shake"] - dt * 6.0)

        b = PASTURE_RECT.inflate(-48, -48)
        for a in self.animals:
            a["timer"] -= dt
            if a["timer"] <= 0.0:
                if random.random() < 0.45:
                    a["vx"], a["vy"] = 0.0, 0.0
                    a["timer"] = random.uniform(1.0, 2.2)
                else:
                    ang = random.uniform(0, math.tau)
                    spd = 34.0 if a["kind"] == "chicken" else 22.0
                    a["vx"], a["vy"] = math.cos(ang) * spd, math.sin(ang) * spd
                    a["timer"] = random.uniform(1.0, 2.4)
            nx, ny = a["x"] + a["vx"] * dt, a["y"] + a["vy"] * dt
            if not b.collidepoint(nx, ny) or TROUGH_RECT.inflate(16, 16).collidepoint(nx, ny):
                a["vx"], a["vy"] = -a["vx"], -a["vy"]
                nx = max(b.left, min(b.right, nx))
                ny = max(b.top, min(b.bottom, ny))
            a["x"], a["y"] = nx, ny
            if a["vx"] < -1.0:
                a["flip"] = True
            elif a["vx"] > 1.0:
                a["flip"] = False

        if self.fishing_active:
            self.fish_cursor += self.fish_dir * dt * 1.35
            if self.fish_cursor >= 1.0:
                self.fish_cursor, self.fish_dir = 1.0, -1.0
            elif self.fish_cursor <= 0.0:
                self.fish_cursor, self.fish_dir = 0.0, 1.0

    def try_chop_tree(self, ix, iy):
        for t in self.forest_trees:
            if not t["is_cut"] and math.hypot(ix - t["x"], iy - t["y"]) <= 56:
                t["hp"] -= 1
                t["shake"] = 1.0
                if t["hp"] <= 0:
                    t["is_cut"] = True
                    t["regrow"] = 2
                    return {"ok": True, "felled": True, "wood": 3, "pos": (t["x"], t["y"]), "msg": "Pohon tumbang! Dapat +3 Kayu."}
                return {"ok": True, "felled": False, "wood": 0, "pos": (t["x"], t["y"]), "msg": f"Menebang pohon... (sisa {t['hp']} tebasan)"}
        return {"ok": False, "msg": "Dekati pohon di Hutan Barat untuk menebang!"}

    def get_orchard_stage_name(self, o):
        if not o["type"]:
            return "Kosong"
        gd = max(1, o["grow_days"])
        if o["age"] >= gd:
            return "Berbuah!" if o["has_fruit"] else "Dewasa"
        if o["age"] == 0:
            return "Bibit"
        if (o["age"] / gd) < 0.5:
            return "Tunas"
        return "Remaja"

    def try_plant_fruit_tree(self, px, py, ix, iy, seed_id, is_raining=False):
        if seed_id not in TreeSeedDB:
            return {"ok": False, "msg": "Pilih bibit Pohon Mangga [T] atau Pisang [Y]!"}
        for o in self.orchard_spots:
            if min(math.hypot(px - o["x"], py - o["y"]), math.hypot(ix - o["x"], iy - o["y"])) <= 68:
                if o["type"]:
                    return {"ok": False, "msg": "Petak ini sudah ada pohon buahnya!"}
                info = TreeSeedDB[seed_id]
                o["type"] = seed_id
                o["age"] = 0
                o["grow_days"] = info["grow_days"]
                o["regrow_days"] = info["regrow_days"]
                o["watered"] = is_raining
                o["has_fruit"] = False
                o["regrow"] = 0
                return {"ok": True, "pos": (o["x"], o["y"]), "msg": f"Menanam {info['full_name']}! Dewasa {o['grow_days']} hari (siram [3] biar 2x lebih cepat!)."}
        return {"ok": False, "msg": "Dekati lubang tanam di Kebun Buah (timur jembatan)!"}

    def try_water_fruit_tree(self, px, py, ix, iy, has_water=True):
        for o in self.orchard_spots:
            if o["type"] and min(math.hypot(px - o["x"], py - o["y"]), math.hypot(ix - o["x"], iy - o["y"])) <= 68:
                if o["has_fruit"]:
                    return {"ok": False, "found": True, "msg": "Buah sudah matang! Panen dulu pakai [4] Panen!"}
                if o["watered"]:
                    return {"ok": False, "found": True, "msg": "Pohon buah ini sudah disiram hari ini."}
                if not has_water:
                    return {"ok": False, "found": True, "no_water": True, "msg": "Air gembor habis! Ambil air di Sumur/Sungai dulu!"}
                o["watered"] = True
                return {"ok": True, "found": True, "pos": (o["x"], o["y"]), "msg": f"Menyiram {TreeSeedDB[o['type']]['name']}! Pertumbuhan besok dipercepat (+2 hari)!"}
        return {"ok": False, "found": False}

    def try_harvest_fruit_tree(self, px, py, ix, iy):
        for o in self.orchard_spots:
            if o["type"] and min(math.hypot(px - o["x"], py - o["y"]), math.hypot(ix - o["x"], iy - (o["y"] - 18))) <= 72:
                info = TreeSeedDB[o["type"]]
                gd = o["grow_days"]
                if o["age"] < gd:
                    rem = gd - o["age"]
                    st_lbl = self.get_orchard_stage_name(o)
                    w_note = " (Sudah disiram!)" if o["watered"] else " Siram [3] biar cepat besar!"
                    return {"ok": False, "found": True, "msg": f"{info['name']} [{st_lbl} · {o['age']}/{gd} hr] — Panen {rem} hr lagi!{w_note}"}
                if not o["has_fruit"]:
                    return {"ok": False, "found": True, "msg": f"{info['name']} [Dewasa] — Berbuah lagi dalam {max(1, o['regrow'])} hari! (Panen tiap {o['regrow_days']} hr)"}
                o["has_fruit"], o["regrow"] = False, o["regrow_days"]
                fid = info["fruit_id"]
                return {"ok": True, "found": True, "fruit_id": fid, "qty": 2, "pos": (o["x"], o["y"]), "msg": f"Panen +2 {ItemDB[fid]['name']}! Pohon berbuah lagi dalam {o['regrow_days']} hari."}
        return {"ok": False, "found": False}

    def is_near_water(self, px, py, ix, iy):
        in_river = (RIVER_X_START - 20) <= ix <= (RIVER_X_END + 20)
        on_bridge = (RIVER_X_START - 28) <= px <= (RIVER_X_END + 28) and (BRIDGE_Y_START - 12) <= py <= (BRIDGE_Y_END + 12)
        return in_river or on_bridge

    def start_fishing(self, ix, iy):
        self.fishing_active = True
        self.fish_pos = (max(RIVER_X_START + 20, min(RIVER_X_END - 20, ix)), iy)
        self.fish_cursor, self.fish_dir = 0.05, 1.0

    def resolve_fishing_catch(self, is_raining=False):
        self.fishing_active = False
        if self.fish_zone_start <= self.fish_cursor <= self.fish_zone_end:
            if is_raining and random.random() < 0.45:
                return {"ok": True, "fish_id": "arwana", "pos": self.fish_pos, "msg": "LANGKA! Berhasil memancing +1 Ikan Arwana Emas (240k)!"}
            return {"ok": True, "fish_id": "ikan", "pos": self.fish_pos, "msg": "Strike! Berhasil memancing +1 Ikan Nusantara!"}
        return {"ok": False, "fish_id": "", "pos": self.fish_pos, "msg": "Ikan lepas! Tekan SPASI tepat di zona hijau."}

    def try_mine_rock(self, px, py, ix, iy):
        for r in self.mine_rocks:
            if not r["broken"] and min(math.hypot(px - r["x"], py - r["y"]), math.hypot(ix - r["x"], iy - (r["y"] - 14))) <= 62.0:
                r["hp"] -= 1
                r["shake"] = 1.0
                if r["hp"] <= 0:
                    r["broken"] = True
                    drop_id, qty = "batu", 2
                    if r["kind"] == "iron":
                        drop_id, qty = "besi", 2
                    elif r["kind"] == "gold":
                        if random.random() < 0.30:
                            drop_id, qty = "akik", 1
                        else:
                            drop_id, qty = "emas", 1
                    return {"ok": True, "broken": True, "item": drop_id, "qty": qty, "pos": (r["x"], r["y"]), "msg": f"Bongkahan pecah! Dapat +{qty} {ItemDB[drop_id]['name']}!"}
                return {"ok": True, "broken": False, "item": "", "qty": 0, "pos": (r["x"], r["y"]), "msg": "Menambang batu... (1 pukulan lagi!)"}
        return {"ok": False, "msg": "Dekati bongkahan batu/bijih di Tambang Barat Laut!"}

    def try_interact_machine(self, px, py, ix, iy, player_inv):
        for m in self.artisan_machines:
            if min(math.hypot(px - m["x"], py - m["y"]), math.hypot(ix - m["x"], iy - (m["y"] - 20))) <= 56.0:
                if m["ready"]:
                    m["ready"] = False
                    oid = m["output"]
                    return {"ok": True, "found": True, "action": "collect", "item": oid, "pos": (m["x"], m["y"]), "msg": f"Ambil +1 {ItemDB[oid]['name']} dari {m['name']}!"}
                if m["working"]:
                    return {"ok": False, "found": True, "msg": f"{m['name']} sedang memproses... (selesai {max(0.1, m['hours_left']):.1f} jam / besok pagi)"}
                in_id = m["input"]
                if player_inv.get(in_id, 0) <= 0:
                    out_info = ItemDB[m["output"]]
                    return {"ok": False, "found": True, "msg": f"{m['name']} butuh 1 {ItemDB[in_id]['name']} untuk menghasilkan {out_info['name']} ({out_info['sell_price']}k)!"}
                player_inv[in_id] -= 1
                m["working"] = True
                m["hours_left"] = 1.5
                return {"ok": True, "found": True, "action": "start", "item": in_id, "pos": (m["x"], m["y"]), "msg": f"Memasukkan 1 {ItemDB[in_id]['name']} ke {m['name']}! Sedang diolah..."}
        return {"ok": False, "found": False}

    def try_pet_cat(self, _px, _py, ix, iy):
        """Harus menghadap atau mengklik Kucing Oren langsung agar tidak menghalangi alat/mesin."""
        if math.hypot(ix - self.cat_x, iy - (self.cat_y - 10)) <= 44.0:
            if not self.cat_gift_today:
                self.cat_gift_today = True
                return {"ok": True, "gift": True, "pos": (self.cat_x, self.cat_y), "msg": "Meong! Kucing Oren menemukan +45 Koin keberuntungan! ♥"}
            return {"ok": True, "gift": False, "pos": (self.cat_x, self.cat_y), "msg": "Meong~ Kucing Oren senang dielus! ♥"}
        return {"ok": False}

    def next_day(self, next_day_num=2):
        for t in self.forest_trees:
            if t["is_cut"]:
                t["regrow"] -= 1
                if t["regrow"] <= 0:
                    t["is_cut"], t["hp"] = False, t["max_hp"]

        for a in self.animals:
            if a["fed"] or self.feed_trough_filled:
                if a["kind"] == "chicken":
                    if len(self.ground_eggs) < 12:
                        qty = 2 if a["hearts"] >= 3 else 1
                        self._spawn_ground_egg(a["x"] + random.uniform(-20, 20), a["y"] + random.uniform(-14, 14), qty)
                elif a["kind"] == "cow":
                    a["can_milk"] = True
            a["fed"] = False
        self.feed_trough_filled = self.barn_upgraded
        if self.barn_upgraded:
            for a in self.animals:
                a["fed"] = True

        # Regenerasi batu tambang & selesaikan semua mesin artisan semalaman!
        for r in self.mine_rocks:
            r["broken"] = False
            r["hp"] = 2
        for m in self.artisan_machines:
            if m["working"]:
                m["working"] = False
                m["ready"] = True
                m["hours_left"] = 0.0
        self.cat_gift_today = False
        self.festival_claimed = False

        self.pick_daily_quest(next_day_num)

        for o in self.orchard_spots:
            if o["type"]:
                step_grow = 2 if o["watered"] else 1
                gd = o["grow_days"]
                if o["age"] < gd:
                    o["age"] = min(gd, o["age"] + step_grow)
                    if o["age"] >= gd:
                        o["has_fruit"] = True
                elif not o["has_fruit"]:
                    o["regrow"] = max(0, o["regrow"] - step_grow)
                    if o["regrow"] <= 0:
                        o["has_fruit"] = True
                o["watered"] = False
