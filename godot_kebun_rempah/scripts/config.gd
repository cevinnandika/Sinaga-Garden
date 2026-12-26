extends Node
## config.gd (Autoload: Config)
## Konstanta dunia desa lengkap (1632x1056): Kebun Rempah, Hutan Kayu,
## Peternakan, Kebun Pohon Buah, Sungai Mancing, Sumur, & Dapur Masak Nusantara.

const SCREEN_WIDTH: int = 960
const SCREEN_HEIGHT: int = 640
const GAME_TITLE: String = "Kebun Rempah Nusantara"

# --- Dunia Desa Luas (34x22 tile @ 48px = 1632x1056) ---
const WORLD_WIDTH: int = 1632
const WORLD_HEIGHT: int = 1056
const TILE_SIZE: int = 48

# --- Grid Kebun Rempah (10x8 tile di jantung desa) ---
const GRID_COLS: int = 10
const GRID_ROWS: int = 8
const GRID_OFFSET_X: int = 456 # 456..936
const GRID_OFFSET_Y: int = 292 # 292..676

# --- Bangunan & Stasiun Desa (Utara Kebun) ---
const HOUSE_RECT: Rect2 = Rect2(390, 118, 184, 92)    # Rumah Joglo [N]
const STOVE_RECT: Rect2 = Rect2(586, 152, 68, 58)     # Tungku Dapur [C]
const WELL_RECT: Rect2 = Rect2(674, 146, 68, 68)      # Sumur Desa [Air]
const BIN_RECT: Rect2 = Rect2(760, 142, 144, 72)      # Shipping Bin [J]
const SHOP_RECT: Rect2 = Rect2(920, 126, 168, 84)     # Warung Bibit [B]
const QUEST_BOARD_RECT: Rect2 = Rect2(1018, 214, 46, 46) # Papan Misi Desa [P]
const BARN_RECT: Rect2 = Rect2(148, 566, 168, 92)     # Kandang Ternak (Barat Bawah)
const TROUGH_RECT: Rect2 = Rect2(92, 672, 80, 38)     # Palung Pakan Jerami (Harvest Moon)
const CAVE_RECT: Rect2 = Rect2(142, 26, 120, 86)      # Gua Tambang Nusantara (Utara Hutan)

# --- Interior Rumah Joglo (Koordinat Layar 960x640) ---
const INT_ROOM_RECT: Rect2 = Rect2(200, 110, 560, 400)
const INT_BED_RECT: Rect2 = Rect2(240, 162, 108, 84)
const INT_TV_RECT: Rect2 = Rect2(438, 144, 84, 84)
const INT_STOVE_RECT: Rect2 = Rect2(640, 152, 80, 68)
const INT_RUG_RECT: Rect2 = Rect2(408, 286, 144, 96)
const INT_EXIT_RECT: Rect2 = Rect2(432, 468, 96, 42)

const HOUSE_COLLIDER: Rect2 = Rect2(398, 162, 168, 44)
const STOVE_COLLIDER: Rect2 = Rect2(592, 174, 56, 34)
const WELL_COLLIDER: Rect2 = Rect2(682, 172, 52, 38)
const BIN_COLLIDER: Rect2 = Rect2(768, 174, 128, 36)
const SHOP_COLLIDER: Rect2 = Rect2(928, 166, 152, 40)
const BARN_COLLIDER: Rect2 = Rect2(156, 608, 152, 46)

# --- Area Kandang Ternak (pagar terbuka di timur) ---
const PASTURE_RECT: Rect2 = Rect2(76, 662, 320, 276)

# --- Sungai Desa & Jembatan Kayu (sebelah timur kebun) ---
const RIVER_X_START: int = 1080
const RIVER_X_END: int = 1224
const BRIDGE_Y_START: int = 436
const BRIDGE_Y_END: int = 532

# --- State Permainan ---
const STATE_MENU: String = "MENU"
const STATE_PLAYING: String = "PLAYING"
const STATE_WIN: String = "WIN"
const STATE_GAMEOVER: String = "GAMEOVER"

# --- ID Alat (1-6) ---
const TOOL_HOE: int = 1
const TOOL_SEED: int = 2
const TOOL_WATER: int = 3
const TOOL_HAND: int = 4
const TOOL_AXE: int = 5
const TOOL_ROD: int = 6
const TOOL_PICKAXE: int = 7

