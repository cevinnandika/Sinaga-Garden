"""
config.py
Konstanta dunia desa Nusantara lengkap (1632x1056): Kebun Rempah, Hutan Kayu,
Peternakan, Kebun Pohon Buah, Sungai Mancing, Sumur Air, & Dapur Masak Nusantara.
"""

import os
import pygame

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
GAME_TITLE = "Kebun Rempah Nusantara"
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# --- Dunia Desa Luas (34x22 tile @ 48px = 1632x1056) ---
WORLD_WIDTH = 1632
WORLD_HEIGHT = 1056
TILE_SIZE = 48

# --- Grid Kebun Rempah 10x8 ---
GRID_COLS = 10
GRID_ROWS = 8
GRID_OFFSET_X = 456
GRID_OFFSET_Y = 292

# --- Bangunan & Stasiun Desa ---
HOUSE_RECT = pygame.Rect(390, 118, 184, 92)
STOVE_RECT = pygame.Rect(586, 152, 68, 58)
WELL_RECT = pygame.Rect(674, 146, 68, 68)
BIN_RECT = pygame.Rect(760, 142, 144, 72)
SHOP_RECT = pygame.Rect(920, 126, 168, 84)
QUEST_BOARD_RECT = pygame.Rect(1018, 214, 46, 46)
BARN_RECT = pygame.Rect(148, 566, 168, 92)
TROUGH_RECT = pygame.Rect(92, 672, 80, 38)
CAVE_RECT = pygame.Rect(142, 26, 120, 86)

# --- Interior Rumah Joglo (Koordinat Layar 960x640) ---
INT_ROOM_RECT = pygame.Rect(200, 110, 560, 400)
INT_BED_RECT = pygame.Rect(240, 162, 108, 84)
INT_TV_RECT = pygame.Rect(438, 144, 84, 84)
INT_STOVE_RECT = pygame.Rect(640, 152, 80, 68)
INT_RUG_RECT = pygame.Rect(408, 286, 144, 96)
INT_EXIT_RECT = pygame.Rect(432, 468, 96, 42)

HOUSE_COLLIDER = pygame.Rect(398, 162, 168, 44)
STOVE_COLLIDER = pygame.Rect(592, 174, 56, 34)
WELL_COLLIDER = pygame.Rect(682, 172, 52, 38)
BIN_COLLIDER = pygame.Rect(768, 174, 128, 36)
SHOP_COLLIDER = pygame.Rect(928, 166, 152, 40)
BARN_COLLIDER = pygame.Rect(156, 608, 152, 46)

PASTURE_RECT = pygame.Rect(76, 662, 320, 276)

RIVER_X_START = 1080
RIVER_X_END = 1224
BRIDGE_Y_START = 436
BRIDGE_Y_END = 532

STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
STATE_WIN = "WIN"
STATE_GAMEOVER = "GAMEOVER"

TOOL_HOE = 1
TOOL_SEED = 2
TOOL_WATER = 3
TOOL_HAND = 4
TOOL_AXE = 5
TOOL_ROD = 6
TOOL_PICKAXE = 7

TOOLS_ORDER = [TOOL_HOE, TOOL_SEED, TOOL_WATER, TOOL_HAND, TOOL_AXE, TOOL_ROD, TOOL_PICKAXE]

TOOLS_INFO = {
    TOOL_HOE: {"name": "Cangkul", "key": "1", "icon": "icon_hoe"},
    TOOL_SEED: {"name": "Bibit", "key": "2", "icon": "icon_seed"},
    TOOL_WATER: {"name": "Siram", "key": "3", "icon": "icon_water"},
    TOOL_HAND: {"name": "Panen", "key": "4", "icon": "icon_hand"},
    TOOL_AXE: {"name": "Kapak", "key": "5", "icon": "icon_axe"},
    TOOL_ROD: {"name": "Pancing", "key": "6", "icon": "icon_rod"},
    TOOL_PICKAXE: {"name": "Beliung", "key": "7", "icon": "icon_pickaxe"},
}

START_COINS = 100
TARGET_COINS = 1000
MAX_DAYS = 7
DAYS_PER_MONTH = 10
MONTH_NAMES = ["Musim Tanam", "Musim Buah", "Musim Hujan", "Panen Raya"]

PLAYER_SPEED = 215
PLAYER_SIZE = 24
MAX_STAMINA = 100
MAX_WATER = 12
STAMINA_COST_TILL = 4
STAMINA_COST_PLANT = 2
STAMINA_COST_WATER = 3
STAMINA_COST_CHOP = 5
STAMINA_COST_FISH = 4
STAMINA_COST_MINE = 5

CROP_ORDER = ["jahe", "kunyit", "kopi"]
TREE_SEED_ORDER = ["mangga_tree", "pisang_tree"]
ALL_SEED_ORDER = ["jahe", "kunyit", "kopi", "mangga_tree", "pisang_tree"]

