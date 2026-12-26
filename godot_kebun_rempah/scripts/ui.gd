class_name GameUI
extends CanvasLayer
## ui.gd
## HUD full-screen Stardew Valley Nusantara:
## - Kalender, Koin & Bar Air Gembor (Kanan Atas)
## - Ringkasan Inventory Semua Produk (Kiri Atas)
## - Bar Stamina Vertikal + Tombol Cepat [B] [C] [J] [N] (Kanan Bawah)
## - Hotbar 6 Alat (1-6) + Pemilih 5 Bibit (Q/W/E/T/Y) (Tengah Bawah)
## - Popup Warung Bibit [B], Popup Dapur Masak [C], Mini-Game Mancing, Menu/Win/GameOver

const PlayerScript = preload("res://scripts/player.gd")
const WorldSystemsScript = preload("res://scripts/world_systems.gd")
const FarmGridScript = preload("res://scripts/grid.gd")

var _canvas: Control
var _state: String = Config.STATE_MENU
var _player: PlayerScript = null
var _grid: FarmGridScript = null
var _systems: WorldSystemsScript = null
var _current_day: int = 1
var _game_hour: float = 6.0
var _is_raining: bool = false
var _in_house: bool = false
var _house_player_pos: Vector2 = Vector2(480, 420)
var _shop_open: bool = false
var _cook_open: bool = false
var _upgrade_open: bool = false
var _endless_mode: bool = false
var _status_msg: String = ""
var _status_color: Color = Config.COLORS["msg_info"]
var _fade_alpha: float = 0.0

var shop_buttons: Dictionary = {}
var cook_buttons: Dictionary = {}
var upgrade_buttons: Dictionary = {}
var hud_buttons: Dictionary = {}
var _icons: Dictionary = {}


func _ready() -> void:
	_load_icons()
	_canvas = Control.new()
	_canvas.name = "UICanvas"
	_canvas.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_on_canvas_draw)
	add_child(_canvas)


func _load_icons() -> void:
	for n in [
		"icon_hoe", "icon_seed", "icon_water", "icon_hand", "icon_axe", "icon_rod", "icon_pickaxe",
		"icon_coin", "icon_sun", "icon_rain", "icon_moon", "icon_energy", "icon_upgrade",
		"icon_jahe", "icon_kunyit", "icon_kopi",
		"icon_wood", "icon_egg", "icon_milk", "icon_mango", "icon_banana", "icon_fish", "icon_arwana", "icon_dish",
		"icon_stone", "icon_iron", "icon_gold", "icon_akik", "icon_kopi_bubuk", "icon_jamu", "icon_keju",
		"sprinkler", "house_bed", "house_tv", "batik_rug", "kitchen_stove",
		"animal_barn", "chicken_0", "cow_0", "farmer_down_0",
	]:
		_icons[n] = load("res://assets/%s.png" % n)


func refresh(state: String, player: PlayerScript, grid: FarmGridScript, current_day: int, game_hour: float, is_raining: bool, in_house: bool, house_ppos: Vector2, shop_open: bool, cook_open: bool, upgrade_open: bool, endless_mode: bool, status_msg: String, status_color: Color, fade_alpha: float = 0.0) -> void:
	_state = state
	_player = player
	_grid = grid
	_systems = grid.systems if grid != null else null
	_current_day = current_day
	_game_hour = game_hour
	_is_raining = is_raining
	_in_house = in_house
	_house_player_pos = house_ppos
	_shop_open = shop_open
	_cook_open = cook_open
	_upgrade_open = upgrade_open
	_endless_mode = endless_mode
	_status_msg = status_msg
	_status_color = status_color
	_fade_alpha = fade_alpha
	if _canvas != null:
		_canvas.queue_redraw()


func get_button_at(btn_dict: Dictionary, pos: Vector2) -> String:
	for key in btn_dict.keys():
		if btn_dict[key].has_point(pos):
			return str(key)
	return ""


func _draw_wood_box(rect: Rect2, bg: Color, border: Color = Config.COLORS["hud_border"]) -> void:
	_canvas.draw_rect(rect, bg, true)
	_canvas.draw_rect(rect, border, false, 2.0)
	_canvas.draw_rect(Rect2(rect.position - Vector2(1, 1), rect.size + Vector2(2, 2)), Config.COLORS["hud_border_dark"], false, 1.0)