const TOOLS_ORDER: Array[int] = [TOOL_HOE, TOOL_SEED, TOOL_WATER, TOOL_HAND, TOOL_AXE, TOOL_ROD, TOOL_PICKAXE]

const TOOLS_INFO: Dictionary = {
	TOOL_HOE: {"name": "Cangkul", "key": "1", "icon": "icon_hoe"},
	TOOL_SEED: {"name": "Bibit", "key": "2", "icon": "icon_seed"},
	TOOL_WATER: {"name": "Siram", "key": "3", "icon": "icon_water"},
	TOOL_HAND: {"name": "Panen", "key": "4", "icon": "icon_hand"},
	TOOL_AXE: {"name": "Kapak", "key": "5", "icon": "icon_axe"},
	TOOL_ROD: {"name": "Pancing", "key": "6", "icon": "icon_rod"},
	TOOL_PICKAXE: {"name": "Beliung", "key": "7", "icon": "icon_pickaxe"},
}

# --- Aturan & Keseimbangan ---
const START_COINS: int = 100
const TARGET_COINS: int = 1000
const MAX_DAYS: int = 7
const DAYS_PER_MONTH: int = 10
const MONTH_NAMES: Array[String] = ["Musim Tanam", "Musim Buah", "Musim Hujan", "Panen Raya"]

const PLAYER_SPEED: float = 215.0
const PLAYER_SIZE: float = 24.0
const MAX_STAMINA: int = 100
const MAX_WATER: int = 12
const STAMINA_COST_TILL: int = 4
const STAMINA_COST_PLANT: int = 2
const STAMINA_COST_WATER: int = 3
const STAMINA_COST_CHOP: int = 5
const STAMINA_COST_FISH: int = 4
const STAMINA_COST_MINE: int = 5

# --- Basis Data Tanaman Rempah (CropDB untuk Kebun 10x8) ---
const CROP_ORDER: Array[String] = ["jahe", "kunyit", "kopi"]
const TREE_SEED_ORDER: Array[String] = ["mangga_tree", "pisang_tree"]
const ALL_SEED_ORDER: Array[String] = ["jahe", "kunyit", "kopi", "mangga_tree", "pisang_tree"]

const CropDB: Dictionary = {
	"jahe": {
		"name": "Jahe", "seed_price": 20, "sell_price": 50, "max_stage": 2,
		"icon": "icon_jahe", "color": Color8(240, 216, 140), "desc": "Cepat panen", "key": "Q",
	},
	"kunyit": {
		"name": "Kunyit", "seed_price": 40, "sell_price": 100, "max_stage": 3,
		"icon": "icon_kunyit", "color": Color8(255, 176, 40), "desc": "Seimbang", "key": "W",
	},
	"kopi": {
		"name": "Kopi", "seed_price": 70, "sell_price": 180, "max_stage": 4,
		"icon": "icon_kopi", "color": Color8(224, 50, 50), "desc": "Untung besar", "key": "E",
	},
}

const TreeSeedDB: Dictionary = {
	"mangga_tree": {
		"name": "P.Mangga", "full_name": "Bibit Pohon Mangga", "seed_price": 60,
		"fruit_id": "mangga", "grow_days": 4, "regrow_days": 3, "icon": "icon_mango", "desc": "Dewasa 4 hr · Panen tiap 3 hr", "key": "T",
	},
	"pisang_tree": {
		"name": "P.Pisang", "full_name": "Bibit Pohon Pisang", "seed_price": 50,
		"fruit_id": "pisang", "grow_days": 3, "regrow_days": 2, "icon": "icon_banana", "desc": "Dewasa 3 hr · Panen tiap 2 hr", "key": "Y",
	},
}

const START_SEEDS: Dictionary = {
	"jahe": 3,
	"kunyit": 0,
	"kopi": 0,
	"mangga_tree": 1,
	"pisang_tree": 0,
}

# --- Harga Beli Hewan Ternak (Harvest Moon) ---
const ANIMAL_SHOP_ORDER: Array[String] = ["chicken", "cow"]
const AnimalShopDB: Dictionary = {
	"chicken": {
		"name": "Ayam Kampung", "price": 120, "max_count": 6,
		"icon": "chicken_0", "desc": "Bertelur di tanah tiap pagi",
	},
	"cow": {
		"name": "Sapi Desa", "price": 220, "max_count": 4,
		"icon": "cow_0", "desc": "Bisa diperah Susu tiap pagi",
	},
}

