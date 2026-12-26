"""
main.py
Titik masuk utama "Kebun Rempah Nusantara" versi Pygame Lengkap:
Kebun Rempah, Peternakan, Hutan Tebang Pohon, Kebun Pohon Buah,
Sumur Air, Memancing di Sungai, & Memasak di Dapur Nusantara.
"""

import math
import random
import sys
import pygame

from config import (
    ALL_SEED_ORDER,
    AnimalShopDB,
    BIN_RECT,
    COLORS,
    CropDB,
    FPS,
    GAME_TITLE,
    HOUSE_RECT,
    INT_BED_RECT,
    INT_EXIT_RECT,
    INT_ROOM_RECT,
    INT_STOVE_RECT,
    INT_TV_RECT,
    ItemDB,
    MAX_DAYS,
    RECIPES,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHOP_RECT,
    STAMINA_COST_CHOP,
    STAMINA_COST_FISH,
    STAMINA_COST_MINE,
    STAMINA_COST_PLANT,
    STAMINA_COST_TILL,
    STAMINA_COST_WATER,
    STATE_GAMEOVER,
    STATE_MENU,
    STATE_PLAYING,
    STATE_WIN,
    STOVE_RECT,
    TARGET_COINS,
    TOOL_AXE,
    TOOL_HAND,
    TOOL_HOE,
    TOOL_PICKAXE,
    TOOL_ROD,
    TOOL_SEED,
    TOOL_WATER,
    TOOLS_INFO,
    TROUGH_RECT,
    TreeSeedDB,
    UPGRADES,
    WELL_RECT,
    WORLD_HEIGHT,
    WORLD_WIDTH,
)
from grid import FarmGrid
from player import Player
from sfx import SoundManager
from ui import UI


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()

        self.ui = UI()
        self.grid = FarmGrid()
        self.player = Player()
        self.sfx = SoundManager()

        self.state = STATE_MENU
        self.current_day = 1
        self.game_hour = 6.0
        self.is_raining = False
        self.tomorrow_is_raining = True
        self.in_house = False
        self.house_player_pos = [480.0, 420.0]
        self.shop_open = False
        self.cook_open = False
        self.upgrade_open = False
        self.endless_mode = False
        self.shop_buttons = {}
        self.cook_buttons = {}
        self.upgrade_buttons = {}

        self.cam_x = 0.0
        self.cam_y = 0.0
        self._snap_camera()

        self.sleep_phase = 0
        self.sleep_fade = 0.0
        self.status_msg = ""
        self.status_color = COLORS["msg_info"]
        self.running = True

    def _snap_camera(self):
        self.cam_x = max(0.0, min(WORLD_WIDTH - SCREEN_WIDTH, self.player.x - SCREEN_WIDTH / 2))
        self.cam_y = max(0.0, min(WORLD_HEIGHT - SCREEN_HEIGHT, self.player.y - SCREEN_HEIGHT / 2))

    def _update_camera(self, dt):
        tx = max(0.0, min(WORLD_WIDTH - SCREEN_WIDTH, self.player.x - SCREEN_WIDTH / 2))
        ty = max(0.0, min(WORLD_HEIGHT - SCREEN_HEIGHT, self.player.y - SCREEN_HEIGHT / 2))
        lerp = min(1.0, dt * 7.0)
        self.cam_x += (tx - self.cam_x) * lerp
        self.cam_y += (ty - self.cam_y) * lerp

    def reset_game(self):
        self.grid = FarmGrid()
        self.player.reset()
        self.current_day = 1
        self.game_hour = 6.0
        self.is_raining = False
        self.tomorrow_is_raining = True
        self.in_house = False
        self.house_player_pos = [480.0, 420.0]
        self.shop_open = False
        self.cook_open = False
        self.upgrade_open = False
        self.endless_mode = False
        self.sleep_phase = 0
        self.sleep_fade = 0.0
        self.state = STATE_PLAYING
        self._snap_camera()
        self.sfx.play("sleep")
        self.set_status("Hari 1 dimulai! Masuk Rumah (TV Cuaca), Tambang [7], Artisan, Kucing Oren & Misi [P]!", COLORS["msg_ok"])

    def set_status(self, message, color=None):
        self.status_msg = message
        self.status_color = color if color is not None else COLORS["msg_info"]

    def check_win_condition(self):
        if not self.endless_mode and self.player.coins >= TARGET_COINS and self.current_day <= MAX_DAYS:
            self.shop_open = False
            self.cook_open = False
            self.state = STATE_WIN

    def _update_house_movement(self, dt, keys):
        mx = (-1 if (keys[pygame.K_a] or keys[pygame.K_LEFT]) else 0) + (1 if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) else 0)
        my = (-1 if (keys[pygame.K_w] or keys[pygame.K_UP]) else 0) + (1 if (keys[pygame.K_s] or keys[pygame.K_DOWN]) else 0)
        if mx == 0 and my == 0:
            return
        ln = math.hypot(mx, my)
        self.house_player_pos[0] = max(INT_ROOM_RECT.left + 26, min(INT_ROOM_RECT.right - 26, self.house_player_pos[0] + (mx / ln) * 200.0 * dt))
        self.house_player_pos[1] = max(INT_ROOM_RECT.top + 110, min(INT_ROOM_RECT.bottom - 12, self.house_player_pos[1] + (my / ln) * 200.0 * dt))
        if INT_EXIT_RECT.collidepoint(self.house_player_pos[0], self.house_player_pos[1]):
            self.in_house = False
            self.sfx.play("click")
            self.set_status("Keluar ke halaman Desa Nusantara.", COLORS["msg_info"])

    def _perform_house_action(self, click_pos=None):
        pt = click_pos if click_pos is not None else tuple(self.house_player_pos)
        if INT_BED_RECT.inflate(72, 72).collidepoint(pt):
            self.do_next_day()
            return
        if INT_TV_RECT.inflate(72, 72).collidepoint(pt):
            self.sfx.play("click")
            if self.tomorrow_is_raining:
                self.set_status("TV Ramalan Cuaca: Besok HUJAN TROPIS! Kebun otomatis tersiram & Arwana muncul!", COLORS["water_blue"])
            else:
                self.set_status("TV Ramalan Cuaca: Besok CERAH HANGAT! Cocok untuk bertani & memetik buah.", COLORS["gold"])
            return
        if INT_STOVE_RECT.inflate(72, 72).collidepoint(pt):
            self.cook_open = True
            self.sfx.play("click")
            self.set_status("Dapur Dalam dibuka! Pilih resep untuk dimasak.", COLORS["msg_info"])
            return
        if INT_EXIT_RECT.inflate(60, 60).collidepoint(pt):
            self.in_house = False
            self.sfx.play("click")
            self.set_status("Keluar ke halaman Desa Nusantara.", COLORS["msg_info"])
            return
        self.set_status("Dekati Kasur (Tidur), TV Cuaca, Dapur, atau Pintu Keluar [ESC]!", COLORS["msg_info"])

    def perform_action(self, click_world_pos=None):
        px, py = self.player.x, self.player.y
        if click_world_pos is not None:
            ix, iy = click_world_pos
            if ((ix - px) ** 2 + (iy - py) ** 2) ** 0.5 > 115.0:
                self.sfx.play("error")
                self.set_status("Dekati objeknya dulu, lalu klik atau tekan [SPASI]!", COLORS["msg_warn"])
                return
        else:
            ix, iy = self.player.get_interaction_point()

        # A. Stasiun Desa (Masuk Rumah Joglo, Dapur, Sumur, Warung, Shipping Bin, Pak Lurah Festival, Mbok Jamu)
        if HOUSE_RECT.inflate(36, 36).collidepoint(ix, iy) or HOUSE_RECT.inflate(24, 24).collidepoint(px, py):
            self.in_house = True
            self.house_player_pos = [480.0, 420.0]
            self.sfx.play("click")
            self.set_status("Masuk Rumah Joglo! Cek TV Ramalan Cuaca, Dapur, atau Kasur untuk Tidur!", COLORS["msg_ok"])
            return
        if STOVE_RECT.inflate(36, 36).collidepoint(ix, iy) or STOVE_RECT.inflate(24, 24).collidepoint(px, py):
            self.cook_open = True
            self.sfx.play("click")
            self.set_status("Tungku Dapur dibuka! Pilih resep untuk dimasak.", COLORS["msg_info"])
            return
        if WELL_RECT.inflate(40, 40).collidepoint(ix, iy) or WELL_RECT.inflate(28, 28).collidepoint(px, py):
            self.player.refill_water()
            self.player.trigger_action_anim()
            self.grid.spawn_particles(WELL_RECT.centerx, WELL_RECT.centery, "water")
            self.grid.spawn_floating_text(WELL_RECT.centerx, WELL_RECT.centery - 30, f"Air Penuh ({self.player.water_level}/{self.player.max_water})", COLORS["water_blue"])
            self.sfx.play("water")
            self.set_status(f"Mengambil air dari Sumur Desa! Gembor penuh ({self.player.water_level}/{self.player.max_water}).", COLORS["msg_ok"])
            return
        if SHOP_RECT.inflate(36, 36).collidepoint(ix, iy) or SHOP_RECT.inflate(24, 24).collidepoint(px, py):
            self.shop_open = True
            self.sfx.play("click")
            self.set_status("Warung Bibit dibuka [1–7 beli, B/ESC tutup].", COLORS["msg_info"])
            return
        if BIN_RECT.inflate(36, 36).collidepoint(ix, iy) or BIN_RECT.inflate(24, 24).collidepoint(px, py):
            self.do_sell_all()
            return
        if self.grid.systems.is_near_lurah(px, py, ix, iy, self.current_day):
            if not self.grid.systems.festival_claimed:
                self.grid.systems.festival_claimed = True
                self.player.coins += 300
                self.grid.spawn_particles(self.grid.systems.lurah_x, self.grid.systems.lurah_y - 24, "harvest", COLORS["gold"])
                self.grid.spawn_floating_text(self.player.x, self.player.y - 52, "FESTIVAL! +300 Koin!", COLORS["gold"])
                self.sfx.play("coin")
                self.set_status("Pak Lurah: 'Selamat Festival Panen Raya! Ini hadiah +300 Koin & harga jual +50%!'", COLORS["msg_ok"])
                self.check_win_condition()
            else:
                self.set_status("Pak Lurah: 'Nikmati Festival Panen Raya! Semua hasil jual naik +50% hari ini!'", COLORS["gold"])
            return
        if self.grid.systems.is_near_npc_or_board(px, py, ix, iy):
            self.do_deliver_quest()
            return

        # A2. Mesin Pengolah Artisan & Kucing Oren Peliharaan Setia!
        mach_res = self.grid.systems.try_interact_machine(px, py, ix, iy, self.player.item_inventory)
        if mach_res.get("found"):
            if mach_res["ok"]:
                self.player.trigger_action_anim()
                mx, my = mach_res["pos"]
                if mach_res["action"] == "collect":
                    oid = mach_res["item"]
                    self.player.add_item(oid, 1)
                    self.grid.spawn_particles(mx, my - 28, "harvest", ItemDB[oid]["color"])
                    self.grid.spawn_floating_text(mx, my - 56, f"+1 {ItemDB[oid]['name']}!", ItemDB[oid]["color"])
                    self.sfx.play("harvest")
                else:
                    self.sfx.play("plant")
                self.set_status(mach_res["msg"], COLORS["msg_ok"])
            else:
                self.sfx.play("error")
                self.set_status(mach_res["msg"], COLORS["msg_warn"])
            return

        cat_res = self.grid.systems.try_pet_cat(px, py, ix, iy)
        if cat_res["ok"]:
            self.player.trigger_action_anim()
            self.sfx.play("meow")
            cx_cat, cy_cat = cat_res["pos"]
            if cat_res["gift"]:
                self.player.coins += 45
                self.grid.spawn_particles(cx_cat, cy_cat - 12, "harvest", COLORS["gold"])
                self.grid.spawn_floating_text(cx_cat, cy_cat - 34, "+45 Koin ♥", COLORS["gold"])
                self.check_win_condition()
            else:
                self.grid.spawn_floating_text(cx_cat, cy_cat - 34, "Meong ♥", (255, 160, 120))
            self.set_status(cat_res["msg"], COLORS["msg_ok"])
            return

        # A3. Beliung [7] Menambang Batu, Bijih Besi, Emas & Batu Akik!
        if self.player.active_tool == TOOL_PICKAXE:
            if not self.player.has_stamina(STAMINA_COST_MINE):
                self.sfx.play("error")
                self.set_status("Stamina habis! Makan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            mres = self.grid.systems.try_mine_rock(px, py, ix, iy)
            if mres["ok"]:
                self.player.use_stamina(STAMINA_COST_MINE)
                self.player.trigger_action_anim()
                rx, ry = mres["pos"]
                self.grid.spawn_particles(rx, ry - 12, "soil")
                self.sfx.play("mine")
                if mres["broken"]:
                    iid = mres["item"]
                    self.player.add_item(iid, mres["qty"])
                    self.grid.spawn_particles(rx, ry - 16, "harvest", ItemDB[iid]["color"])
                    self.grid.spawn_floating_text(rx, ry - 42, f"+{mres['qty']} {ItemDB[iid]['name']}!", ItemDB[iid]["color"])
                    self.sfx.play("harvest")
                self.set_status(mres["msg"], COLORS["msg_ok"])
            else:
                self.sfx.play("error")
                self.set_status(mres["msg"], COLORS["msg_warn"])
            return

        # B. Kapak [5] Tebang Pohon Hutan
        if self.player.active_tool == TOOL_AXE:
            if not self.player.has_stamina(STAMINA_COST_CHOP):
                self.set_status("Stamina habis! Makan masakan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            res = self.grid.systems.try_chop_tree(ix, iy)
            if res["ok"]:
                self.player.use_stamina(STAMINA_COST_CHOP)
                self.player.trigger_action_anim()
                px, py = res["pos"]
                self.grid.spawn_particles(px, py - 20, "soil")
                if res["felled"]:
                    self.player.add_item("kayu", res["wood"])
                    self.grid.spawn_floating_text(px, py - 48, f"+{res['wood']} Kayu!", ItemDB["kayu"]["color"])
                self.set_status(res["msg"], COLORS["msg_ok"])
            else:
                self.set_status(res["msg"], COLORS["msg_warn"])
            return

        # C. Pancing [6] di Sungai / Jembatan
        if self.player.active_tool == TOOL_ROD:
            if not self.grid.systems.is_near_water(self.player.x, self.player.y, ix, iy):
                self.set_status("Berdirilah di tepi Sungai atau Jembatan Timur untuk memancing!", COLORS["msg_warn"])
                return
            if not self.player.has_stamina(STAMINA_COST_FISH):
                self.set_status("Stamina habis! Makan masakan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            self.player.use_stamina(STAMINA_COST_FISH)
            self.player.trigger_action_anim()
            self.grid.systems.start_fishing(ix, iy)
            self.grid.spawn_particles(*self.grid.systems.fish_pos, "water")
            self.set_status("Kail dilempar! Tekan [SPASI] saat kursor di zona hijau!", COLORS["msg_info"])
            return

        # D. Ambil air dari Sungai
        if self.player.active_tool == TOOL_WATER and self.grid.systems.is_near_water(self.player.x, self.player.y, ix, iy):
            self.player.refill_water()
            self.player.trigger_action_anim()
            self.grid.spawn_particles(ix, iy, "water")
            self.set_status(f"Mengambil air dari Sungai! Gembor penuh ({self.player.water_level}/{self.player.max_water}).", COLORS["msg_ok"])
            return

        # E. Interaksi Peternakan Harvest Moon:
        #    1) Isi Palung Pakan Jerami (beri makan semua ternak sekaligus)
        if TROUGH_RECT.inflate(44, 44).collidepoint(ix, iy) or TROUGH_RECT.inflate(28, 28).collidepoint(px, py):
            tres = self.grid.systems.fill_feed_trough()
            if tres["ok"]:
                self.player.trigger_action_anim()
                self.grid.spawn_particles(TROUGH_RECT.centerx, TROUGH_RECT.centery, "seed")
                for a in self.grid.systems.animals:
                    self.grid.spawn_floating_text(a["x"], a["y"] - 38, "♥", (255, 100, 120))
                self.set_status(tres["msg"], COLORS["msg_ok"])
            else:
                self.set_status(tres["msg"], COLORS["msg_info"])
            return

        #    2) Pungut Telur Ayam fisik dari sarang di tanah (prioritas sangat responsif!)
        egg_res = self.grid.systems.try_pickup_egg(px, py, ix, iy)
        if egg_res["ok"]:
            self.player.add_item("telur", egg_res["qty"])
            self.player.trigger_action_anim()
            ex, ey = egg_res["pos"]
            self.grid.spawn_particles(ex, ey - 10, "harvest", ItemDB["telur"]["color"])
            self.grid.spawn_floating_text(ex, ey - 34, f"+{egg_res['qty']} Telur!", ItemDB["telur"]["color"])
            self.set_status(egg_res["msg"], COLORS["msg_ok"])
            return

        #    3) Perah Susu Sapi & Elus/Beri Makan Ayam/Sapi (Sapi siap perah diprioritaskan!)
        ani = self.grid.systems.try_interact_animal(px, py, ix, iy)
        if ani["ok"]:
            self.player.trigger_action_anim()
            ax, ay = ani["pos"]
            if ani["action"] == "milk":
                self.player.add_item("susu", ani["qty"])
                self.grid.spawn_particles(ax, ay - 16, "water")
                self.grid.spawn_floating_text(ax, ay - 44, f"+{ani['qty']} Susu Segar! ♥", ItemDB["susu"]["color"])
            else:
                self.grid.spawn_floating_text(ax, ay - 40, "♥", (255, 100, 120))
            self.set_status(ani["msg"], COLORS["msg_ok"])
            return

        # F. Tanam Bibit Pohon Buah di Kebun Buah
        if self.player.active_tool == TOOL_SEED and self.player.selected_seed in TreeSeedDB:
            sid = self.player.selected_seed
            if self.player.seed_inventory.get(sid, 0) <= 0:
                self.sfx.play("error")
                self.set_status("Stok bibit pohon buah habis! Beli di Warung [B].", COLORS["msg_err"])
                return
            if not self.player.has_stamina(STAMINA_COST_PLANT):
                self.sfx.play("error")
                self.set_status("Stamina habis! Makan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            ores = self.grid.systems.try_plant_fruit_tree(px, py, ix, iy, sid, self.is_raining)
            if ores["ok"]:
                self.player.consume_seed(sid)
                self.player.use_stamina(STAMINA_COST_PLANT)
                self.player.trigger_action_anim()
                self.grid.spawn_particles(*ores["pos"], "seed")
                self.sfx.play("plant")
                self.set_status(ores["msg"], COLORS["msg_ok"])
            else:
                self.sfx.play("error")
                self.set_status(ores["msg"], COLORS["msg_warn"])
            return

        # F2. Siram Pohon Buah dengan Gembor [3] agar tumbuh 2x lebih cepat!
        if self.player.active_tool == TOOL_WATER:
            wores = self.grid.systems.try_water_fruit_tree(px, py, ix, iy, self.player.water_level > 0)
            if wores.get("found"):
                if wores["ok"]:
                    self.player.use_water()
                    self.player.trigger_action_anim()
                    wx_o, wy_o = wores["pos"]
                    self.grid.spawn_particles(wx_o, wy_o, "water")
                    self.grid.spawn_floating_text(wx_o, wy_o - 48, "Tumbuh Cepat!", COLORS["water_blue"])
                    self.sfx.play("water")
                    self.set_status(wores["msg"], COLORS["msg_ok"])
                else:
                    if wores.get("no_water"):
                        self.sfx.play("error")
                    self.set_status(wores["msg"], COLORS["msg_err"] if wores.get("no_water") else COLORS["msg_info"])
                return

        # G. Panen / Cek Status Pertumbuhan Pohon Buah (bisa pakai Panen [4] atau klik langsung!)
        fres = self.grid.systems.try_harvest_fruit_tree(px, py, ix, iy)
        if fres.get("found"):
            if fres["ok"]:
                fid = fres["fruit_id"]
                self.player.add_item(fid, fres["qty"])
                self.player.trigger_action_anim()
                fx, fy = fres["pos"]
                self.grid.spawn_particles(fx, fy - 40, "harvest", ItemDB[fid]["color"])
                self.grid.spawn_floating_text(fx, fy - 68, f"+{fres['qty']} {ItemDB[fid]['name']}!", ItemDB[fid]["color"])
                self.sfx.play("harvest")
                self.set_status(fres["msg"], COLORS["msg_ok"])
            else:
                self.sfx.play("click")
                self.set_status(fres["msg"], COLORS["msg_info"])
            return

        # H. Kebun Rempah 10x8
        col, row = self.player.get_target_tile()
        if not self.grid.is_valid_pos(col, row):
            self.set_status("Hadapkan karakter ke petak kebun, ternak, pohon, atau sumur!", COLORS["msg_warn"])
            return

        cx, cy = self.grid.get_tile_center(col, row)
        tool = self.player.active_tool
        if tool == TOOL_HOE:
            if not self.player.has_stamina(STAMINA_COST_TILL):
                self.sfx.play("error")
                self.set_status("Stamina habis! Makan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            tilled_any, last_msg = 0, ""
            for tc, tr in self._get_tool_area(col, row, self.player.hoe_range):
                if self.grid.is_valid_pos(tc, tr):
                    ok, msg = self.grid.till(tc, tr)
                    last_msg = msg
                    if ok:
                        tilled_any += 1
                        if self.is_raining:
                            self.grid.get_tile(tc, tr).is_watered = True
                        self.grid.spawn_particles(*self.grid.get_tile_center(tc, tr), "soil")
            if tilled_any > 0:
                self.player.use_stamina(STAMINA_COST_TILL)
                self.player.trigger_action_anim()
                self.sfx.play("till")
                self.set_status(f"Berhasil mencangkul {tilled_any} petak!" if tilled_any > 1 else last_msg, COLORS["msg_ok"])
            else:
                self.sfx.play("error")
                self.set_status(last_msg, COLORS["msg_warn"])
        elif tool == TOOL_SEED:
            cid = self.player.selected_seed
            if self.player.seed_inventory.get(cid, 0) <= 0:
                self.sfx.play("error")
                self.set_status("Stok bibit habis! Beli di Warung [B] atau ganti [Tab].", COLORS["msg_err"])
                return
            if not self.player.has_stamina(STAMINA_COST_PLANT):
                self.sfx.play("error")
                self.set_status("Stamina habis! Makan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            ok, msg = self.grid.plant(col, row, cid)
            if ok:
                self.player.consume_seed(cid)
                self.player.use_stamina(STAMINA_COST_PLANT)
                self.player.trigger_action_anim()
                self.grid.spawn_particles(cx, cy, "seed")
                self.sfx.play("plant")
            else:
                self.sfx.play("error")
            self.set_status(msg, COLORS["msg_ok"] if ok else COLORS["msg_warn"])
        elif tool == TOOL_WATER:
            if self.player.water_level <= 0:
                self.sfx.play("error")
                self.set_status("Air gembor habis! Ambil air dulu di Sumur Desa atau Sungai!", COLORS["msg_err"])
                return
            if not self.player.has_stamina(STAMINA_COST_WATER):
                self.sfx.play("error")
                self.set_status("Stamina habis! Makan [C] atau Tidur [N].", COLORS["msg_err"])
                return
            watered_any, last_wmsg = 0, ""
            for wc, wr in self._get_tool_area(col, row, self.player.water_range):
                if self.grid.is_valid_pos(wc, wr):
                    ok, msg = self.grid.water(wc, wr)
                    last_wmsg = msg
                    if ok:
                        watered_any += 1
                        self.grid.spawn_particles(*self.grid.get_tile_center(wc, wr), "water")
            if watered_any > 0:
                self.player.use_water()
                self.player.use_stamina(STAMINA_COST_WATER)
                self.player.trigger_action_anim()
                self.sfx.play("water")
                w_lbl = f"Menyiram {watered_any} petak!" if watered_any > 1 else last_wmsg
                self.set_status(f"{w_lbl} (Air: {self.player.water_level}/{self.player.max_water})", COLORS["msg_ok"])
            else:
                self.sfx.play("error")
                self.set_status(last_wmsg, COLORS["msg_warn"])
        elif tool == TOOL_HAND:
            hid, msg = self.grid.harvest(col, row)
            if hid is not None:
                self.player.add_item(hid, 1)
                self.player.trigger_action_anim()
                self.grid.spawn_particles(cx, cy, "harvest", CropDB[hid]["color"])
                self.grid.spawn_floating_text(cx, cy - 18, f"+1 {CropDB[hid]['name']}", CropDB[hid]["color"])
                self.sfx.play("harvest")
                self.set_status(msg, COLORS["msg_ok"])
            else:
                self.sfx.play("error")
                self.set_status(msg, COLORS["msg_warn"])

    def do_buy_seed(self, sid):
        ok, msg = self.player.buy_seed(sid)
        self.set_status(msg, COLORS["msg_ok"] if ok else COLORS["msg_err"])

    def do_buy_animal(self, kind):
        if kind not in AnimalShopDB:
            return
        price = AnimalShopDB[kind]["price"]
        if self.player.coins < price:
            self.set_status(f"Koin kurang! Butuh {price} Koin untuk membeli {AnimalShopDB[kind]['name']}.", COLORS["msg_err"])
            return
        res = self.grid.systems.buy_animal(kind)
        if res["ok"]:
            self.player.coins -= price
            px, py = res["pos"]
            self.grid.spawn_particles(px, py - 20, "harvest", COLORS["gold"])
            self.set_status(f"{res['msg']} (-{price} Koin)", COLORS["msg_ok"])
        else:
            self.set_status(res["msg"], COLORS["msg_warn"])

    def do_cook(self, idx, eat_now):
        if 0 <= idx < len(RECIPES):
            ok, msg = self.player.cook_recipe(RECIPES[idx], eat_now)
            self.set_status(msg, COLORS["msg_ok"] if ok else COLORS["msg_err"])

    def _get_tool_area(self, col, row, tool_range):
        if tool_range >= 9:
            return [(col + dc, row + dr) for dr in (-1, 0, 1) for dc in (-1, 0, 1)]
        fx, fy = self.player.facing
        return [(col + fx * i, row + fy * i) for i in range(tool_range)]

    def do_buy_upgrade(self, idx):
        if 0 <= idx < len(UPGRADES):
            ok, uid, msg = self.player.buy_upgrade(UPGRADES[idx])
            if ok:
                if uid == "barn_large":
                    self.grid.systems.barn_upgraded = True
                    self.grid.systems.fill_feed_trough()
                elif uid == "sprinkler_set":
                    self.grid.systems.sprinklers_unlocked = True
                    self.grid.apply_sprinklers()
                self.sfx.play("coin")
            else:
                self.sfx.play("error")
            self.set_status(msg, COLORS["msg_ok"] if ok else COLORS["msg_err"])

    def do_deliver_quest(self):
        q = self.grid.systems.active_quest
        if not q or self.grid.systems.quest_completed:
            self.set_status("Mbok Jamu: 'Terima kasih nak! Pesanan baru datang besok pagi ya!'", COLORS["msg_info"])
            return
        have = self.player.item_inventory.get(q["item"], 0)
        if have < q["qty"]:
            self.set_status(f"{q['giver']}: 'Tolong kumpulkan {q['desc']} ({have}/{q['qty']}), hadiah +{q['reward']} Koin!'", COLORS["msg_warn"])
            return
        self.player.item_inventory[q["item"]] -= q["qty"]
        self.player.coins += q["reward"]
        self.grid.systems.quest_completed = True
        self.grid.spawn_particles(self.grid.systems.npc_x, self.grid.systems.npc_y - 26, "harvest", COLORS["gold"])
        self.grid.spawn_floating_text(self.player.x, self.player.y - 52, f"MISI SELESAI! +{q['reward']} Koin!", COLORS["gold"])
        self.set_status(f"Misi {q['giver']} selesai! Bonus +{q['reward']} Koin!", COLORS["msg_ok"])
        self.check_win_condition()

    def do_sell_all(self):
        fest = self.grid.systems.is_festival_day(self.current_day)
        mult = 1.5 if fest else 1.0
        earned, count = self.player.sell_all_items(mult)
        if count == 0:
            self.sfx.play("error")
            self.set_status("Belum ada hasil panen/ternak/kayu/ikan untuk dijual.", COLORS["msg_warn"])
            return
        self.sfx.play("coin")
        tag = " (Bonus Festival +50%!)" if fest else ""
        self.grid.spawn_floating_text(self.player.x, self.player.y - 48, f"+{earned} Koin!", COLORS["gold"])
        self.set_status(f"Terjual {count} item (+{earned} Koin){tag}!", COLORS["msg_ok"])
        self.check_win_condition()

    def do_next_day(self):
        if self.sleep_phase != 0:
            return
        self.shop_open = False
        self.cook_open = False
        self.upgrade_open = False
        self.sleep_phase = 1

    def _finish_next_day(self):
        self.current_day += 1
        if not self.endless_mode and self.current_day > MAX_DAYS and self.player.coins < TARGET_COINS:
            self.state = STATE_GAMEOVER
            self.sleep_phase = 0
            self.sleep_fade = 0.0
            self.sfx.play("error")
            return
        self.game_hour = 6.0
        self.in_house = False
        self.is_raining = self.tomorrow_is_raining
        self.tomorrow_is_raining = random.random() < 0.40
        grown = self.grid.next_day(self.current_day, self.is_raining)
        self.player.restore_stamina()
        self.sfx.play("sleep")
        if self.grid.systems.is_festival_day(self.current_day):
            self.set_status(f"Pagi Hari {self.current_day}! FESTIVAL PANEN RAYA! Harga jual +50% & temui Pak Lurah untuk +300 Koin!", COLORS["gold"])
        elif self.is_raining:
            self.set_status(f"Pagi Hari {self.current_day}! HUJAN TROPIS! Kebun tersiram otomatis & Arwana muncul!", COLORS["water_blue"])
        else:
            self.set_status(f"Pagi Hari {self.current_day}! {grown} rempah tumbuh & misi harian baru tersedia!", COLORS["msg_ok"])

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if self.sleep_phase != 0:
                continue

            if self.state == STATE_MENU:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.reset_game()
            elif self.state in (STATE_WIN, STATE_GAMEOVER):
                if event.type == pygame.KEYDOWN:
                    if self.state == STATE_WIN and event.key == pygame.K_l:
                        self.endless_mode = True
                        self.state = STATE_PLAYING
                        self.set_status("Mode Bebas aktif! Lanjutkan bertani, beternak, mancing & memasak!", COLORS["msg_ok"])
                    elif event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = STATE_MENU
            elif self.state == STATE_PLAYING:
                self._handle_playing_event(event)

    def _handle_playing_event(self, event):
        if self.grid.systems.fishing_active:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    res = self.grid.systems.resolve_fishing_catch(self.is_raining)
                    if res["ok"]:
                        fid = res["fish_id"]
                        self.player.add_item(fid, 1)
                        self.grid.spawn_particles(*res["pos"], "water")
                        self.grid.spawn_floating_text(self.player.x, self.player.y - 48, f"+1 {ItemDB[fid]['name']}!", ItemDB[fid]["color"])
                        self.set_status(res["msg"], COLORS["msg_ok"])
                    else:
                        self.set_status(res["msg"], COLORS["msg_warn"])
                elif event.key == pygame.K_ESCAPE:
                    self.grid.systems.fishing_active = False
                    self.set_status("Memancing dibatalkan.", COLORS["msg_info"])
            return

        if self.shop_open:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_b, pygame.K_ESCAPE):
                    self.shop_open = False
                    self.set_status("Warung Bibit ditutup.", COLORS["msg_info"])
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                    idx = event.key - pygame.K_1
                    self.do_buy_seed(ALL_SEED_ORDER[idx])
                elif event.key == pygame.K_6:
                    self.do_buy_animal("chicken")
                elif event.key == pygame.K_7:
                    self.do_buy_animal("cow")
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for key, rect in self.shop_buttons.items():
                    if rect.collidepoint(event.pos):
                        if key == "close":
                            self.shop_open = False
                            self.set_status("Warung Bibit ditutup.", COLORS["msg_info"])
                        elif key.startswith("animal_"):
                            self.do_buy_animal(key.replace("animal_", "", 1))
                        else:
                            self.do_buy_seed(key)
                        return
            return

        if self.cook_open:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_c, pygame.K_ESCAPE):
                    self.cook_open = False
                    self.set_status("Dapur ditutup.", COLORS["msg_info"])
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    self.do_cook(event.key - pygame.K_1, True)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for key, rect in self.cook_buttons.items():
                    if rect.collidepoint(event.pos):
                        if key == "close":
                            self.cook_open = False
                            self.set_status("Dapur ditutup.", COLORS["msg_info"])
                        elif key.startswith("eat_"):
                            self.do_cook(int(key.split("_")[1]), True)
                        elif key.startswith("pack_"):
                            self.do_cook(int(key.split("_")[1]), False)
                        return
            return

        if self.upgrade_open:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_u, pygame.K_ESCAPE):
                    self.upgrade_open = False
                    self.set_status("Bengkel Upgrade ditutup.", COLORS["msg_info"])
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                    self.do_buy_upgrade(event.key - pygame.K_1)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for key, rect in self.upgrade_buttons.items():
                    if rect.collidepoint(event.pos):
                        if key == "close":
                            self.upgrade_open = False
                            self.set_status("Bengkel Upgrade ditutup.", COLORS["msg_info"])
                        elif key.startswith("upg_"):
                            self.do_buy_upgrade(int(key.split("_")[1]))
                        return
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self.ui.hud_buttons.items():
                if rect.collidepoint(event.pos):
                    if key.startswith("tool_"):
                        tid = int(key.split("_")[1])
                        self.player.select_tool(tid)
                        self.set_status(f"Alat aktif: {TOOLS_INFO[tid]['name']}.", COLORS["msg_info"])
                    elif key.startswith("seed_"):
                        sid = key.replace("seed_", "", 1)
                        self.player.select_tool(TOOL_SEED)
                        self.player.select_seed(sid)
                        self.set_status(f"Bibit dipilih: {self.player.get_seed_info(sid)['name']}.", COLORS["msg_info"])
                    elif key == "shop":
                        self.shop_open = True
                    elif key == "cook":
                        self.cook_open = True
                    elif key == "upgrade":
                        self.upgrade_open = True
                    elif key == "quest":
                        self.do_deliver_quest()
                    elif key == "sell":
                        self.do_sell_all()
                    elif key == "sleep":
                        self.do_next_day()
                    return
            # Klik langsung di dalam rumah atau di dunia game
            if self.in_house:
                self._perform_house_action(event.pos)
                return
            wx = event.pos[0] + self.cam_x
            wy = event.pos[1] + self.cam_y
            self.perform_action((wx, wy))
            return

        if event.type == pygame.KEYDOWN:
            tool_keys = {
                pygame.K_1: TOOL_HOE, pygame.K_2: TOOL_SEED, pygame.K_3: TOOL_WATER,
                pygame.K_4: TOOL_HAND, pygame.K_5: TOOL_AXE, pygame.K_6: TOOL_ROD, pygame.K_7: TOOL_PICKAXE,
            }
            if event.key in tool_keys:
                tid = tool_keys[event.key]
                self.player.select_tool(tid)
                self.sfx.play("click")
                self.set_status(f"Alat aktif: {TOOLS_INFO[tid]['name']}.", COLORS["msg_info"])
            elif event.key == pygame.K_m:
                on = self.sfx.toggle_bgm()
                self.set_status(f"Musik Nusantara: {'ON ♪' if on else 'MUTE'}", COLORS["msg_info"])
            elif event.key == pygame.K_ESCAPE and self.in_house:
                self.in_house = False
                self.sfx.play("click")
                self.set_status("Keluar dari Rumah Joglo.", COLORS["msg_info"])
            elif self.player.active_tool == TOOL_SEED and event.key in (pygame.K_q, pygame.K_w, pygame.K_e, pygame.K_t, pygame.K_y, pygame.K_TAB):
                smap = {pygame.K_q: "jahe", pygame.K_w: "kunyit", pygame.K_e: "kopi", pygame.K_t: "mangga_tree", pygame.K_y: "pisang_tree"}
                if event.key == pygame.K_TAB:
                    self.player.cycle_seed()
                else:
                    self.player.select_seed(smap[event.key])
                self.sfx.play("click")
                self.set_status(f"Bibit dipilih: {self.player.get_seed_info(self.player.selected_seed)['name']}.", COLORS["msg_info"])
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_f):
                if self.in_house:
                    self._perform_house_action()
                else:
                    self.perform_action()
            elif event.key == pygame.K_b:
                self.shop_open = True
                self.set_status("Warung Bibit dibuka [1–5 beli, B/ESC tutup].", COLORS["msg_info"])
            elif event.key == pygame.K_c:
                self.cook_open = True
                self.set_status("Dapur Nusantara dibuka [1–4 masak & makan, C/ESC tutup].", COLORS["msg_info"])
            elif event.key == pygame.K_u:
                self.upgrade_open = True
                self.set_status("Bengkel Upgrade dibuka [1–3 pakai Kayu + Koin, U/ESC tutup].", COLORS["msg_info"])
            elif event.key == pygame.K_p:
                self.do_deliver_quest()
            elif event.key == pygame.K_j:
                self.do_sell_all()
            elif event.key == pygame.K_n:
                self.do_next_day()

    def update(self, dt):
        if self.sleep_phase == 1:
            self.sleep_fade = min(1.0, self.sleep_fade + dt * 3.8)
            if self.sleep_fade >= 1.0:
                self._finish_next_day()
                self.sleep_phase = 2
            return
        elif self.sleep_phase == 2:
            self.sleep_fade = max(0.0, self.sleep_fade - dt * 3.2)
            if self.sleep_fade <= 0.0:
                self.sleep_phase = 0

        if self.state == STATE_PLAYING:
            paused = self.shop_open or self.cook_open or self.upgrade_open or self.grid.systems.fishing_active
            hr_delta = 0.0 if paused else (dt / 12.0)
            self.grid.update(dt, self.is_raining, (self.player.x, self.player.y) if not self.in_house else None, hr_delta)
            if not paused:
                if self.in_house:
                    self._update_house_movement(dt, pygame.key.get_pressed())
                else:
                    self.player.update(dt, pygame.key.get_pressed(), self.grid.obstacles)
                self.game_hour += hr_delta
                if self.game_hour >= 23.8:
                    self.set_status("Sudah larut malam! Petani tertidur hingga esok pagi...", COLORS["msg_warn"])
                    self.do_next_day()
            self._update_camera(dt)

    def render(self):
        if self.state == STATE_MENU:
            self.ui.draw_menu(self.screen)
        else:
            if self.in_house:
                self.ui.draw_house_interior(self.screen, self.house_player_pos)
            else:
                cx, cy = int(self.cam_x), int(self.cam_y)
                is_night = self.game_hour >= 18.5
                self.grid.draw_ground(self.screen, cx, cy, self.player.get_target_tile(), self.current_day)
                self.grid.draw_ysorted_world(self.screen, self.player, cx, cy, self.current_day)

                # Pencahayaan real-time (Hujan mendung / Sore jingga / Malam gelap)
                tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                if self.game_hour >= 19.0:
                    tint.fill((16, 22, 58, 128))
                elif self.game_hour >= 16.0:
                    t = (self.game_hour - 16.0) / 3.0
                    tint.fill((int(255 * (1 - t) + 25 * t), int(155 * (1 - t) + 30 * t), int(55 * (1 - t) + 75 * t), int(40 + 75 * t)))
                elif self.is_raining:
                    tint.fill((45, 78, 118, 52))
                self.screen.blit(tint, (0, 0))

                # Gambar efek lentera malam, kunang-kunang, kupu-kupu, & hujan di atas tint agar bercahaya terang!
                self.grid.draw_effects(self.screen, cx, cy, self.is_raining, is_night)

            self.ui.draw_hud(self.screen, self.player, self.grid, self.current_day, self.game_hour, self.is_raining, self.endless_mode, self.status_msg, self.status_color, self.sleep_fade)

            if self.state == STATE_PLAYING and self.shop_open:
                self.shop_buttons = self.ui.draw_shop_popup(self.screen, self.player, self.grid.systems)
            elif self.state == STATE_PLAYING and self.cook_open:
                self.cook_buttons = self.ui.draw_cook_popup(self.screen, self.player)
            elif self.state == STATE_PLAYING and self.upgrade_open:
                self.upgrade_buttons = self.ui.draw_upgrade_popup(self.screen, self.player)
            elif self.state == STATE_WIN:
                self.ui.draw_end_screen(self.screen, True, self.current_day, self.player.coins)
            elif self.state == STATE_GAMEOVER:
                self.ui.draw_end_screen(self.screen, False, self.current_day, self.player.coins)

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