func _draw_text(pos: Vector2, text: String, size: int, color: Color) -> void:
	var font: Font = ThemeDB.fallback_font
	var baseline_y: float = pos.y + font.get_ascent(size)
	_canvas.draw_string(font, Vector2(pos.x + 1, baseline_y + 1), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0, 0, 0, 0.6))
	_canvas.draw_string(font, Vector2(pos.x, baseline_y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _draw_text_centered(rect: Rect2, text: String, size: int, color: Color) -> void:
	var font: Font = ThemeDB.fallback_font
	var tw: float = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var tx: float = rect.position.x + (rect.size.x - tw) * 0.5
	var ty: float = rect.position.y + (rect.size.y + font.get_ascent(size) - font.get_descent(size)) * 0.5
	_canvas.draw_string(font, Vector2(tx + 1, ty + 1), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0, 0, 0, 0.6))
	_canvas.draw_string(font, Vector2(tx, ty), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _on_canvas_draw() -> void:
	shop_buttons.clear()
	cook_buttons.clear()
	upgrade_buttons.clear()
	hud_buttons.clear()

	if _state == Config.STATE_MENU:
		_draw_menu()
		return
	if _player == null:
		return

	if _in_house and _state == Config.STATE_PLAYING:
		_draw_house_interior()

	_draw_stardew_hud()

	if _state == Config.STATE_PLAYING:
		if _systems != null and _systems.fishing_active:
			_draw_fishing_minigame()
		if _shop_open:
			_draw_shop_popup()
		elif _cook_open:
			_draw_cook_popup()
		elif _upgrade_open:
			_draw_upgrade_popup()
	elif _state == Config.STATE_WIN:
		_draw_end_screen(true)
	elif _state == Config.STATE_GAMEOVER:
		_draw_end_screen(false)

	if _fade_alpha > 0.01:
		_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Color(0.05, 0.04, 0.10, _fade_alpha), true)


func _draw_stardew_hud() -> void:
	var stam_ratio: float = float(_player.stamina) / float(_player.max_stamina)

	# 1. POJOK KANAN ATAS: Kalender, Jam Real-Time, Cuaca, Koin, & Air Gembor
	var cal_rect := Rect2(Config.SCREEN_WIDTH - 242, 10, 232, 114)
	_draw_wood_box(cal_rect, Config.COLORS["hud_bg"])
	var w_icon := "icon_rain" if _is_raining else ("icon_moon" if _game_hour >= 18.5 else "icon_sun")
	_canvas.draw_texture_rect(_icons[w_icon], Rect2(cal_rect.position.x + 10, cal_rect.position.y + 8, 22, 22), false)
	var hh: int = int(_game_hour)
	var mm: int = int((_game_hour - float(hh)) * 60.0) / 10 * 10
	var month_num: int = ((_current_day - 1) / Config.DAYS_PER_MONTH) + 1
	var day_in_month: int = ((_current_day - 1) % Config.DAYS_PER_MONTH) + 1
	var day_lbl := "Bln %d Hr %d · %02d:%02d" % [month_num, day_in_month, hh, mm]
	_draw_text(Vector2(cal_rect.position.x + 36, cal_rect.position.y + 9), day_lbl, 13, Config.COLORS["text_light"])
	var weather_lbl := "FESTIVAL!" if (_systems != null and _systems.is_festival_day(_current_day)) else ("Hujan!" if _is_raining else ("Malam" if _game_hour >= 18.5 else ("Sore" if _game_hour >= 15.5 else "Cerah")))
	var w_col: Color = Color8(255, 118, 130) if (_systems != null and _systems.is_festival_day(_current_day)) else (Config.COLORS["water_blue"] if _is_raining else Config.COLORS["gold"])
	_draw_text(Vector2(cal_rect.end.x - 68, cal_rect.position.y + 11), weather_lbl, 11, w_col)

	_canvas.draw_line(Vector2(cal_rect.position.x + 8, cal_rect.position.y + 36), Vector2(cal_rect.end.x - 8, cal_rect.position.y + 36), Config.COLORS["hud_border"], 1.0)
	_canvas.draw_texture_rect(_icons["icon_coin"], Rect2(cal_rect.position.x + 10, cal_rect.position.y + 42, 20, 20), false)
	_draw_text(Vector2(cal_rect.position.x + 36, cal_rect.position.y + 42), "%d / %d Koin" % [_player.coins, Config.TARGET_COINS], 15, Config.COLORS["gold"])
	var coin_ratio: float = minf(1.0, float(_player.coins) / float(Config.TARGET_COINS))
	_canvas.draw_rect(Rect2(cal_rect.position.x + 10, cal_rect.position.y + 67, 212, 7), Config.COLORS["hud_border_dark"], true)
	if coin_ratio > 0.0:
		_canvas.draw_rect(Rect2(cal_rect.position.x + 12, cal_rect.position.y + 69, 208.0 * coin_ratio, 3), Config.COLORS["gold"], true)

	# Bar Air Gembor (isi ulang di Sumur!)
	_canvas.draw_texture_rect(_icons["icon_water"], Rect2(cal_rect.position.x + 10, cal_rect.position.y + 82, 20, 20), false)
	var water_ratio: float = float(_player.water_level) / float(_player.max_water)
	_draw_text(Vector2(cal_rect.position.x + 36, cal_rect.position.y + 81), "Air: %d/%d" % [_player.water_level, _player.max_water], 12, Config.COLORS["water_blue"])
	_canvas.draw_rect(Rect2(cal_rect.position.x + 102, cal_rect.position.y + 86, 120, 10), Config.COLORS["hud_border_dark"], true)
	if water_ratio > 0.0:
		_canvas.draw_rect(Rect2(cal_rect.position.x + 104, cal_rect.position.y + 88, 116.0 * water_ratio, 6), Config.COLORS["water_blue"], true)

	# 2. POJOK KIRI ATAS: Tas Hasil (Tampilkan semua item yang qty > 0 + Total Jual)
	var owned_items: Array = []
	for iid in Config.ITEM_ORDER:
		if _player.item_inventory.get(iid, 0) > 0:
			owned_items.append(iid)
	var box_h: float = 52.0 + maxi(1, mini(owned_items.size(), 6)) * 18.0
	var inv_rect := Rect2(10, 10, 212, box_h)
	_draw_wood_box(inv_rect, Config.COLORS["hud_bg"])
	_draw_text(Vector2(inv_rect.position.x + 10, inv_rect.position.y + 6), "TAS HASIL DESA", 12, Config.COLORS["gold"])
	var iy: float = inv_rect.position.y + 24.0
	if owned_items.is_empty():
		_draw_text(Vector2(inv_rect.position.x + 10, iy), "(Kosong - panen/ternak/mancing)", 11, Config.COLORS["text_muted"])
		iy += 18.0
	else:
		for idx in range(mini(owned_items.size(), 6)):
			var iid: String = owned_items[idx]
			var it: Dictionary = Config.ItemDB[iid]
			var qty: int = _player.item_inventory[iid]
			_canvas.draw_texture_rect(_icons[it["icon"]], Rect2(inv_rect.position.x + 8, iy, 15, 15), false)
			_draw_text(Vector2(inv_rect.position.x + 28, iy), "%s: %d (%dk)" % [it["name"], qty, it["sell_price"]], 11, Config.COLORS["text_light"])
			iy += 18.0
	var sell_mult: float = 1.5 if (_systems != null and _systems.is_festival_day(_current_day)) else 1.0
	var total_val: int = _player.get_total_inventory_value(sell_mult)
	var fest_tag := " (+50%!)" if sell_mult > 1.0 else ""
	_draw_text(Vector2(inv_rect.position.x + 10, inv_rect.end.y - 20), "Total Jual [J]: %d Koin%s" % [total_val, fest_tag], 12, Config.COLORS["stamina_high"] if total_val > 0 else Config.COLORS["text_muted"])

	# 2B. KARTU MISI HARIAN MBOK JAMU (di bawah Tas Hasil)
	if _systems != null and not _systems.active_quest.is_empty():
		var q_rect := Rect2(10, inv_rect.end.y + 8, 212, 54)
		_draw_wood_box(q_rect, Config.COLORS["hud_bg"], Config.COLORS["stamina_high"] if _systems.quest_completed else Config.COLORS["gold"])
		var q: Dictionary = _systems.active_quest
		if _systems.quest_completed:
			_draw_text(Vector2(q_rect.position.x + 10, q_rect.position.y + 8), "MISI HARIAN SELESAI!", 12, Config.COLORS["stamina_high"])
			_draw_text(Vector2(q_rect.position.x + 10, q_rect.position.y + 28), "Tunggu pesanan baru besok.", 11, Config.COLORS["text_muted"])
		else:
			var have: int = _player.item_inventory.get(q["item"], 0)
			_draw_text(Vector2(q_rect.position.x + 10, q_rect.position.y + 6), "MISI [P]: %s" % q["giver"], 11, Config.COLORS["gold"])
			_draw_text(Vector2(q_rect.position.x + 10, q_rect.position.y + 22), "Butuh %s (%d/%d) -> +%dk" % [q["desc"], have, q["qty"], q["reward"]], 11, Config.COLORS["text_light"])
			_draw_text(Vector2(q_rect.position.x + 10, q_rect.position.y + 37), "Serahkan ke Mbok Jamu / Papan!", 10, Config.COLORS["stamina_high"] if have >= int(q["qty"]) else Config.COLORS["text_muted"])
		hud_buttons["quest"] = q_rect

	# 2C. MINIMAP DESA NUSANTARA (Kanan Atas di bawah Kalender)
	_draw_minimap()

	# 3. TENGAH ATAS: Toast Notifikasi
	if _status_msg != "":
		var font: Font = ThemeDB.fallback_font
		var tw: float = font.get_string_size(_status_msg, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
		var bw: float = clampf(tw + 26.0, 220.0, 460.0)
		var toast := Rect2((Config.SCREEN_WIDTH - bw) * 0.5, 12, bw, 26)
		_draw_wood_box(toast, Config.COLORS["hud_bg"])
		_draw_text_centered(toast, _status_msg, 12, _status_color)

	# 4. KANAN BAWAH: Bar Stamina Vertikal + 4 Tombol Cepat ([B], [C], [J], [N])
	var stam_panel := Rect2(Config.SCREEN_WIDTH - 58, Config.SCREEN_HEIGHT - 166, 48, 156)
	_draw_wood_box(stam_panel, Config.COLORS["hud_bg"])
	_canvas.draw_texture_rect(_icons["icon_energy"], Rect2(stam_panel.position.x + 12, stam_panel.position.y + 8, 24, 24), false)
	var bar_bg := Rect2(stam_panel.position.x + 14, stam_panel.position.y + 36, 20, 94)
	_canvas.draw_rect(bar_bg, Config.COLORS["hud_border_dark"], true)
	var stam_col: Color = Config.COLORS["stamina_high"] if stam_ratio > 0.5 else (Config.COLORS["stamina_mid"] if stam_ratio > 0.25 else Config.COLORS["stamina_low"])
	var fill_h: float = 90.0 * stam_ratio
	if fill_h > 0.0:
		_canvas.draw_rect(Rect2(bar_bg.position.x + 2, bar_bg.end.y - 2 - fill_h, 16, fill_h), stam_col, true)
	_draw_text_centered(Rect2(stam_panel.position.x, stam_panel.end.y - 22, stam_panel.size.x, 18), "%d" % _player.stamina, 12, Config.COLORS["text_light"])

	var q_btns := [["shop", "[B] Warung"], ["cook", "[C] Masak"], ["upgrade", "[U] Upgrade"], ["sell", "[J] Jual"], ["sleep", "[N] Tidur"]]
	var qy: float = Config.SCREEN_HEIGHT - 178.0
	for item in q_btns:
		var r := Rect2(Config.SCREEN_WIDTH - 156, qy, 90, 28)
		_draw_wood_box(r, Config.COLORS["hud_panel"])
		_draw_text_centered(r, item[1], 11, Config.COLORS["text_light"])
		hud_buttons[item[0]] = r
		qy += 34.0

	# 5. TENGAH BAWAH: Hotbar 7 Alat (1-7) + 5 Bibit (Q/W/E/T/Y)
	var slot_sz: float = 42.0
	var gap: float = 4.0
	var div_w: float = 10.0
	var total_w: float = 12.0 * slot_sz + 10.0 * gap + div_w + 16.0
	var bar_x: float = 12.0
	var bar_y: float = Config.SCREEN_HEIGHT - 62.0
	_draw_wood_box(Rect2(bar_x, bar_y, total_w, 52.0), Config.COLORS["hud_bg"])

	var sx: float = bar_x + 8.0
	var sy: float = bar_y + 5.0
	for tool_id in Config.TOOLS_ORDER:
		var info: Dictionary = Config.TOOLS_INFO[tool_id]
		var is_act: bool = _player.active_tool == tool_id
		var srect := Rect2(sx, sy, slot_sz, slot_sz)
		_draw_wood_box(srect, Config.COLORS["hud_active"] if is_act else Config.COLORS["hud_slot"], Config.COLORS["highlight"] if is_act else Config.COLORS["hud_border"])
		_canvas.draw_texture_rect(_icons[info["icon"]], Rect2(sx + 8, sy + 6, 26, 26), false)
		_draw_text(Vector2(sx + 3, sy + 1), info["key"], 9, Config.COLORS["gold"])
		_draw_text_centered(Rect2(sx, sy + 30, slot_sz, 12), info["name"], 8, Config.COLORS["text_light"])
		hud_buttons["tool_%d" % tool_id] = srect
		sx += slot_sz + gap

	_canvas.draw_line(Vector2(sx + 2, sy + 4), Vector2(sx + 2, sy + slot_sz - 4), Config.COLORS["hud_border"], 2.0)
	sx += div_w

	for sid in Config.ALL_SEED_ORDER:
		var info := _player.get_seed_info(sid)
		var qty: int = _player.seed_inventory.get(sid, 0)
		var is_sel: bool = _player.selected_seed == sid
		var srect := Rect2(sx, sy, slot_sz, slot_sz)
		var bg: Color = Config.COLORS["hud_active"] if (is_sel and _player.active_tool == Config.TOOL_SEED) else Config.COLORS["hud_slot"]
		_draw_wood_box(srect, bg, Config.COLORS["highlight"] if is_sel else Config.COLORS["hud_border"])
		_canvas.draw_texture_rect(_icons[info["icon"]], Rect2(sx + 8, sy + 6, 26, 26), false)
		_draw_text(Vector2(sx + 3, sy + 1), info["key"], 9, Config.COLORS["gold"])
		_draw_text(Vector2(sx + slot_sz - 18, sy + 29), "x%d" % qty, 9, Config.COLORS["gold"] if qty > 0 else Config.COLORS["text_muted"])
		hud_buttons["seed_%s" % sid] = srect
		sx += slot_sz + gap


func _draw_fishing_minigame() -> void:
	## Overlay bar timing memancing ala Stardew Valley!
	var pw: float = 340.0
	var ph: float = 96.0
	var px: float = (Config.SCREEN_WIDTH - pw) * 0.5
	var py: float = 110.0
	_draw_wood_box(Rect2(px, py, pw, ph), Config.COLORS["hud_bg_solid"], Config.COLORS["water_blue"])
	_draw_text_centered(Rect2(px, py + 8, pw, 22), "MEMANCING! Tekan [SPASI] di Zona Hijau!", 14, Config.COLORS["gold"])

	var bar := Rect2(px + 24, py + 42, pw - 48, 24)
	_canvas.draw_rect(bar, Color8(26, 48, 72), true)
	# Zona hijau tangkap ikan
	var zx: float = bar.position.x + bar.size.x * _systems.fish_zone_start
	var zw: float = bar.size.x * (_systems.fish_zone_end - _systems.fish_zone_start)
	_canvas.draw_rect(Rect2(zx, bar.position.y + 2, zw, bar.size.y - 4), Config.COLORS["stamina_high"], true)
	# Kursor ikan berenang di bar mini-game!
	var cx: float = bar.position.x + bar.size.x * _systems.fish_cursor
	var fish_icon_key := "icon_arwana" if _is_raining else "icon_fish"
	_canvas.draw_rect(Rect2(cx - 2, bar.position.y - 3, 4, bar.size.y + 6), Config.COLORS["gold"], true)
	_canvas.draw_texture_rect(_icons[fish_icon_key], Rect2(cx - 14, bar.position.y - 4, 28, 28), false)
	_canvas.draw_rect(bar, Config.COLORS["hud_border"], false, 2.0)
	_draw_text_centered(Rect2(px, py + 72, pw, 18), "Tekan [ESC] untuk batal", 11, Config.COLORS["text_muted"])


func _draw_shop_popup() -> void:
	## Warung Desa 2 kolom: Kiri = Bibit Rempah & Pohon Buah [1-5], Kanan = Beli Ternak Ayam & Sapi [6-7].
	_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Config.COLORS["overlay"], true)
	var pw: float = 820.0
	var ph: float = 456.0
	var px: float = (Config.SCREEN_WIDTH - pw) * 0.5
	var py: float = (Config.SCREEN_HEIGHT - ph) * 0.5
	_draw_wood_box(Rect2(px, py, pw, ph), Config.COLORS["hud_bg_solid"], Config.COLORS["gold"])

	_draw_text(Vector2(px + 22, py + 14), "WARUNG DESA — BIBIT & TERNAK", 20, Config.COLORS["gold"])
	var coin_lbl := "Koin Anda: %d" % _player.coins
	var cw: float = ThemeDB.fallback_font.get_string_size(coin_lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	_draw_text(Vector2(px + pw - cw - 24, py + 18), coin_lbl, 16, Config.COLORS["text_light"])

	# Kolom Kiri: 5 Bibit (1-5)
	var left_w: float = 472.0
	var item_y: float = py + 56.0
	for i in range(Config.ALL_SEED_ORDER.size()):
		var sid: String = Config.ALL_SEED_ORDER[i]
		var info := _player.get_seed_info(sid)
		var row_rect := Rect2(px + 18, item_y, left_w, 62)
		_draw_wood_box(row_rect, Config.COLORS["hud_panel"])
		_canvas.draw_texture_rect(_icons[info["icon"]], Rect2(row_rect.position.x + 10, row_rect.position.y + 15, 32, 32), false)
		var title := "[%d] %s" % [i + 1, info.get("full_name", info["name"])]
		var sub := ""
		if Config.CropDB.has(sid):
			sub = "Kebun | %d hr | Jual %dk | Stok: %d" % [info["max_stage"], info["sell_price"], _player.seed_inventory.get(sid, 0)]
		else:
			var fid: String = info["fruit_id"]
			sub = "Kebun Buah | Dewasa %d hr · Panen tiap %d hr | Stok: %d" % [info["grow_days"], info["regrow_days"], _player.seed_inventory.get(sid, 0)]
		_draw_text(Vector2(row_rect.position.x + 50, row_rect.position.y + 10), title, 14, Config.COLORS["text_light"])
		_draw_text(Vector2(row_rect.position.x + 50, row_rect.position.y + 34), sub, 11, Config.COLORS["text_muted"])

		var can_buy: bool = _player.coins >= info["seed_price"]
		var btn_rect := Rect2(row_rect.end.x - 104, row_rect.get_center().y - 16, 94, 32)
		_draw_wood_box(btn_rect, Config.COLORS["btn_buy"] if can_buy else Config.COLORS["btn_buy_disabled"])
		_draw_text_centered(btn_rect, "Beli %dk" % info["seed_price"], 12, Config.COLORS["text_light"])
		shop_buttons[sid] = btn_rect
		item_y += 69.0

	# Kolom Kanan: Beli Ternak Harvest Moon (6 = Ayam, 7 = Sapi)
	var rx: float = px + left_w + 32.0
	var rw: float = pw - left_w - 50.0
	_draw_text(Vector2(rx, py + 56), "BELI HEWAN TERNAK", 14, Config.COLORS["gold"])
	var ay: float = py + 82.0
	for i in range(Config.ANIMAL_SHOP_ORDER.size()):
		var kind: String = Config.ANIMAL_SHOP_ORDER[i]
		var ainfo: Dictionary = Config.AnimalShopDB[kind]
		var cur_cnt: int = _systems.count_animals(kind) if _systems != null else 0
		var max_cnt: int = _systems.get_animal_cap(kind) if _systems != null else int(ainfo["max_count"])
		var box := Rect2(rx, ay, rw, 132)
		_draw_wood_box(box, Config.COLORS["hud_panel"])
		var icon_sz := Vector2(36, 36) if kind == "chicken" else Vector2(48, 40)
		_canvas.draw_texture_rect(_icons[ainfo["icon"]], Rect2(box.position.x + 12, box.position.y + 14, icon_sz.x, icon_sz.y), false)
		_draw_text(Vector2(box.position.x + 68, box.position.y + 14), "[%d] %s" % [6 + i, ainfo["name"]], 15, Config.COLORS["text_light"])
		_draw_text(Vector2(box.position.x + 68, box.position.y + 38), "Kandang: %d / %d" % [cur_cnt, max_cnt], 12, Config.COLORS["gold"])
		_draw_text(Vector2(box.position.x + 12, box.position.y + 64), ainfo["desc"], 11, Config.COLORS["text_muted"])

		var can_a: bool = _player.coins >= int(ainfo["price"]) and cur_cnt < max_cnt
		var abtn := Rect2(box.position.x + 12, box.end.y - 40, box.size.x - 24, 30)
		_draw_wood_box(abtn, Config.COLORS["btn_buy"] if can_a else Config.COLORS["btn_buy_disabled"])
		_draw_text_centered(abtn, "Beli %d Koin" % ainfo["price"], 13, Config.COLORS["text_light"])
		shop_buttons["animal_%s" % kind] = abtn
		ay += 146.0

	var close_rect := Rect2(px + pw - 140, py + ph - 42, 120, 28)
	_draw_wood_box(close_rect, Config.COLORS["btn_close"])
	_draw_text_centered(close_rect, "Tutup [B / ESC]", 12, Config.COLORS["text_light"])
	shop_buttons["close"] = close_rect
	_draw_text(Vector2(px + 20, py + ph - 34), "Tekan 1–5 beli bibit, 6–7 beli Ayam/Sapi, atau klik tombol.", 12, Config.COLORS["text_muted"])


func _draw_cook_popup() -> void:
	## Popup Dapur Nusantara [C]: olah bahan jadi masakan untuk dimakan (+Stamina) atau dijual!
	_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Config.COLORS["overlay"], true)
	var pw: float = 590.0
	var ph: float = 400.0
	var px: float = (Config.SCREEN_WIDTH - pw) * 0.5
	var py: float = (Config.SCREEN_HEIGHT - ph) * 0.5
	_draw_wood_box(Rect2(px, py, pw, ph), Config.COLORS["hud_bg_solid"], Config.COLORS["gold"])

	_draw_text(Vector2(px + 24, py + 14), "DAPUR MASAK NUSANTARA", 20, Config.COLORS["gold"])
	_draw_text(Vector2(px + pw - 160, py + 18), "Stamina: %d/%d" % [_player.stamina, _player.max_stamina], 15, Config.COLORS["stamina_high"])

	var item_y: float = py + 58.0
	for i in range(Config.RECIPES.size()):
		var rec: Dictionary = Config.RECIPES[i]
		var row_rect := Rect2(px + 20, item_y, pw - 40, 68)
		_draw_wood_box(row_rect, Config.COLORS["hud_panel"])
		var rec_icon := "icon_fish" if rec["id"] == "ikan_bakar" else ("icon_egg" if rec["id"] == "telur_rempah" else ("icon_kopi" if rec["id"] == "kopi_susu" else "icon_dish"))
		_canvas.draw_texture_rect(_icons[rec_icon], Rect2(row_rect.position.x + 12, row_rect.position.y + 18, 32, 32), false)
		_draw_text(Vector2(row_rect.position.x + 54, row_rect.position.y + 10), "[%d] %s" % [i + 1, rec["name"]], 15, Config.COLORS["text_light"])
		_draw_text(Vector2(row_rect.position.x + 54, row_rect.position.y + 34), "Bahan: %s | +%d Stamina | Jual: %dk" % [rec["desc"], rec["stamina"], rec["sell_price"]], 12, Config.COLORS["text_muted"])

		var ok: bool = _player.can_cook(rec)
		var eat_btn := Rect2(row_rect.end.x - 214, row_rect.get_center().y - 16, 98, 32)
		var pack_btn := Rect2(row_rect.end.x - 108, row_rect.get_center().y - 16, 96, 32)
		_draw_wood_box(eat_btn, Config.COLORS["btn_eat"] if ok else Config.COLORS["btn_buy_disabled"])
		_draw_wood_box(pack_btn, Config.COLORS["btn_buy"] if ok else Config.COLORS["btn_buy_disabled"])
		_draw_text_centered(eat_btn, "Makan +%d" % rec["stamina"], 12, Config.COLORS["text_light"])
		_draw_text_centered(pack_btn, "Simpan %dk" % rec["sell_price"], 12, Config.COLORS["text_light"])
		cook_buttons["eat_%d" % i] = eat_btn
		cook_buttons["pack_%d" % i] = pack_btn
		item_y += 75.0

	var close_rect := Rect2(px + pw - 140, py + ph - 42, 120, 28)
	_draw_wood_box(close_rect, Config.COLORS["btn_close"])
	_draw_text_centered(close_rect, "Tutup [C / ESC]", 12, Config.COLORS["text_light"])
	cook_buttons["close"] = close_rect
	_draw_text(Vector2(px + 22, py + ph - 34), "Tekan 1–4 untuk Masak & Makan, atau klik Simpan untuk dijual.", 12, Config.COLORS["text_muted"])


func _draw_minimap() -> void:
	## Minimap desa kompak (140x90) menampilkan Hutan, Kandang, Kebun, Sungai, Kebun Buah, NPC, & Petani.
	var mm := Rect2(Config.SCREEN_WIDTH - 150, 132, 140, 90)
	_draw_wood_box(mm, Color8(72, 122, 54))
	var sx: float = mm.size.x / float(Config.WORLD_WIDTH)
	var sy: float = mm.size.y / float(Config.WORLD_HEIGHT)

	# Hutan (hijau tua), Peternakan (hijau muda), Sungai (biru), Jembatan (coklat)
	_canvas.draw_rect(Rect2(mm.position.x + 60 * sx, mm.position.y + 120 * sy, 320 * sx, 380 * sy), Color8(36, 86, 38), true)
	_canvas.draw_rect(Rect2(mm.position.x + Config.PASTURE_RECT.position.x * sx, mm.position.y + Config.PASTURE_RECT.position.y * sy, Config.PASTURE_RECT.size.x * sx, Config.PASTURE_RECT.size.y * sy), Color8(136, 178, 86), true)
	_canvas.draw_rect(Rect2(mm.position.x + Config.RIVER_X_START * sx, mm.position.y, (Config.RIVER_X_END - Config.RIVER_X_START) * sx, mm.size.y), Color8(46, 136, 192), true)
	_canvas.draw_rect(Rect2(mm.position.x + Config.RIVER_X_START * sx, mm.position.y + Config.BRIDGE_Y_START * sy, (Config.RIVER_X_END - Config.RIVER_X_START) * sx, (Config.BRIDGE_Y_END - Config.BRIDGE_Y_START) * sy), Color8(168, 112, 62), true)

	# Area Kebun 10x8 + warna petak dicangkul / matang
	var fx: float = mm.position.x + Config.GRID_OFFSET_X * sx
	var fy: float = mm.position.y + Config.GRID_OFFSET_Y * sy
	var fw: float = Config.GRID_COLS * Config.TILE_SIZE * sx
	var fh: float = Config.GRID_ROWS * Config.TILE_SIZE * sy
	_canvas.draw_rect(Rect2(fx, fy, fw, fh), Color8(146, 184, 84), true)
	if _grid != null:
		var tw: float = fw / float(Config.GRID_COLS)
		var th: float = fh / float(Config.GRID_ROWS)
		for r in range(Config.GRID_ROWS):
			for c in range(Config.GRID_COLS):
				var t = _grid.tiles[r][c]
				if t.is_ready_to_harvest():
					_canvas.draw_rect(Rect2(fx + c * tw, fy + r * th, tw, th), Config.COLORS["gold"], true)
				elif t.is_tilled:
					_canvas.draw_rect(Rect2(fx + c * tw, fy + r * th, tw, th), Color8(136, 86, 48), true)

	# Titik NPC Mbok Jamu (magenta) & Petani (putih terang)
	if _systems != null:
		var np: Vector2 = _systems.npc_pos
		_canvas.draw_rect(Rect2(mm.position.x + np.x * sx - 2, mm.position.y + np.y * sy - 2, 4, 4), Color8(242, 96, 138), true)
	var pp := _player.position
	_canvas.draw_rect(Rect2(mm.position.x + pp.x * sx - 3, mm.position.y + pp.y * sy - 3, 6, 6), Color.WHITE, true)
	_canvas.draw_rect(Rect2(mm.position.x + pp.x * sx - 2, mm.position.y + pp.y * sy - 2, 4, 4), Config.COLORS["gold"], true)


func _draw_house_interior() -> void:
	## Interior Rumah Joglo Nusantara: lantai kayu, dinding batik, Kasur, TV Ramalan Cuaca, Tungku Dalam, & Pintu Keluar!
	_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Color8(26, 16, 12), true)
	var rm: Rect2 = Config.INT_ROOM_RECT
	# Dinding kayu krem & lantai papan jati
	_draw_wood_box(rm, Color8(146, 98, 56), Config.COLORS["gold"])
	_canvas.draw_rect(Rect2(rm.position.x + 2, rm.position.y + 2, rm.size.x - 4, 86), Color8(216, 188, 144), true)
	for fy in range(int(rm.position.y) + 92, int(rm.end.y), 24):
		_canvas.draw_line(Vector2(rm.position.x + 2, fy), Vector2(rm.end.x - 2, fy), Color8(118, 76, 40), 2.0)

	# Karpet Batik Nusantara di tengah ruangan
	_canvas.draw_texture_rect(_icons["batik_rug"], Config.INT_RUG_RECT, false)
	# Kasur, TV Ramalan Cuaca, & Tungku Dapur Dalam
	_canvas.draw_texture_rect(_icons["house_bed"], Config.INT_BED_RECT, false)
	_canvas.draw_texture_rect(_icons["house_tv"], Config.INT_TV_RECT, false)
	_canvas.draw_texture_rect(_icons["kitchen_stove"], Config.INT_STOVE_RECT, false)

	# Pintu Keluar di bawah tengah
	_draw_wood_box(Config.INT_EXIT_RECT, Color8(94, 54, 28), Config.COLORS["gold"])
	_draw_text_centered(Config.INT_EXIT_RECT, "KELUAR [ESC]", 12, Config.COLORS["text_light"])

	_draw_text_centered(Rect2(Config.INT_BED_RECT.position.x, Config.INT_BED_RECT.end.y + 2, Config.INT_BED_RECT.size.x, 18), "Kasur [Tidur]", 12, Config.COLORS["gold"])
	_draw_text_centered(Rect2(Config.INT_TV_RECT.position.x - 16, Config.INT_TV_RECT.end.y + 2, Config.INT_TV_RECT.size.x + 32, 18), "TV Ramalan Cuaca", 12, Config.COLORS["water_blue"])
	_draw_text_centered(Rect2(Config.INT_STOVE_RECT.position.x - 10, Config.INT_STOVE_RECT.end.y + 2, Config.INT_STOVE_RECT.size.x + 20, 18), "Dapur [Masak]", 12, Config.COLORS["gold"])

	# Petani di dalam rumah
	_canvas.draw_texture_rect(_icons["farmer_down_0"], Rect2(_house_player_pos.x - 20, _house_player_pos.y - 52, 40, 60), false)