# --- Semua Item Hasil Panen / Ternak / Hutan / Buah / Ikan / Masakan ---
const ITEM_ORDER: Array[String] = [
	"jahe", "kunyit", "kopi",
	"telur", "susu", "kayu",
	"mangga", "pisang", "ikan", "arwana",
	"batu", "besi", "emas", "akik",
	"kopi_bubuk", "jamu_botol", "keju",
	"wedang", "kopi_susu", "telur_rempah", "ikan_bakar",
]

const ItemDB: Dictionary = {
	"jahe": {"name": "Jahe", "sell_price": 50, "icon": "icon_jahe", "color": Color8(240, 216, 140)},
	"kunyit": {"name": "Kunyit", "sell_price": 100, "icon": "icon_kunyit", "color": Color8(255, 176, 40)},
	"kopi": {"name": "Kopi", "sell_price": 180, "icon": "icon_kopi", "color": Color8(224, 50, 50)},
	"telur": {"name": "Telur", "sell_price": 60, "icon": "icon_egg", "color": Color8(248, 234, 210)},
	"susu": {"name": "Susu", "sell_price": 90, "icon": "icon_milk", "color": Color8(220, 240, 255)},
	"kayu": {"name": "Kayu", "sell_price": 35, "icon": "icon_wood", "color": Color8(186, 128, 74)},
	"mangga": {"name": "Mangga", "sell_price": 85, "icon": "icon_mango", "color": Color8(255, 184, 48)},
	"pisang": {"name": "Pisang", "sell_price": 65, "icon": "icon_banana", "color": Color8(255, 224, 72)},
	"ikan": {"name": "Ikan", "sell_price": 95, "icon": "icon_fish", "color": Color8(92, 188, 240)},
	"arwana": {"name": "Arwana Emas", "sell_price": 240, "icon": "icon_arwana", "color": Color8(255, 214, 64)},
	"batu": {"name": "Batu Kali", "sell_price": 25, "icon": "icon_stone", "color": Color8(168, 176, 188)},
	"besi": {"name": "Bijih Besi", "sell_price": 75, "icon": "icon_iron", "color": Color8(164, 192, 224)},
	"emas": {"name": "Emas", "sell_price": 190, "icon": "icon_gold", "color": Color8(255, 216, 68)},
	"akik": {"name": "Batu Akik", "sell_price": 350, "icon": "icon_akik", "color": Color8(88, 238, 168)},
	"kopi_bubuk": {"name": "Kopi Bubuk", "sell_price": 380, "icon": "icon_kopi_bubuk", "color": Color8(184, 114, 68)},
	"jamu_botol": {"name": "Jamu Botol", "sell_price": 175, "icon": "icon_jamu", "color": Color8(255, 196, 68)},
	"keju": {"name": "Keju Desa", "sell_price": 230, "icon": "icon_keju", "color": Color8(255, 224, 88)},
	"wedang": {"name": "Wedang Rempah", "sell_price": 220, "icon": "icon_dish", "color": Color8(255, 200, 90)},
	"kopi_susu": {"name": "Kopi Susu", "sell_price": 320, "icon": "icon_dish", "color": Color8(216, 168, 120)},
	"telur_rempah": {"name": "Telur Rempah", "sell_price": 180, "icon": "icon_dish", "color": Color8(255, 220, 110)},
	"ikan_bakar": {"name": "Ikan Bakar", "sell_price": 280, "icon": "icon_dish", "color": Color8(245, 130, 72)},
}

