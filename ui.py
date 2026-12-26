"""
ui.py
HUD Full-Screen Stardew Valley Nusantara untuk Pygame:
Kalender + Koin + Air Gembor, Tas Hasil, Bar Stamina Vertikal, Hotbar 6 Alat + 5 Bibit,
Popup Warung Bibit [B], Popup Dapur Masak [C], Mini-Game Memancing, Menu/Win/GameOver.
"""

import pygame
from config import (
    ALL_SEED_ORDER,
    ANIMAL_SHOP_ORDER,
    AnimalShopDB,
    BRIDGE_Y_END,
    BRIDGE_Y_START,
    COLORS,
    CropDB,
    DAYS_PER_MONTH,
    GRID_COLS,
    GRID_OFFSET_X,
    GRID_OFFSET_Y,
    GRID_ROWS,
    INT_BED_RECT,
    INT_EXIT_RECT,
    INT_ROOM_RECT,
    INT_RUG_RECT,
    INT_STOVE_RECT,
    INT_TV_RECT,
    ITEM_ORDER,
    ItemDB,
    MAX_DAYS,
    PASTURE_RECT,
    RECIPES,
    RIVER_X_END,
    RIVER_X_START,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TARGET_COINS,
    TILE_SIZE,
    TOOL_SEED,
    TOOLS_INFO,
    TOOLS_ORDER,
    UPGRADES,
    WORLD_HEIGHT,
    WORLD_WIDTH,
    load_pixel_sprite,
)