CropDB = {
    "jahe": {
        "name": "Jahe", "seed_price": 20, "sell_price": 50, "max_stage": 2,
        "icon": "icon_jahe", "color": (240, 216, 140), "desc": "Cepat panen", "key": "Q",
    },
    "kunyit": {
        "name": "Kunyit", "seed_price": 40, "sell_price": 100, "max_stage": 3,
        "icon": "icon_kunyit", "color": (255, 176, 40), "desc": "Seimbang", "key": "W",
    },
    "kopi": {
        "name": "Kopi", "seed_price": 70, "sell_price": 180, "max_stage": 4,
        "icon": "icon_kopi", "color": (224, 50, 50), "desc": "Untung besar", "key": "E",
    },
}

TreeSeedDB = {
    "mangga_tree": {
        "name": "P.Mangga", "full_name": "Bibit Pohon Mangga", "seed_price": 60,
        "fruit_id": "mangga", "grow_days": 4, "regrow_days": 3, "icon": "icon_mango", "desc": "Dewasa 4 hr · Panen tiap 3 hr", "key": "T",
    },
    "pisang_tree": {
        "name": "P.Pisang", "full_name": "Bibit Pohon Pisang", "seed_price": 50,
        "fruit_id": "pisang", "grow_days": 3, "regrow_days": 2, "icon": "icon_banana", "desc": "Dewasa 3 hr · Panen tiap 2 hr", "key": "Y",
    },
}

START_SEEDS = {
    "jahe": 3, "kunyit": 0, "kopi": 0, "mangga_tree": 1, "pisang_tree": 0,
}

ANIMAL_SHOP_ORDER = ["chicken", "cow"]
AnimalShopDB = {
    "chicken": {"name": "Ayam Kampung", "price": 120, "max_count": 6, "icon": "chicken_0", "desc": "Bertelur di tanah tiap pagi"},
    "cow": {"name": "Sapi Desa", "price": 220, "max_count": 4, "icon": "cow_0", "desc": "Bisa diperah Susu tiap pagi"},
}

ITEM_ORDER = [
    "jahe", "kunyit", "kopi",
    "telur", "susu", "kayu",
    "mangga", "pisang", "ikan", "arwana",
    "batu", "besi", "emas", "akik",
    "kopi_bubuk", "jamu_botol", "keju",
    "wedang", "kopi_susu", "telur_rempah", "ikan_bakar",
]

ItemDB = {
    "jahe": {"name": "Jahe", "sell_price": 50, "icon": "icon_jahe", "color": (240, 216, 140)},
    "kunyit": {"name": "Kunyit", "sell_price": 100, "icon": "icon_kunyit", "color": (255, 176, 40)},
    "kopi": {"name": "Kopi", "sell_price": 180, "icon": "icon_kopi", "color": (224, 50, 50)},
    "telur": {"name": "Telur", "sell_price": 60, "icon": "icon_egg", "color": (248, 234, 210)},
    "susu": {"name": "Susu", "sell_price": 90, "icon": "icon_milk", "color": (220, 240, 255)},
    "kayu": {"name": "Kayu", "sell_price": 35, "icon": "icon_wood", "color": (186, 128, 74)},
    "mangga": {"name": "Mangga", "sell_price": 85, "icon": "icon_mango", "color": (255, 184, 48)},
    "pisang": {"name": "Pisang", "sell_price": 65, "icon": "icon_banana", "color": (255, 224, 72)},
    "ikan": {"name": "Ikan", "sell_price": 95, "icon": "icon_fish", "color": (92, 188, 240)},
    "arwana": {"name": "Arwana Emas", "sell_price": 240, "icon": "icon_arwana", "color": (255, 214, 64)},
    "batu": {"name": "Batu Kali", "sell_price": 25, "icon": "icon_stone", "color": (168, 176, 188)},
    "besi": {"name": "Bijih Besi", "sell_price": 75, "icon": "icon_iron", "color": (164, 192, 224)},
    "emas": {"name": "Emas", "sell_price": 190, "icon": "icon_gold", "color": (255, 216, 68)},
    "akik": {"name": "Batu Akik", "sell_price": 350, "icon": "icon_akik", "color": (88, 238, 168)},
    "kopi_bubuk": {"name": "Kopi Bubuk", "sell_price": 380, "icon": "icon_kopi_bubuk", "color": (184, 114, 68)},
    "jamu_botol": {"name": "Jamu Botol", "sell_price": 175, "icon": "icon_jamu", "color": (255, 196, 68)},
    "keju": {"name": "Keju Desa", "sell_price": 230, "icon": "icon_keju", "color": (255, 224, 88)},
    "wedang": {"name": "Wedang Rempah", "sell_price": 220, "icon": "icon_dish", "color": (255, 200, 90)},
    "kopi_susu": {"name": "Kopi Susu", "sell_price": 320, "icon": "icon_dish", "color": (216, 168, 120)},
    "telur_rempah": {"name": "Telur Rempah", "sell_price": 180, "icon": "icon_dish", "color": (255, 220, 110)},
    "ikan_bakar": {"name": "Ikan Bakar", "sell_price": 280, "icon": "icon_dish", "color": (245, 130, 72)},
}