# --- Upgrade Alat, Sprinkler, & Kandang (Memakai Kayu, Besi/Emas, & Koin) [U] ---
const UPGRADES: Array = [
	{
		"id": "hoe_iron", "name": "Cangkul Besi (3 Petak)", "wood": 5, "iron": 0, "gold_ore": 0, "coins": 120,
		"icon": "icon_hoe", "desc": "Sekali cangkul langsung garap 3 petak segaris!",
	},
	{
		"id": "water_iron", "name": "Gembor Besi (24 Air & 3 Petak)", "wood": 5, "iron": 0, "gold_ore": 0, "coins": 140,
		"icon": "icon_water", "desc": "Kapasitas 24 air & siram 3 petak sekaligus!",
	},
	{
		"id": "barn_large", "name": "Kandang Luas + Pakan Otomatis", "wood": 8, "iron": 0, "gold_ore": 0, "coins": 200,
		"icon": "animal_barn", "desc": "Maks 8 Ayam & 6 Sapi + Palung otomatis terisi tiap pagi!",
	},
	{
		"id": "sprinkler_set", "name": "Sprinkler Bambu (2 Unit)", "wood": 6, "iron": 2, "gold_ore": 0, "coins": 150,
		"icon": "sprinkler", "desc": "Pasang 2 sprinkler yang otomatis menyiram 18 petak tiap pagi!",
	},
	{
		"id": "gold_tools", "name": "Alat Emas (Area 3x3!)", "wood": 0, "iron": 0, "gold_ore": 2, "coins": 260,
		"icon": "icon_gold", "desc": "Cangkul & Gembor Emas garap 9 petak (3x3) sekaligus!",
	},
]

# --- Pool Misi Harian Desa (Mbok Jamu & Pak Lurah) ---
const DAILY_QUESTS: Array = [
	{"giver": "Mbok Jamu", "item": "telur", "qty": 2, "reward": 180, "desc": "2 Telur"},
	{"giver": "Pak Lurah", "item": "kayu", "qty": 3, "reward": 165, "desc": "3 Kayu"},
	{"giver": "Mbok Jamu", "item": "jahe", "qty": 2, "reward": 170, "desc": "2 Jahe"},
	{"giver": "Warung Desa", "item": "mangga", "qty": 2, "reward": 240, "desc": "2 Mangga"},
	{"giver": "Pak Lurah", "item": "susu", "qty": 2, "reward": 260, "desc": "2 Susu"},
	{"giver": "Mbok Jamu", "item": "ikan", "qty": 2, "reward": 270, "desc": "2 Ikan"},
]

# --- Resep Dapur Nusantara [C] ---
const RECIPES: Array = [
	{
		"id": "wedang", "name": "Wedang Rempah", "ingredients": {"jahe": 1, "kunyit": 1},
		"stamina": 45, "sell_price": 220, "desc": "1 Jahe + 1 Kunyit",
	},
	{
		"id": "kopi_susu", "name": "Kopi Susu Nusantara", "ingredients": {"kopi": 1, "susu": 1},
		"stamina": 60, "sell_price": 320, "desc": "1 Kopi + 1 Susu",
	},
	{
		"id": "telur_rempah", "name": "Telur Dadar Rempah", "ingredients": {"telur": 1, "jahe": 1},
		"stamina": 40, "sell_price": 180, "desc": "1 Telur + 1 Jahe",
	},
	{
		"id": "ikan_bakar", "name": "Ikan Bakar Rempah", "ingredients": {"ikan": 1, "kunyit": 1},
		"stamina": 70, "sell_price": 280, "desc": "1 Ikan + 1 Kunyit",
	},
]

# --- Palet Warna Kayu Nusantara ---
const COLORS: Dictionary = {
	"highlight": Color8(255, 238, 88),
	"highlight_shadow": Color8(138, 92, 18),
	"ready_star": Color8(255, 245, 120),
	"hud_bg": Color8(68, 42, 24, 240),
	"hud_bg_solid": Color8(64, 38, 22),
	"hud_panel": Color8(96, 62, 36),
	"hud_slot": Color8(122, 82, 50),
	"hud_border": Color8(178, 126, 70),
	"hud_border_dark": Color8(38, 22, 12),
	"hud_active": Color8(74, 128, 62),
	"nameplate_bg": Color8(48, 28, 16, 220),
	"text_light": Color8(255, 246, 224),
	"text_muted": Color8(226, 202, 168),
	"gold": Color8(255, 214, 64),
	"water_blue": Color8(88, 188, 242),
	"stamina_high": Color8(92, 214, 96),
	"stamina_mid": Color8(248, 192, 54),
	"stamina_low": Color8(232, 74, 68),
	"msg_info": Color8(255, 246, 224),
	"msg_ok": Color8(152, 244, 146),
	"msg_warn": Color8(255, 216, 98),
	"msg_err": Color8(255, 128, 118),
	"overlay": Color8(20, 12, 8, 190),
	"btn_buy": Color8(58, 146, 72),
	"btn_buy_disabled": Color8(102, 84, 68),
	"btn_eat": Color8(206, 134, 44),
	"btn_close": Color8(184, 62, 54),
}