func _draw_upgrade_popup() -> void:
	## Popup Upgrade Alat, Sprinkler, & Kandang [U] (5 item) memakai Kayu, Besi, Emas, & Koin.
	_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Config.COLORS["overlay"], true)
	var pw: float = 640.0
	var ph: float = 472.0
	var px: float = (Config.SCREEN_WIDTH - pw) * 0.5
	var py: float = (Config.SCREEN_HEIGHT - ph) * 0.5
	_draw_wood_box(Rect2(px, py, pw, ph), Config.COLORS["hud_bg_solid"], Config.COLORS["gold"])

	_draw_text(Vector2(px + 22, py + 12), "BENGKEL UPGRADE DESA", 19, Config.COLORS["gold"])
	_draw_text(
		Vector2(px + pw - 310, py + 16),
		"Kayu:%d | Besi:%d | Emas:%d | Koin:%d" % [_player.item_inventory.get("kayu", 0), _player.item_inventory.get("besi", 0), _player.item_inventory.get("emas", 0), _player.coins],
		12,
		Config.COLORS["text_light"]
	)

	var item_y: float = py + 52.0
	for i in range(Config.UPGRADES.size()):
		var upg: Dictionary = Config.UPGRADES[i]
		var row := Rect2(px + 18, item_y, pw - 36, 68)
		_draw_wood_box(row, Config.COLORS["hud_panel"])
		_canvas.draw_texture_rect(_icons[upg["icon"]], Rect2(row.position.x + 12, row.position.y + 18, 32, 32), false)
		_draw_text(Vector2(row.position.x + 54, row.position.y + 8), "[%d] %s" % [i + 1, upg["name"]], 14, Config.COLORS["text_light"])
		_draw_text(Vector2(row.position.x + 54, row.position.y + 28), upg["desc"], 11, Config.COLORS["text_muted"])
		var cost_parts: Array[String] = []
		if int(upg.get("wood", 0)) > 0: cost_parts.append("%d Kayu" % upg["wood"])
		if int(upg.get("iron", 0)) > 0: cost_parts.append("%d Besi" % upg["iron"])
		if int(upg.get("gold_ore", 0)) > 0: cost_parts.append("%d Emas" % upg["gold_ore"])
		cost_parts.append("%d Koin" % upg["coins"])
		_draw_text(Vector2(row.position.x + 54, row.position.y + 46), "Biaya: " + " + ".join(cost_parts), 11, Config.COLORS["gold"])

		var owned: bool = _player.unlocked_upgrades.get(upg["id"], false)
		var can: bool = _player.can_buy_upgrade(upg)
		var btn := Rect2(row.end.x - 112, row.get_center().y - 16, 102, 32)
		_draw_wood_box(btn, Config.COLORS["hud_active"] if owned else (Config.COLORS["btn_buy"] if can else Config.COLORS["btn_buy_disabled"]))
		_draw_text_centered(btn, "TERPASANG" if owned else "Upgrade", 12, Config.COLORS["text_light"])
		upgrade_buttons["upg_%d" % i] = btn
		item_y += 74.0

	var close_rect := Rect2(px + pw - 140, py + ph - 40, 120, 28)
	_draw_wood_box(close_rect, Config.COLORS["btn_close"])
	_draw_text_centered(close_rect, "Tutup [U / ESC]", 12, Config.COLORS["text_light"])
	upgrade_buttons["close"] = close_rect
	_draw_text(Vector2(px + 20, py + ph - 32), "Tekan 1–5 atau klik Upgrade. [M] Musik On/Off.", 12, Config.COLORS["text_muted"])