UPGRADES = [
    {"id": "hoe_iron", "name": "Cangkul Besi (3 Petak)", "wood": 5, "iron": 0, "gold_ore": 0, "coins": 120, "icon": "icon_hoe", "desc": "Sekali cangkul langsung garap 3 petak segaris!"},
    {"id": "water_iron", "name": "Gembor Besi (24 Air & 3 Petak)", "wood": 5, "iron": 0, "gold_ore": 0, "coins": 140, "icon": "icon_water", "desc": "Kapasitas 24 air & siram 3 petak sekaligus!"},
    {"id": "barn_large", "name": "Kandang Luas + Pakan Otomatis", "wood": 8, "iron": 0, "gold_ore": 0, "coins": 200, "icon": "animal_barn", "desc": "Maks 8 Ayam & 6 Sapi + Palung otomatis terisi tiap pagi!"},
    {"id": "sprinkler_set", "name": "Sprinkler Bambu (2 Unit)", "wood": 6, "iron": 2, "gold_ore": 0, "coins": 150, "icon": "sprinkler", "desc": "Pasang 2 sprinkler yang otomatis menyiram 18 petak tiap pagi!"},
    {"id": "gold_tools", "name": "Alat Emas (Area 3x3!)", "wood": 0, "iron": 0, "gold_ore": 2, "coins": 260, "icon": "icon_gold", "desc": "Cangkul & Gembor Emas garap 9 petak (3x3) sekaligus!"},
]

DAILY_QUESTS = [
    {"giver": "Mbok Jamu", "item": "telur", "qty": 2, "reward": 180, "desc": "2 Telur"},
    {"giver": "Pak Lurah", "item": "kayu", "qty": 3, "reward": 165, "desc": "3 Kayu"},
    {"giver": "Mbok Jamu", "item": "jahe", "qty": 2, "reward": 170, "desc": "2 Jahe"},
    {"giver": "Warung Desa", "item": "mangga", "qty": 2, "reward": 240, "desc": "2 Mangga"},
    {"giver": "Pak Lurah", "item": "susu", "qty": 2, "reward": 260, "desc": "2 Susu"},
    {"giver": "Mbok Jamu", "item": "ikan", "qty": 2, "reward": 270, "desc": "2 Ikan"},
]

RECIPES = [
    {"id": "wedang", "name": "Wedang Rempah", "ingredients": {"jahe": 1, "kunyit": 1}, "stamina": 45, "sell_price": 220, "desc": "1 Jahe + 1 Kunyit"},
    {"id": "kopi_susu", "name": "Kopi Susu Nusantara", "ingredients": {"kopi": 1, "susu": 1}, "stamina": 60, "sell_price": 320, "desc": "1 Kopi + 1 Susu"},
    {"id": "telur_rempah", "name": "Telur Dadar Rempah", "ingredients": {"telur": 1, "jahe": 1}, "stamina": 40, "sell_price": 180, "desc": "1 Telur + 1 Jahe"},
    {"id": "ikan_bakar", "name": "Ikan Bakar Rempah", "ingredients": {"ikan": 1, "kunyit": 1}, "stamina": 70, "sell_price": 280, "desc": "1 Ikan + 1 Kunyit"},
]

COLORS = {
    "highlight": (255, 238, 88),
    "highlight_shadow": (138, 92, 18),
    "ready_star": (255, 245, 120),
    "hud_bg": (68, 42, 24, 240),
    "hud_bg_solid": (64, 38, 22),
    "hud_panel": (96, 62, 36),
    "hud_slot": (122, 82, 50),
    "hud_border": (178, 126, 70),
    "hud_border_dark": (38, 22, 12),
    "hud_active": (74, 128, 62),
    "nameplate_bg": (48, 28, 16, 220),
    "text_light": (255, 246, 224),
    "text_muted": (226, 202, 168),
    "gold": (255, 214, 64),
    "water_blue": (88, 188, 242),
    "stamina_high": (92, 214, 96),
    "stamina_mid": (248, 192, 54),
    "stamina_low": (232, 74, 68),
    "msg_info": (255, 246, 224),
    "msg_ok": (152, 244, 146),
    "msg_warn": (255, 216, 98),
    "msg_err": (255, 128, 118),
    "overlay": (20, 12, 8, 190),
    "btn_buy": (58, 146, 72),
    "btn_buy_disabled": (102, 84, 68),
    "btn_eat": (206, 134, 44),
    "btn_close": (184, 62, 54),
}


def load_pixel_sprite(name, target_size=None):
    path = os.path.join(ASSETS_DIR, f"{name}.png")
    img = pygame.image.load(path).convert_alpha()
    if target_size is not None:
        img = pygame.transform.scale(img, target_size)
    return img