class UI:
    def __init__(self):
        self.font_title = pygame.font.SysFont("segoeui", 34, bold=True)
        self.font_heading = pygame.font.SysFont("segoeui", 19, bold=True)
        self.font_body = pygame.font.SysFont("segoeui", 14)
        self.font_body_bold = pygame.font.SysFont("segoeui", 14, bold=True)
        self.font_small = pygame.font.SysFont("segoeui", 11)
        self.font_small_bold = pygame.font.SysFont("segoeui", 11, bold=True)
        self.font_tiny = pygame.font.SysFont("segoeui", 9, bold=True)
        self.icons = {}
        self.hud_buttons = {}
        self._load_icons()

    def _load_icons(self):
        self.icons["icon_coin"] = load_pixel_sprite("icon_coin", (20, 20))
        self.icons["icon_sun"] = load_pixel_sprite("icon_sun", (22, 22))
        self.icons["icon_rain"] = load_pixel_sprite("icon_rain", (22, 22))
        self.icons["icon_moon"] = load_pixel_sprite("icon_moon", (22, 22))
        self.icons["icon_energy"] = load_pixel_sprite("icon_energy", (24, 24))
        self.icons["icon_water_sm"] = load_pixel_sprite("icon_water", (20, 20))
        for n in ("icon_hoe", "icon_seed", "icon_water", "icon_hand", "icon_axe", "icon_rod", "icon_pickaxe"):
            self.icons[n] = load_pixel_sprite(n, (26, 26))
            self.icons[f"{n}_lg"] = load_pixel_sprite(n, (32, 32))
        for n in (
            "icon_jahe", "icon_kunyit", "icon_kopi", "icon_wood", "icon_egg", "icon_milk",
            "icon_mango", "icon_banana", "icon_fish", "icon_arwana", "icon_dish",
            "icon_stone", "icon_iron", "icon_gold", "icon_akik",
            "icon_kopi_bubuk", "icon_jamu", "icon_keju",
        ):
            self.icons[n] = load_pixel_sprite(n, (26, 26))
            self.icons[f"{n}_sm"] = load_pixel_sprite(n, (15, 15))
            self.icons[f"{n}_lg"] = load_pixel_sprite(n, (32, 32))
        self.icons["sprinkler_lg"] = load_pixel_sprite("sprinkler", (32, 32))
        self.icons["animal_barn_lg"] = load_pixel_sprite("animal_barn", (38, 26))
        self.icons["mascot"] = load_pixel_sprite("farmer_down_0", (48, 72))
        self.icons["farmer_int"] = load_pixel_sprite("farmer_down_0", (40, 60))
        self.icons["house_bed"] = load_pixel_sprite("house_bed", INT_BED_RECT.size)
        self.icons["house_tv"] = load_pixel_sprite("house_tv", INT_TV_RECT.size)
        self.icons["batik_rug"] = load_pixel_sprite("batik_rug", INT_RUG_RECT.size)
        self.icons["kitchen_stove_int"] = load_pixel_sprite("kitchen_stove", INT_STOVE_RECT.size)
        self.icons["chicken_0"] = load_pixel_sprite("chicken_0", (36, 36))
        self.icons["cow_0"] = load_pixel_sprite("cow_0", (48, 40))

    def _draw_wood_box(self, surface, rect, bg, border=None):
        if border is None:
            border = COLORS["hud_border"]
        if len(bg) == 4:
            s = pygame.Surface(rect.size, pygame.SRCALPHA)
            s.fill(bg)
            surface.blit(s, rect.topleft)
        else:
            pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, border, rect, 2)
        pygame.draw.rect(surface, COLORS["hud_border_dark"], rect.inflate(2, 2), 1)

    def _blit_text(self, surface, font, text, pos, color):
        surface.blit(font.render(text, True, (22, 12, 6)), (pos[0] + 1, pos[1] + 1))
        surface.blit(font.render(text, True, color), pos)

    def _blit_centered(self, surface, font, text, rect, color):
        tw, th = font.size(text)
        self._blit_text(surface, font, text, (rect.centerx - tw // 2, rect.centery - th // 2), color)

    def draw_hud(self, surface, player, grid, current_day, game_hour, is_raining, endless_mode, status_msg="", status_color=None, fade_alpha=0.0):
        systems = grid.systems
        if status_color is None:
            status_color = COLORS["msg_info"]
        self.hud_buttons = {}
        stam_ratio = player.stamina / player.max_stamina

        # 1. Kanan Atas: Kalender, Jam Real-Time, Cuaca, Koin & Bar Air Gembor
        cal = pygame.Rect(SCREEN_WIDTH - 242, 10, 232, 114)
        self._draw_wood_box(surface, cal, COLORS["hud_bg"])
        w_icon = "icon_rain" if is_raining else ("icon_moon" if game_hour >= 18.5 else "icon_sun")
        surface.blit(self.icons[w_icon], (cal.left + 10, cal.top + 8))
        hh = int(game_hour)
        mm = int((game_hour - hh) * 60) // 10 * 10
        month_num = ((current_day - 1) // DAYS_PER_MONTH) + 1
        day_in_month = ((current_day - 1) % DAYS_PER_MONTH) + 1
        self._blit_text(surface, self.font_small_bold, f"Bln {month_num} Hr {day_in_month} · {hh:02d}:{mm:02d}", (cal.left + 36, cal.top + 11), COLORS["text_light"])
        fest = systems.is_festival_day(current_day)
        w_lbl = "FESTIVAL!" if fest else ("Hujan!" if is_raining else ("Malam" if game_hour >= 18.5 else ("Sore" if game_hour >= 15.5 else "Cerah")))
        w_col = (255, 118, 130) if fest else (COLORS["water_blue"] if is_raining else COLORS["gold"])
        self._blit_text(surface, self.font_small_bold, w_lbl, (cal.right - 68, cal.top + 11), w_col)
        pygame.draw.line(surface, COLORS["hud_border"], (cal.left + 8, cal.top + 36), (cal.right - 8, cal.top + 36), 1)

        surface.blit(self.icons["icon_coin"], (cal.left + 10, cal.top + 42))
        self._blit_text(surface, self.font_body_bold, f"{player.coins} / {TARGET_COINS} Koin", (cal.left + 36, cal.top + 42), COLORS["gold"])
        coin_r = min(1.0, player.coins / TARGET_COINS)
        pygame.draw.rect(surface, COLORS["hud_border_dark"], (cal.left + 10, cal.top + 67, 212, 7))
        if coin_r > 0:
            pygame.draw.rect(surface, COLORS["gold"], (cal.left + 12, cal.top + 69, int(208 * coin_r), 3))

        surface.blit(self.icons["icon_water_sm"], (cal.left + 10, cal.top + 82))
        self._blit_text(surface, self.font_small_bold, f"Air: {player.water_level}/{player.max_water}", (cal.left + 36, cal.top + 83), COLORS["water_blue"])
        pygame.draw.rect(surface, COLORS["hud_border_dark"], (cal.left + 102, cal.top + 86, 120, 10))
        wr = player.water_level / player.max_water
        if wr > 0:
            pygame.draw.rect(surface, COLORS["water_blue"], (cal.left + 104, cal.top + 88, int(116 * wr), 6))

        # 2. Kiri Atas: Tas Hasil Desa
        owned = [iid for iid in ITEM_ORDER if player.item_inventory.get(iid, 0) > 0]
        box_h = 52 + max(1, min(len(owned), 6)) * 18
        inv = pygame.Rect(10, 10, 212, box_h)
        self._draw_wood_box(surface, inv, COLORS["hud_bg"])
        self._blit_text(surface, self.font_small_bold, "TAS HASIL DESA", (inv.left + 10, inv.top + 6), COLORS["gold"])
        iy = inv.top + 24
        if not owned:
            self._blit_text(surface, self.font_small, "(Kosong - panen/ternak/mancing)", (inv.left + 10, iy), COLORS["text_muted"])
        else:
            for iid in owned[:6]:
                it = ItemDB[iid]
                surface.blit(self.icons[f"{it['icon']}_sm"], (inv.left + 8, iy))
                self._blit_text(surface, self.font_small, f"{it['name']}: {player.item_inventory[iid]} ({it['sell_price']}k)", (inv.left + 28, iy - 1), COLORS["text_light"])
                iy += 18
        sell_mult = 1.5 if fest else 1.0
        tv = player.get_total_inventory_value(sell_mult)
        ftag = " (+50%!)" if fest else ""
        self._blit_text(surface, self.font_small_bold, f"Total Jual [J]: {tv} Koin{ftag}", (inv.left + 10, inv.bottom - 20), COLORS["stamina_high"] if tv > 0 else COLORS["text_muted"])

        # 2B. Kartu Misi Harian Mbok Jamu
        if systems.active_quest:
            q_rect = pygame.Rect(10, inv.bottom + 8, 212, 54)
            self._draw_wood_box(surface, q_rect, COLORS["hud_bg"], COLORS["stamina_high"] if systems.quest_completed else COLORS["gold"])
            q = systems.active_quest
            if systems.quest_completed:
                self._blit_text(surface, self.font_small_bold, "MISI HARIAN SELESAI!", (q_rect.left + 10, q_rect.top + 8), COLORS["stamina_high"])
                self._blit_text(surface, self.font_small, "Tunggu pesanan baru besok.", (q_rect.left + 10, q_rect.top + 28), COLORS["text_muted"])
            else:
                have = player.item_inventory.get(q["item"], 0)
                self._blit_text(surface, self.font_small_bold, f"MISI [P]: {q['giver']}", (q_rect.left + 10, q_rect.top + 5), COLORS["gold"])
                self._blit_text(surface, self.font_small, f"Butuh {q['desc']} ({have}/{q['qty']}) -> +{q['reward']}k", (q_rect.left + 10, q_rect.top + 21), COLORS["text_light"])
                self._blit_text(surface, self.font_tiny, "Serahkan ke Mbok Jamu / Papan!", (q_rect.left + 10, q_rect.top + 37), COLORS["stamina_high"] if have >= q["qty"] else COLORS["text_muted"])
            self.hud_buttons["quest"] = q_rect

        # 2C. Minimap Desa (Kanan Atas di bawah Kalender)
        self._draw_minimap(surface, player, grid)

        # 3. Tengah Atas: Toast Notifikasi
        if status_msg:
            bw = max(220, min(460, self.font_small_bold.size(status_msg)[0] + 26))
            toast = pygame.Rect((SCREEN_WIDTH - bw) // 2, 12, bw, 26)
            self._draw_wood_box(surface, toast, COLORS["hud_bg"])
            self._blit_centered(surface, self.font_small_bold, status_msg, toast, status_color)

        # 4. Kanan Bawah: Bar Stamina Vertikal + 4 Tombol Cepat
        sp = pygame.Rect(SCREEN_WIDTH - 58, SCREEN_HEIGHT - 166, 48, 156)
        self._draw_wood_box(surface, sp, COLORS["hud_bg"])
        surface.blit(self.icons["icon_energy"], (sp.left + 12, sp.top + 8))
        bar_bg = pygame.Rect(sp.left + 14, sp.top + 36, 20, 94)
        pygame.draw.rect(surface, COLORS["hud_border_dark"], bar_bg)
        sc = COLORS["stamina_high"] if stam_ratio > 0.5 else (COLORS["stamina_mid"] if stam_ratio > 0.25 else COLORS["stamina_low"])
        fh = int(90 * stam_ratio)
        if fh > 0:
            pygame.draw.rect(surface, sc, (bar_bg.left + 2, bar_bg.bottom - 2 - fh, 16, fh))
        self._blit_centered(surface, self.font_small_bold, str(player.stamina), pygame.Rect(sp.left, sp.bottom - 22, sp.width, 18), COLORS["text_light"])

        qy = SCREEN_HEIGHT - 178
        for key, lbl in (("shop", "[B] Warung"), ("cook", "[C] Masak"), ("upgrade", "[U] Upgrade"), ("sell", "[J] Jual"), ("sleep", "[N] Tidur")):
            r = pygame.Rect(SCREEN_WIDTH - 156, qy, 90, 28)
            self._draw_wood_box(surface, r, COLORS["hud_panel"])
            self._blit_centered(surface, self.font_small_bold, lbl, r, COLORS["text_light"])
            self.hud_buttons[key] = r
            qy += 34

        # 5. Bawah: Hotbar 7 Alat (1-7) + 5 Bibit (Q/W/E/T/Y)
        slot_sz, gap, div_w = 42, 4, 10
        total_w = 12 * slot_sz + 10 * gap + div_w + 16
        bar_x, bar_y = 12, SCREEN_HEIGHT - 62
        self._draw_wood_box(surface, pygame.Rect(bar_x, bar_y, total_w, 52), COLORS["hud_bg"])

        sx, sy = bar_x + 8, bar_y + 5
        for tid in TOOLS_ORDER:
            info = TOOLS_INFO[tid]
            is_act = player.active_tool == tid
            sr = pygame.Rect(sx, sy, slot_sz, slot_sz)
            self._draw_wood_box(surface, sr, COLORS["hud_active"] if is_act else COLORS["hud_slot"], COLORS["highlight"] if is_act else COLORS["hud_border"])
            surface.blit(self.icons[info["icon"]], (sx + 8, sy + 6))
            self._blit_text(surface, self.font_tiny, info["key"], (sx + 3, sy + 1), COLORS["gold"])
            self._blit_centered(surface, self.font_tiny, info["name"], pygame.Rect(sx, sy + 30, slot_sz, 12), COLORS["text_light"])
            self.hud_buttons[f"tool_{tid}"] = sr
            sx += slot_sz + gap

        pygame.draw.line(surface, COLORS["hud_border"], (sx + 2, sy + 4), (sx + 2, sy + slot_sz - 4), 2)
        sx += div_w

        for sid in ALL_SEED_ORDER:
            info = player.get_seed_info(sid)
            qty = player.seed_inventory.get(sid, 0)
            is_sel = player.selected_seed == sid
            sr = pygame.Rect(sx, sy, slot_sz, slot_sz)
            bg = COLORS["hud_active"] if (is_sel and player.active_tool == TOOL_SEED) else COLORS["hud_slot"]
            self._draw_wood_box(surface, sr, bg, COLORS["highlight"] if is_sel else COLORS["hud_border"])
            surface.blit(self.icons[info["icon"]], (sx + 8, sy + 6))
            self._blit_text(surface, self.font_tiny, info["key"], (sx + 3, sy + 1), COLORS["gold"])
            self._blit_text(surface, self.font_tiny, f"x{qty}", (sx + slot_sz - 18, sy + 29), COLORS["gold"] if qty > 0 else COLORS["text_muted"])
            self.hud_buttons[f"seed_{sid}"] = sr
            sx += slot_sz + gap

        # Mini-game Mancing
        if systems.fishing_active:
            pw, ph = 340, 96
            px, py = (SCREEN_WIDTH - pw) // 2, 110
            self._draw_wood_box(surface, pygame.Rect(px, py, pw, ph), COLORS["hud_bg_solid"], COLORS["water_blue"])
            self._blit_centered(surface, self.font_body_bold, "MEMANCING! Tekan [SPASI] di Zona Hijau!", pygame.Rect(px, py + 8, pw, 22), COLORS["gold"])
            bar = pygame.Rect(px + 24, py + 42, pw - 48, 24)
            pygame.draw.rect(surface, (26, 48, 72), bar)
            zx = int(bar.left + bar.width * systems.fish_zone_start)
            zw = int(bar.width * (systems.fish_zone_end - systems.fish_zone_start))
            pygame.draw.rect(surface, COLORS["stamina_high"], (zx, bar.top + 2, zw, bar.height - 4))
            cx = int(bar.left + bar.width * systems.fish_cursor)
            pygame.draw.rect(surface, COLORS["gold"], (cx - 2, bar.top - 3, 4, bar.height + 6))
            fish_ico = self.icons["icon_arwana" if is_raining else "icon_fish"]
            surface.blit(fish_ico, (cx - 13, bar.top - 1))
            pygame.draw.rect(surface, COLORS["hud_border"], bar, 2)
            self._blit_centered(surface, self.font_small, "Tekan [ESC] untuk batal", pygame.Rect(px, py + 72, pw, 18), COLORS["text_muted"])

        if fade_alpha > 0.01:
            fs = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fs.fill((12, 10, 24, int(255 * min(1.0, fade_alpha))))
            surface.blit(fs, (0, 0))

    def draw_shop_popup(self, surface, player, systems=None):
        ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        ov.fill(COLORS["overlay"])
        surface.blit(ov, (0, 0))
        pw, ph = 820, 456
        px, py = (SCREEN_WIDTH - pw) // 2, (SCREEN_HEIGHT - ph) // 2
        self._draw_wood_box(surface, pygame.Rect(px, py, pw, ph), COLORS["hud_bg_solid"], COLORS["gold"])
        self._blit_text(surface, self.font_heading, "WARUNG DESA — BIBIT & TERNAK", (px + 22, py + 14), COLORS["gold"])
        ct = f"Koin Anda: {player.coins}"
        self._blit_text(surface, self.font_body_bold, ct, (px + pw - self.font_body_bold.size(ct)[0] - 24, py + 18), COLORS["text_light"])

        buttons = {}
        left_w = 472
        iy = py + 56
        for idx, sid in enumerate(ALL_SEED_ORDER, start=1):
            info = player.get_seed_info(sid)
            rr = pygame.Rect(px + 18, iy, left_w, 62)
            self._draw_wood_box(surface, rr, COLORS["hud_panel"])
            surface.blit(self.icons[f"{info['icon']}_lg"], (rr.left + 10, rr.top + 15))
            title = f"[{idx}] {info.get('full_name', info['name'])}"
            if sid in CropDB:
                sub = f"Kebun | {info['max_stage']} hr | Jual {info['sell_price']}k | Stok: {player.seed_inventory.get(sid, 0)}"
            else:
                sub = f"Kebun Buah | Dewasa {info['grow_days']} hr · Panen tiap {info['regrow_days']} hr | Stok: {player.seed_inventory.get(sid, 0)}"
            self._blit_text(surface, self.font_body_bold, title, (rr.left + 50, rr.top + 10), COLORS["text_light"])
            self._blit_text(surface, self.font_small, sub, (rr.left + 50, rr.top + 34), COLORS["text_muted"])
            can = player.coins >= info["seed_price"]
            br = pygame.Rect(rr.right - 104, rr.centery - 16, 94, 32)
            self._draw_wood_box(surface, br, COLORS["btn_buy"] if can else COLORS["btn_buy_disabled"])
            self._blit_centered(surface, self.font_small_bold, f"Beli {info['seed_price']}k", br, COLORS["text_light"])
            buttons[sid] = br
            iy += 69

        # Kolom Kanan: Beli Hewan Ternak (6 = Ayam, 7 = Sapi)
        rx = px + left_w + 32
        rw = pw - left_w - 50
        self._blit_text(surface, self.font_body_bold, "BELI HEWAN TERNAK", (rx, py + 56), COLORS["gold"])
        ay = py + 82
        for i, kind in enumerate(ANIMAL_SHOP_ORDER):
            ainfo = AnimalShopDB[kind]
            cur_cnt = systems.count_animals(kind) if systems is not None else 0
            max_cnt = systems.get_animal_cap(kind) if systems is not None else ainfo["max_count"]
            box = pygame.Rect(rx, ay, rw, 132)
            self._draw_wood_box(surface, box, COLORS["hud_panel"])
            surface.blit(self.icons[ainfo["icon"]], (box.left + 12, box.top + 14))
            self._blit_text(surface, self.font_body_bold, f"[{6 + i}] {ainfo['name']}", (box.left + 68, box.top + 14), COLORS["text_light"])
            self._blit_text(surface, self.font_small_bold, f"Kandang: {cur_cnt} / {max_cnt}", (box.left + 68, box.top + 38), COLORS["gold"])
            self._blit_text(surface, self.font_small, ainfo["desc"], (box.left + 12, box.top + 64), COLORS["text_muted"])
            can_a = player.coins >= ainfo["price"] and cur_cnt < max_cnt
            abtn = pygame.Rect(box.left + 12, box.bottom - 40, box.width - 24, 30)
            self._draw_wood_box(surface, abtn, COLORS["btn_buy"] if can_a else COLORS["btn_buy_disabled"])
            self._blit_centered(surface, self.font_small_bold, f"Beli {ainfo['price']} Koin", abtn, COLORS["text_light"])
            buttons[f"animal_{kind}"] = abtn
            ay += 146

        cr = pygame.Rect(px + pw - 140, py + ph - 42, 120, 28)
        self._draw_wood_box(surface, cr, COLORS["btn_close"])
        self._blit_centered(surface, self.font_small_bold, "Tutup [B / ESC]", cr, COLORS["text_light"])
        buttons["close"] = cr
        self._blit_text(surface, self.font_small, "Tekan 1–5 beli bibit, 6–7 beli Ayam/Sapi, atau klik tombol.", (px + 20, py + ph - 34), COLORS["text_muted"])
        return buttons

    def draw_cook_popup(self, surface, player):
        ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        ov.fill(COLORS["overlay"])
        surface.blit(ov, (0, 0))
        pw, ph = 590, 400
        px, py = (SCREEN_WIDTH - pw) // 2, (SCREEN_HEIGHT - ph) // 2
        self._draw_wood_box(surface, pygame.Rect(px, py, pw, ph), COLORS["hud_bg_solid"], COLORS["gold"])
        self._blit_text(surface, self.font_heading, "DAPUR MASAK NUSANTARA", (px + 24, py + 14), COLORS["gold"])
        self._blit_text(surface, self.font_body_bold, f"Stamina: {player.stamina}/{player.max_stamina}", (px + pw - 160, py + 18), COLORS["stamina_high"])

        buttons = {}
        iy = py + 58
        for i, rec in enumerate(RECIPES):
            rr = pygame.Rect(px + 20, iy, pw - 40, 68)
            self._draw_wood_box(surface, rr, COLORS["hud_panel"])
            rec_icon = "icon_fish_lg" if rec["id"] == "ikan_bakar" else ("icon_egg_lg" if rec["id"] == "telur_rempah" else ("icon_kopi_lg" if rec["id"] == "kopi_susu" else "icon_dish_lg"))
            surface.blit(self.icons[rec_icon], (rr.left + 12, rr.top + 18))
            self._blit_text(surface, self.font_body_bold, f"[{i + 1}] {rec['name']}", (rr.left + 54, rr.top + 10), COLORS["text_light"])
            self._blit_text(surface, self.font_small, f"Bahan: {rec['desc']} | +{rec['stamina']} Stamina | Jual: {rec['sell_price']}k", (rr.left + 54, rr.top + 34), COLORS["text_muted"])
            ok = player.can_cook(rec)
            eb = pygame.Rect(rr.right - 214, rr.centery - 16, 98, 32)
            pb = pygame.Rect(rr.right - 108, rr.centery - 16, 96, 32)
            self._draw_wood_box(surface, eb, COLORS["btn_eat"] if ok else COLORS["btn_buy_disabled"])
            self._draw_wood_box(surface, pb, COLORS["btn_buy"] if ok else COLORS["btn_buy_disabled"])
            self._blit_centered(surface, self.font_small_bold, f"Makan +{rec['stamina']}", eb, COLORS["text_light"])
            self._blit_centered(surface, self.font_small_bold, f"Simpan {rec['sell_price']}k", pb, COLORS["text_light"])
            buttons[f"eat_{i}"] = eb
            buttons[f"pack_{i}"] = pb
            iy += 75

        cr = pygame.Rect(px + pw - 140, py + ph - 42, 120, 28)
        self._draw_wood_box(surface, cr, COLORS["btn_close"])
        self._blit_centered(surface, self.font_small_bold, "Tutup [C / ESC]", cr, COLORS["text_light"])
        buttons["close"] = cr
        self._blit_text(surface, self.font_small, "Tekan 1–4 untuk Masak & Makan, atau klik Simpan untuk dijual.", (px + 22, py + ph - 34), COLORS["text_muted"])
        return buttons

    def _draw_minimap(self, surface, player, grid):
        mm = pygame.Rect(SCREEN_WIDTH - 150, 132, 140, 90)
        self._draw_wood_box(surface, mm, (72, 122, 54))
        sx, sy = mm.width / WORLD_WIDTH, mm.height / WORLD_HEIGHT
        pygame.draw.rect(surface, (36, 86, 38), (mm.left + int(60 * sx), mm.top + int(120 * sy), int(320 * sx), int(380 * sy)))
        pygame.draw.rect(surface, (136, 178, 86), (mm.left + int(PASTURE_RECT.left * sx), mm.top + int(PASTURE_RECT.top * sy), int(PASTURE_RECT.width * sx), int(PASTURE_RECT.height * sy)))
        pygame.draw.rect(surface, (46, 136, 192), (mm.left + int(RIVER_X_START * sx), mm.top, max(4, int((RIVER_X_END - RIVER_X_START) * sx)), mm.height))
        pygame.draw.rect(surface, (168, 112, 62), (mm.left + int(RIVER_X_START * sx), mm.top + int(BRIDGE_Y_START * sy), max(4, int((RIVER_X_END - RIVER_X_START) * sx)), max(4, int((BRIDGE_Y_END - BRIDGE_Y_START) * sy))))

        fx, fy = mm.left + int(GRID_OFFSET_X * sx), mm.top + int(GRID_OFFSET_Y * sy)
        fw, fh = int(GRID_COLS * TILE_SIZE * sx), int(GRID_ROWS * TILE_SIZE * sy)
        pygame.draw.rect(surface, (146, 184, 84), (fx, fy, fw, fh))
        tw, th = fw / GRID_COLS, fh / GRID_ROWS
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                t = grid.tiles[r][c]
                if t.is_ready_to_harvest():
                    pygame.draw.rect(surface, COLORS["gold"], (fx + int(c * tw), fy + int(r * th), max(2, int(tw)), max(2, int(th))))
                elif t.is_tilled:
                    pygame.draw.rect(surface, (136, 86, 48), (fx + int(c * tw), fy + int(r * th), max(2, int(tw)), max(2, int(th))))

        # NPC Mbok Jamu (magenta) & Petani (putih-emas)
        pygame.draw.rect(surface, (242, 96, 138), (mm.left + int(grid.systems.npc_x * sx) - 2, mm.top + int(grid.systems.npc_y * sy) - 2, 4, 4))
        px, py = mm.left + int(player.x * sx), mm.top + int(player.y * sy)
        pygame.draw.rect(surface, (255, 255, 255), (px - 3, py - 3, 6, 6))
        pygame.draw.rect(surface, COLORS["gold"], (px - 2, py - 2, 4, 4))

    def draw_house_interior(self, surface, house_player_pos):
        """Interior Rumah Joglo Nusantara: dinding kayu, karpet batik, Kasur, TV Cuaca, Dapur, & Pintu Keluar."""
        surface.fill((26, 16, 12))
        rm = INT_ROOM_RECT
        self._draw_wood_box(surface, rm, (146, 98, 56), COLORS["gold"])
        pygame.draw.rect(surface, (216, 188, 144), (rm.left + 2, rm.top + 2, rm.width - 4, 86))
        for fy in range(rm.top + 92, rm.bottom, 24):
            pygame.draw.line(surface, (118, 76, 40), (rm.left + 2, fy), (rm.right - 2, fy), 2)

        surface.blit(self.icons["batik_rug"], INT_RUG_RECT.topleft)
        surface.blit(self.icons["house_bed"], INT_BED_RECT.topleft)
        surface.blit(self.icons["house_tv"], INT_TV_RECT.topleft)
        surface.blit(self.icons["kitchen_stove_int"], INT_STOVE_RECT.topleft)

        self._draw_wood_box(surface, INT_EXIT_RECT, (94, 54, 28), COLORS["gold"])
        self._blit_centered(surface, self.font_small_bold, "KELUAR [ESC]", INT_EXIT_RECT, COLORS["text_light"])

        self._blit_centered(surface, self.font_small_bold, "Kasur [Tidur]", pygame.Rect(INT_BED_RECT.left, INT_BED_RECT.bottom + 2, INT_BED_RECT.width, 18), COLORS["gold"])
        self._blit_centered(surface, self.font_small_bold, "TV Ramalan Cuaca", pygame.Rect(INT_TV_RECT.left - 18, INT_TV_RECT.bottom + 2, INT_TV_RECT.width + 36, 18), COLORS["water_blue"])
        self._blit_centered(surface, self.font_small_bold, "Dapur [Masak]", pygame.Rect(INT_STOVE_RECT.left - 10, INT_STOVE_RECT.bottom + 2, INT_STOVE_RECT.width + 20, 18), COLORS["gold"])

        surface.blit(self.icons["farmer_int"], (int(house_player_pos[0]) - 20, int(house_player_pos[1]) - 52))

    def draw_upgrade_popup(self, surface, player):
        ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        ov.fill(COLORS["overlay"])
        surface.blit(ov, (0, 0))
        pw, ph = 640, 472
        px, py = (SCREEN_WIDTH - pw) // 2, (SCREEN_HEIGHT - ph) // 2
        self._draw_wood_box(surface, pygame.Rect(px, py, pw, ph), COLORS["hud_bg_solid"], COLORS["gold"])
        self._blit_text(surface, self.font_heading, "BENGKEL UPGRADE DESA", (px + 22, py + 12), COLORS["gold"])
        res_txt = f"Kayu:{player.item_inventory.get('kayu', 0)} | Besi:{player.item_inventory.get('besi', 0)} | Emas:{player.item_inventory.get('emas', 0)} | Koin:{player.coins}"
        self._blit_text(surface, self.font_small_bold, res_txt, (px + pw - self.font_small_bold.size(res_txt)[0] - 20, py + 18), COLORS["text_light"])

        buttons = {}
        iy = py + 52
        for i, upg in enumerate(UPGRADES):
            rr = pygame.Rect(px + 18, iy, pw - 36, 68)
            self._draw_wood_box(surface, rr, COLORS["hud_panel"])
            surface.blit(self.icons[f"{upg['icon']}_lg"], (rr.left + 12, rr.top + 18))
            self._blit_text(surface, self.font_body_bold, f"[{i + 1}] {upg['name']}", (rr.left + 54, rr.top + 8), COLORS["text_light"])
            self._blit_text(surface, self.font_small, upg["desc"], (rr.left + 54, rr.top + 28), COLORS["text_muted"])
            parts = []
            if upg.get("wood", 0) > 0:
                parts.append(f"{upg['wood']} Kayu")
            if upg.get("iron", 0) > 0:
                parts.append(f"{upg['iron']} Besi")
            if upg.get("gold_ore", 0) > 0:
                parts.append(f"{upg['gold_ore']} Emas")
            parts.append(f"{upg['coins']} Koin")
            self._blit_text(surface, self.font_small_bold, "Biaya: " + " + ".join(parts), (rr.left + 54, rr.top + 46), COLORS["gold"])
            owned = player.unlocked_upgrades.get(upg["id"], False)
            can = player.can_buy_upgrade(upg)
            btn = pygame.Rect(rr.right - 112, rr.centery - 16, 102, 32)
            self._draw_wood_box(surface, btn, COLORS["hud_active"] if owned else (COLORS["btn_buy"] if can else COLORS["btn_buy_disabled"]))
            self._blit_centered(surface, self.font_small_bold, "TERPASANG" if owned else "Upgrade", btn, COLORS["text_light"])
            buttons[f"upg_{i}"] = btn
            iy += 74

        cr = pygame.Rect(px + pw - 140, py + ph - 40, 120, 28)
        self._draw_wood_box(surface, cr, COLORS["btn_close"])
        self._blit_centered(surface, self.font_small_bold, "Tutup [U / ESC]", cr, COLORS["text_light"])
        buttons["close"] = cr
        self._blit_text(surface, self.font_small, "Tekan 1–5 atau klik Upgrade. [M] Musik On/Off.", (px + 20, py + ph - 32), COLORS["text_muted"])
        return buttons

    def draw_menu(self, surface):
        surface.fill(COLORS["hud_bg_solid"])
        card = pygame.Rect(110, 56, SCREEN_WIDTH - 220, SCREEN_HEIGHT - 112)
        self._draw_wood_box(surface, card, COLORS["hud_panel"], COLORS["gold"])
        surface.blit(self.icons["mascot"], (SCREEN_WIDTH // 2 - 24, 72))
        self._blit_centered(surface, self.font_title, "Kebun Rempah Nusantara", pygame.Rect(card.left, 148, card.width, 44), COLORS["gold"])
        self._blit_centered(surface, self.font_body, "Bertani, Beternak, Hutan Kayu, Kebun Buah, Mancing & Memasak!", pygame.Rect(card.left, 192, card.width, 24), COLORS["text_light"])

        ry = 236
        for line in (
            f"Target Menang : Kumpulkan >= {TARGET_COINS} Koin maksimal di Hari ke-{MAX_DAYS} (bisa Lanjut Bebas!).",
            "Alat [1–7]    : [1] Cangkul [2] Bibit [3] Siram [4] Panen [5] Kapak [6] Pancing [7] Beliung.",
            "Bibit & Buah  : [Q] Jahe [W] Kunyit [E] Kopi | Pohon Buah: [T] Mangga [Y] Pisang.",
            "Fitur Baru    : Masuk Rumah Joglo (TV Cuaca), Tambang Gua, Mesin Artisan, Kucing Oren & Festival!",
            "Aksi Cepat    : [B] Warung  [C] Masak  [U] Upgrade  [P] Misi  [J] Jual  [M] Musik  [N] Tidur.",
        ):
            self._blit_text(surface, self.font_body, line, (card.left + 34, ry), COLORS["text_muted"])
            ry += 32

        pr = pygame.Rect(SCREEN_WIDTH // 2 - 165, 456, 330, 48)
        self._draw_wood_box(surface, pr, COLORS["btn_buy"], COLORS["gold"])
        self._blit_centered(surface, self.font_heading, "Tekan ENTER / SPASI Mulai", pr, COLORS["text_light"])

    def draw_end_screen(self, surface, is_win, current_day, coins):
        ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        ov.fill(COLORS["overlay"])
        surface.blit(ov, (0, 0))
        card = pygame.Rect(190, 140, SCREEN_WIDTH - 380, 360)
        accent = COLORS["stamina_high"] if is_win else COLORS["msg_err"]
        self._draw_wood_box(surface, card, COLORS["hud_bg_solid"], accent)
        self._blit_centered(surface, self.font_title, "SELAMAT! ANDA MENANG!" if is_win else "GAME OVER", pygame.Rect(card.left, 174, card.width, 48), accent)
        msg = f"Target {TARGET_COINS} Koin tercapai pada Hari ke-{current_day}!" if is_win else f"Waktu habis! Koin belum mencapai {TARGET_COINS} pada Hari ke-{MAX_DAYS}."
        self._blit_centered(surface, self.font_body, msg, pygame.Rect(card.left, 236, card.width, 30), COLORS["text_light"])
        self._blit_centered(surface, self.font_heading, f"Total Koin Akhir: {coins} Koin", pygame.Rect(card.left, 280, card.width, 32), COLORS["gold"])
        if is_win:
            cr = pygame.Rect(SCREEN_WIDTH // 2 - 150, 336, 300, 40)
            self._draw_wood_box(surface, cr, COLORS["btn_eat"], COLORS["gold"])
            self._blit_centered(surface, self.font_body_bold, "Tekan [L] Lanjut Main Bebas", cr, COLORS["text_light"])
        rr = pygame.Rect(SCREEN_WIDTH // 2 - 150, 388, 300, 40)
        self._draw_wood_box(surface, rr, COLORS["btn_buy"], COLORS["gold"])
        self._blit_centered(surface, self.font_body_bold, "Tekan [R] untuk Restart", rr, COLORS["text_light"])
        self._blit_centered(surface, self.font_small, "Tekan [ESC] untuk kembali ke Menu Utama", pygame.Rect(card.left, 446, card.width, 24), COLORS["text_muted"])