func _draw_menu() -> void:
	_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Config.COLORS["hud_bg_solid"], true)
	var card := Rect2(110, 56, Config.SCREEN_WIDTH - 220, Config.SCREEN_HEIGHT - 112)
	_draw_wood_box(card, Config.COLORS["hud_panel"], Config.COLORS["gold"])
	_canvas.draw_texture_rect(_icons["farmer_down_0"], Rect2(Config.SCREEN_WIDTH * 0.5 - 24, 72, 48, 72), false)
	_draw_text_centered(Rect2(card.position.x, 148, card.size.x, 44), "Kebun Rempah Nusantara", 34, Config.COLORS["gold"])
	_draw_text_centered(Rect2(card.position.x, 192, card.size.x, 24), "Bertani, Beternak, Hutan Kayu, Kebun Buah, Mancing & Memasak!", 15, Config.COLORS["text_light"])

	var rules: Array[String] = [
		"Target Menang : Kumpulkan >= %d Koin maksimal di Hari ke-%d (bisa Lanjut Bebas!)." % [Config.TARGET_COINS, Config.MAX_DAYS],
		"Alat [1–6]    : [1] Cangkul  [2] Bibit  [3] Siram  [4] Panen  [5] Kapak  [6] Pancing.",
		"Bibit         : [Q] Jahe  [W] Kunyit  [E] Kopi  |  Pohon Buah: [T] Mangga  [Y] Pisang.",
		"Sumur & Air   : Gembor memuat 12 air — isi ulang di Sumur Desa atau tepi Sungai.",
		"Aksi Cepat    : [B] Warung  [C] Dapur Masak  [J] Jual Semua  [N] Tidur Ganti Hari.",
	]
	var ry: float = 236.0
	for line in rules:
		_draw_text(Vector2(card.position.x + 34, ry), line, 14, Config.COLORS["text_muted"])
		ry += 32.0

	var prompt_rect := Rect2(Config.SCREEN_WIDTH * 0.5 - 165, 456, 330, 48)
	_draw_wood_box(prompt_rect, Config.COLORS["btn_buy"], Config.COLORS["gold"])
	_draw_text_centered(prompt_rect, "Tekan ENTER / SPASI Mulai", 20, Config.COLORS["text_light"])


func _draw_end_screen(is_win: bool) -> void:
	_canvas.draw_rect(Rect2(0, 0, Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), Config.COLORS["overlay"], true)
	var card := Rect2(190, 140, Config.SCREEN_WIDTH - 380, 360)
	var accent: Color = Config.COLORS["stamina_high"] if is_win else Config.COLORS["msg_err"]
	_draw_wood_box(card, Config.COLORS["hud_bg_solid"], accent)

	var heading := "SELAMAT! ANDA MENANG!" if is_win else "GAME OVER"
	_draw_text_centered(Rect2(card.position.x, 174, card.size.x, 48), heading, 34, accent)
	var msg := (
		"Target %d Koin tercapai pada Hari ke-%d!" % [Config.TARGET_COINS, _current_day]
		if is_win
		else "Waktu habis! Koin belum mencapai %d pada Hari ke-%d." % [Config.TARGET_COINS, Config.MAX_DAYS]
	)
	_draw_text_centered(Rect2(card.position.x, 236, card.size.x, 30), msg, 16, Config.COLORS["text_light"])
	_draw_text_centered(Rect2(card.position.x, 280, card.size.x, 32), "Total Koin Akhir: %d Koin" % _player.coins, 22, Config.COLORS["gold"])

	if is_win:
		var cont_rect := Rect2(Config.SCREEN_WIDTH * 0.5 - 150, 336, 300, 40)
		_draw_wood_box(cont_rect, Config.COLORS["btn_eat"], Config.COLORS["gold"])
		_draw_text_centered(cont_rect, "Tekan [L] Lanjut Main Bebas", 15, Config.COLORS["text_light"])

	var restart_rect := Rect2(Config.SCREEN_WIDTH * 0.5 - 150, 388, 300, 40)
	_draw_wood_box(restart_rect, Config.COLORS["btn_buy"], Config.COLORS["gold"])
	_draw_text_centered(restart_rect, "Tekan [R] untuk Restart", 15, Config.COLORS["text_light"])
	_draw_text_centered(Rect2(card.position.x, 446, card.size.x, 24), "Tekan [ESC] untuk kembali ke Menu Utama", 13, Config.COLORS["text_muted"])
