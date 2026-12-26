extends Node2D
## main.gd
## Pengendali utama "Kebun Rempah Nusantara" versi Lengkap (Godot 4):
## Kebun Rempah, Peternakan, Hutan Tebang Pohon, Kebun Buah, Sumur Air, Mancing, & Memasak.

const FarmGridScript = preload("res://scripts/grid.gd")
const PlayerScript = preload("res://scripts/player.gd")
const GameUIScript = preload("res://scripts/ui.gd")
const EffectsScript = preload("res://scripts/effects.gd")

@onready var day_tint: CanvasModulate = $DayTint
@onready var farm_grid: FarmGridScript = $FarmGrid
@onready var world_objects: Node2D = $WorldObjects
@onready var player: PlayerScript = $WorldObjects/Player
@onready var effects: EffectsScript = $EffectsLayer
@onready var ui: GameUIScript = $GameUI

var state: String = Config.STATE_MENU
var current_day: int = 1
var game_hour: float = 6.0 # Jam 06:00 pagi s.d. 23:50 malam
var is_raining: bool = false
var tomorrow_is_raining: bool = true # Hari ke-2 pasti Hujan Tropis!
var in_house: bool = false
var house_player_pos: Vector2 = Vector2(480, 420)
var shop_open: bool = false
var cook_open: bool = false
var upgrade_open: bool = false
var endless_mode: bool = false
var status_msg: String = ""
var status_color: Color = Config.COLORS["msg_info"]
var obstacles: Array[Rect2] = []

var _sleep_fade: float = 0.0
var _sleep_phase: int = 0
var _hud_tick: float = 0.0


func _ready() -> void:
	obstacles = farm_grid.setup_world_objects(world_objects)
	state = Config.STATE_MENU
	_update_day_tint()
	_sync_ui()


func reset_game() -> void:
	farm_grid.reset()
	player.reset()
	effects.clear_all()
	current_day = 1
	game_hour = 6.0
	is_raining = false
	tomorrow_is_raining = true
	in_house = false
	house_player_pos = Vector2(480, 420)
	shop_open = false
	cook_open = false
	upgrade_open = false
	endless_mode = false
	_sleep_fade = 0.0
	_sleep_phase = 0
	state = Config.STATE_PLAYING
	farm_grid.set_target_tile(player.get_target_tile())
	_update_day_tint()
	Sfx.play("sleep")
	set_status("Hari 1 dimulai! Cek Misi Mbok Jamu [P], Upgrade [U], Dapur [C], & Warung [B]!", Config.COLORS["msg_ok"])


func set_status(message: String, color: Color = Config.COLORS["msg_info"]) -> void:
	status_msg = message
	status_color = color
	_sync_ui()


func _sync_ui() -> void:
	ui.refresh(state, player, farm_grid, current_day, game_hour, is_raining, in_house, house_player_pos, shop_open, cook_open, upgrade_open, endless_mode, status_msg, status_color, _sleep_fade)


func _update_day_tint() -> void:
	## Pencahayaan real-time mengikuti Jam (Pagi -> Sore Jingga -> Malam Gelap) & Cuaca Hujan!
	if state != Config.STATE_PLAYING:
		day_tint.color = Color(1.0, 1.0, 0.98, 1.0)
		return
	var target_col: Color = Color(1.0, 1.0, 0.97, 1.0)
	if game_hour >= 19.0:
		target_col = Color(0.46, 0.50, 0.72, 1.0)
	elif game_hour >= 16.0:
		var t: float = (game_hour - 16.0) / 3.0
		target_col = Color(1.0, 0.93, 0.80, 1.0).lerp(Color(0.55, 0.54, 0.74, 1.0), t)
	elif is_raining:
		target_col = Color(0.76, 0.84, 0.94, 1.0)
	day_tint.color = day_tint.color.lerp(target_col, 0.08)


func _process(delta: float) -> void:
	if _sleep_phase == 1:
		_sleep_fade = minf(1.0, _sleep_fade + delta * 3.8)
		_sync_ui()
		if _sleep_fade >= 1.0:
			_finish_next_day()
			_sleep_phase = 2
		return
	elif _sleep_phase == 2:
		_sleep_fade = maxf(0.0, _sleep_fade - delta * 3.2)
		_sync_ui()
		if _sleep_fade <= 0.0:
			_sleep_phase = 0

	if state == Config.STATE_PLAYING:
		effects.set_environment(is_raining, game_hour >= 18.5, player.position)
		if farm_grid.systems != null and farm_grid.systems.fishing_active:
			_sync_ui()
			return
		if not shop_open and not cook_open and not upgrade_open:
			var hr_delta: float = delta / 12.0
			if in_house:
				_update_house_movement(delta)
			else:
				player.process_movement(delta, obstacles)
				farm_grid.set_target_tile(player.get_target_tile())
				if farm_grid.systems != null:
					farm_grid.systems.update(delta, player.position, hr_delta)
			# Jam berjalan halus (1 jam game = 12 detik nyata)
			game_hour += hr_delta
			if game_hour >= 23.8:
				set_status("Sudah larut malam! Petani tertidur hingga esok pagi...", Config.COLORS["msg_warn"])
				do_next_day()
				return
			_update_day_tint()
			_hud_tick += delta
			if _hud_tick >= 0.25 or in_house:
				_hud_tick = 0.0
				_sync_ui()


func _update_house_movement(delta: float) -> void:
	var mv := Vector2.ZERO
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): mv.x -= 1
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): mv.x += 1
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): mv.y -= 1
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): mv.y += 1
	if mv != Vector2.ZERO:
		house_player_pos += mv.normalized() * 200.0 * delta
		var rm := Config.INT_ROOM_RECT
		house_player_pos.x = clampf(house_player_pos.x, rm.position.x + 26, rm.end.x - 26)
		house_player_pos.y = clampf(house_player_pos.y, rm.position.y + 110, rm.end.y - 12)
		if Config.INT_EXIT_RECT.has_point(house_player_pos):
			in_house = false
			Sfx.play("click")
			set_status("Keluar ke halaman Desa Nusantara.", Config.COLORS["msg_info"])


func _input(event: InputEvent) -> void:
	if _sleep_phase != 0:
		return

	if state == Config.STATE_MENU:
		if event is InputEventKey and event.pressed and not event.echo:
			if event.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]:
				reset_game()
		return

	if state in [Config.STATE_WIN, Config.STATE_GAMEOVER]:
		if event is InputEventKey and event.pressed and not event.echo:
			if state == Config.STATE_WIN and event.keycode == KEY_L:
				endless_mode = true
				state = Config.STATE_PLAYING
				set_status("Mode Bebas aktif! Lanjutkan bertani, beternak, mancing & memasak!", Config.COLORS["msg_ok"])
			elif event.keycode == KEY_R:
				reset_game()
			elif event.keycode == KEY_ESCAPE:
				state = Config.STATE_MENU
				_sync_ui()
		return

	if state == Config.STATE_PLAYING:
		_handle_playing_input(event)


func _handle_playing_input(event: InputEvent) -> void:
	# 1. Mini-game Memancing aktif
	if farm_grid.systems != null and farm_grid.systems.fishing_active:
		if event is InputEventKey and event.pressed and not event.echo:
			if event.keycode in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER]:
				var res := farm_grid.systems.resolve_fishing_catch(is_raining)
				if res["ok"]:
					var fid: String = res["fish_id"]
					player.add_item(fid, 1)
					effects.spawn_water_particles(res["pos"])
					effects.spawn_floating_text(player.position - Vector2(0, 48), "+1 %s!" % Config.ItemDB[fid]["name"], Config.ItemDB[fid]["color"])
					Sfx.play("harvest")
					set_status(res["msg"], Config.COLORS["msg_ok"])
				else:
					Sfx.play("error")
					set_status(res["msg"], Config.COLORS["msg_warn"])
			elif event.keycode == KEY_ESCAPE:
				farm_grid.systems.fishing_active = false
				set_status("Memancing dibatalkan.", Config.COLORS["msg_info"])
		return

	# 2. Popup Warung Bibit [B]
	if shop_open:
		if event is InputEventKey and event.pressed and not event.echo:
			match event.keycode:
				KEY_B, KEY_ESCAPE:
					shop_open = false
					Sfx.play("click")
					set_status("Warung Bibit ditutup.", Config.COLORS["msg_info"])
				KEY_1: do_buy_seed(Config.ALL_SEED_ORDER[0])
				KEY_2: do_buy_seed(Config.ALL_SEED_ORDER[1])
				KEY_3: do_buy_seed(Config.ALL_SEED_ORDER[2])
				KEY_4: do_buy_seed(Config.ALL_SEED_ORDER[3])
				KEY_5: do_buy_seed(Config.ALL_SEED_ORDER[4])
				KEY_6: do_buy_animal("chicken")
				KEY_7: do_buy_animal("cow")
		elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			var act := ui.get_button_at(ui.shop_buttons, event.position)
			if act == "close":
				shop_open = false
				Sfx.play("click")
				set_status("Warung Bibit ditutup.", Config.COLORS["msg_info"])
			elif act.begins_with("animal_"):
				do_buy_animal(act.trim_prefix("animal_"))
			elif Config.ALL_SEED_ORDER.has(act):
				do_buy_seed(act)
		return

	# 3. Popup Dapur Masak [C]
	if cook_open:
		if event is InputEventKey and event.pressed and not event.echo:
			match event.keycode:
				KEY_C, KEY_ESCAPE:
					cook_open = false
					Sfx.play("click")
					set_status("Dapur ditutup.", Config.COLORS["msg_info"])
				KEY_1: do_cook(0, true)
				KEY_2: do_cook(1, true)
				KEY_3: do_cook(2, true)
				KEY_4: do_cook(3, true)
		elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			var act := ui.get_button_at(ui.cook_buttons, event.position)
			if act == "close":
				cook_open = false
				Sfx.play("click")
				set_status("Dapur ditutup.", Config.COLORS["msg_info"])
			elif act.begins_with("eat_"):
				do_cook(int(act.trim_prefix("eat_")), true)
			elif act.begins_with("pack_"):
				do_cook(int(act.trim_prefix("pack_")), false)
		return

	# 3B. Popup Upgrade Desa [U]
	if upgrade_open:
		if event is InputEventKey and event.pressed and not event.echo:
			match event.keycode:
				KEY_U, KEY_ESCAPE:
					upgrade_open = false
					Sfx.play("click")
					set_status("Bengkel Upgrade ditutup.", Config.COLORS["msg_info"])
				KEY_1: do_buy_upgrade(0)
				KEY_2: do_buy_upgrade(1)
				KEY_3: do_buy_upgrade(2)
				KEY_4: do_buy_upgrade(3)
				KEY_5: do_buy_upgrade(4)
		elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			var act := ui.get_button_at(ui.upgrade_buttons, event.position)
			if act == "close":
				upgrade_open = false
				Sfx.play("click")
				set_status("Bengkel Upgrade ditutup.", Config.COLORS["msg_info"])
			elif act.begins_with("upg_"):
				do_buy_upgrade(int(act.trim_prefix("upg_")))
		return

	# 4. Klik Hotbar / Tombol Cepat HUD
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var hud_act := ui.get_button_at(ui.hud_buttons, event.position)
		if hud_act.begins_with("tool_"):
			var tid: int = int(hud_act.trim_prefix("tool_"))
			player.select_tool(tid)
			Sfx.play("click")
			set_status("Alat aktif: %s." % Config.TOOLS_INFO[tid]["name"], Config.COLORS["msg_info"])
			return
		elif hud_act.begins_with("seed_"):
			var sid: String = hud_act.trim_prefix("seed_")
			player.select_tool(Config.TOOL_SEED)
			player.select_seed(sid)
			Sfx.play("click")
			set_status("Bibit dipilih: %s." % player.get_seed_info(sid)["name"], Config.COLORS["msg_info"])
			return
		elif hud_act == "shop":
			shop_open = true
			Sfx.play("click")
			set_status("Warung Bibit dibuka [1–5 beli, B/ESC tutup].", Config.COLORS["msg_info"])
			return
		elif hud_act == "cook":
			cook_open = true
			Sfx.play("click")
			set_status("Dapur Nusantara dibuka [1–4 masak & makan, C/ESC tutup].", Config.COLORS["msg_info"])
			return
		elif hud_act == "upgrade":
			upgrade_open = true
			Sfx.play("click")
			set_status("Bengkel Upgrade dibuka [1–3 beli pakai Kayu + Koin, U/ESC tutup].", Config.COLORS["msg_info"])
			return
		elif hud_act == "quest":
			do_deliver_quest()
			return
		elif hud_act == "sell":
			do_sell_all()
			return
		elif hud_act == "sleep":
			do_next_day()
			return
		# Klik langsung di dalam rumah atau di dunia game
		if in_house:
			_perform_house_action(event.position)
			return
		var world_click := get_global_mouse_position()
		perform_action(world_click)
		return

	if not (event is InputEventKey and event.pressed and not event.echo):
		return

	match event.keycode:
		KEY_1: _pick_tool(Config.TOOL_HOE)
		KEY_2: _pick_tool(Config.TOOL_SEED)
		KEY_3: _pick_tool(Config.TOOL_WATER)
		KEY_4: _pick_tool(Config.TOOL_HAND)
		KEY_5: _pick_tool(Config.TOOL_AXE)
		KEY_6: _pick_tool(Config.TOOL_ROD)
		KEY_7: _pick_tool(Config.TOOL_PICKAXE)
		KEY_M:
			var on := Sfx.toggle_bgm()
			set_status("Musik Nusantara: %s" % ("ON ♪" if on else "MUTE"), Config.COLORS["msg_info"])
		KEY_ESCAPE:
			if in_house:
				in_house = false
				Sfx.play("click")
				set_status("Keluar dari Rumah Joglo.", Config.COLORS["msg_info"])
		KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_F:
			if in_house:
				_perform_house_action()
			else:
				perform_action()
		KEY_B:
			shop_open = true
			Sfx.play("click")
			set_status("Warung Bibit dibuka [1–5 beli, B/ESC tutup].", Config.COLORS["msg_info"])
		KEY_C:
			cook_open = true
			Sfx.play("click")
			set_status("Dapur Nusantara dibuka [1–4 masak, C/ESC tutup].", Config.COLORS["msg_info"])
		KEY_U:
			upgrade_open = true
			Sfx.play("click")
			set_status("Bengkel Upgrade dibuka [1–3 pakai Kayu + Koin, U/ESC tutup].", Config.COLORS["msg_info"])
		KEY_P:
			do_deliver_quest()
		KEY_J:
			do_sell_all()
		KEY_N:
			do_next_day()
		KEY_Q, KEY_W, KEY_E, KEY_T, KEY_Y, KEY_TAB:
			if player.active_tool == Config.TOOL_SEED:
				match event.keycode:
					KEY_Q: player.select_seed("jahe")
					KEY_W: player.select_seed("kunyit")
					KEY_E: player.select_seed("kopi")
					KEY_T: player.select_seed("mangga_tree")
					KEY_Y: player.select_seed("pisang_tree")
					KEY_TAB: player.cycle_seed()
				Sfx.play("click")
				set_status("Bibit dipilih: %s." % player.get_seed_info(player.selected_seed)["name"], Config.COLORS["msg_info"])


func _pick_tool(tid: int) -> void:
	player.select_tool(tid)
	Sfx.play("click")
	set_status("Alat aktif: %s." % Config.TOOLS_INFO[tid]["name"], Config.COLORS["msg_info"])


func _perform_house_action(click_pos: Variant = null) -> void:
	## Interaksi di dalam Interior Rumah Joglo: Kasur (Tidur), TV Ramalan Cuaca, Dapur, & Pintu Keluar!
	var pt: Vector2 = click_pos if click_pos != null else house_player_pos
	if Config.INT_BED_RECT.grow(36.0).has_point(pt):
		do_next_day()
		return
	if Config.INT_TV_RECT.grow(36.0).has_point(pt):
		Sfx.play("click")
		if tomorrow_is_raining:
			set_status("TV Ramalan Cuaca: Besok HUJAN TROPIS! Kebun otomatis tersiram & Arwana muncul!", Config.COLORS["water_blue"])
		else:
			set_status("TV Ramalan Cuaca: Besok CERAH HANGAT! Cocok untuk bertani & memetik buah.", Config.COLORS["gold"])
		return
	if Config.INT_STOVE_RECT.grow(36.0).has_point(pt):
		cook_open = true
		Sfx.play("click")
		set_status("Dapur Dalam dibuka! Pilih resep untuk dimasak.", Config.COLORS["msg_info"])
		return
	if Config.INT_EXIT_RECT.grow(30.0).has_point(pt):
		in_house = false
		Sfx.play("click")
		set_status("Keluar ke halaman Desa Nusantara.", Config.COLORS["msg_info"])
		return
	set_status("Dekati Kasur (Tidur), TV Cuaca, Dapur, atau Pintu Keluar [ESC]!", Config.COLORS["msg_info"])


func perform_action(click_world_pos: Variant = null) -> void:
	var ppos: Vector2 = player.position
	var inter_pt: Vector2
	if click_world_pos != null:
		inter_pt = click_world_pos
		if ppos.distance_to(inter_pt) > 115.0:
			Sfx.play("error")
			set_status("Dekati objeknya dulu, lalu klik atau tekan [SPASI]!", Config.COLORS["msg_warn"])
			return
	else:
		inter_pt = player.get_interaction_point()

	# A. Cek Stasiun Desa (Masuk Rumah Joglo, Dapur, Sumur, Warung, Shipping Bin, Pak Lurah Festival, Mbok Jamu)
	if Config.HOUSE_RECT.grow(18.0).has_point(inter_pt) or Config.HOUSE_RECT.grow(12.0).has_point(ppos):
		in_house = true
		house_player_pos = Vector2(480, 420)
		Sfx.play("click")
		set_status("Masuk Rumah Joglo! Cek TV Ramalan Cuaca, Dapur, atau Kasur untuk Tidur!", Config.COLORS["msg_ok"])
		return
	if Config.STOVE_RECT.grow(18.0).has_point(inter_pt) or Config.STOVE_RECT.grow(12.0).has_point(ppos):
		cook_open = true
		Sfx.play("click")
		set_status("Tungku Dapur dibuka! Pilih resep untuk dimasak.", Config.COLORS["msg_info"])
		return
	if Config.WELL_RECT.grow(20.0).has_point(inter_pt) or Config.WELL_RECT.grow(14.0).has_point(ppos):
		player.refill_water()
		player.trigger_action_anim()
		effects.spawn_water_particles(Config.WELL_RECT.get_center())
		effects.spawn_floating_text(Config.WELL_RECT.get_center() - Vector2(0, 30), "Air Penuh (%d/%d)" % [player.water_level, player.max_water], Config.COLORS["water_blue"])
		Sfx.play("water")
		set_status("Mengambil air dari Sumur Desa! Gembor penuh (%d/%d)." % [player.water_level, player.max_water], Config.COLORS["msg_ok"])
		return
	if Config.SHOP_RECT.grow(18.0).has_point(inter_pt) or Config.SHOP_RECT.grow(12.0).has_point(ppos):
		shop_open = true
		Sfx.play("click")
		set_status("Warung Bibit dibuka [1–7 beli, B/ESC tutup].", Config.COLORS["msg_info"])
		return
	if Config.BIN_RECT.grow(18.0).has_point(inter_pt) or Config.BIN_RECT.grow(12.0).has_point(ppos):
		do_sell_all()
		return
	if farm_grid.systems.is_near_lurah(ppos, inter_pt, current_day):
		if not farm_grid.systems.festival_claimed:
			farm_grid.systems.festival_claimed = true
			player.coins += 300
			effects.spawn_harvest_particles(farm_grid.systems.lurah_pos - Vector2(0, 24), Config.COLORS["gold"])
			effects.spawn_floating_text(player.position - Vector2(0, 52), "FESTIVAL! +300 Koin!", Config.COLORS["gold"])
			Sfx.play("coin")
			set_status("Pak Lurah: 'Selamat Festival Panen Raya! Ini hadiah +300 Koin & harga jual +50%!'", Config.COLORS["msg_ok"])
			check_win_condition()
		else:
			set_status("Pak Lurah: 'Nikmati Festival Panen Raya! Semua hasil jual naik +50% hari ini!'", Config.COLORS["gold"])
		return
	if farm_grid.systems.is_near_npc_or_board(ppos, inter_pt):
		do_deliver_quest()
		return

	# A2. Interaksi Mesin Pengolah Artisan & Kucing Oren Setia!
	var mach_res := farm_grid.systems.try_interact_machine(ppos, inter_pt, player.item_inventory)
	if mach_res.get("found", false):
		if mach_res["ok"]:
			player.trigger_action_anim()
			if mach_res["action"] == "collect":
				var oid: String = mach_res["item"]
				player.add_item(oid, 1)
				effects.spawn_harvest_particles(mach_res["pos"] - Vector2(0, 28), Config.ItemDB[oid]["color"])
				effects.spawn_floating_text(mach_res["pos"] - Vector2(0, 56), "+1 %s!" % Config.ItemDB[oid]["name"], Config.ItemDB[oid]["color"])
				Sfx.play("harvest")
			else:
				Sfx.play("plant")
			set_status(mach_res["msg"], Config.COLORS["msg_ok"])
		else:
			Sfx.play("error")
			set_status(mach_res["msg"], Config.COLORS["msg_warn"])
		return

	var cat_res := farm_grid.systems.try_pet_cat(ppos, inter_pt)
	if cat_res["ok"]:
		player.trigger_action_anim()
		Sfx.play("meow")
		if cat_res["gift"]:
			player.coins += 45
			effects.spawn_harvest_particles(cat_res["pos"] - Vector2(0, 12), Config.COLORS["gold"])
			effects.spawn_floating_text(cat_res["pos"] - Vector2(0, 34), "+45 Koin ♥", Config.COLORS["gold"])
			check_win_condition()
		else:
			effects.spawn_floating_text(cat_res["pos"] - Vector2(0, 34), "Meong ♥", Color8(255, 160, 120))
		set_status(cat_res["msg"], Config.COLORS["msg_ok"])
		return

	# A3. BELIUNG [7] — Menambang Batu, Bijih Besi, Emas & Batu Akik!
	if player.active_tool == Config.TOOL_PICKAXE:
		if not player.has_stamina(Config.STAMINA_COST_MINE):
			Sfx.play("error")
			set_status("Stamina habis! Makan [C] atau Tidur [N].", Config.COLORS["msg_err"])
			return
		var mres := farm_grid.systems.try_mine_rock(ppos, inter_pt)
		if mres["ok"]:
			player.use_stamina(Config.STAMINA_COST_MINE)
			player.trigger_action_anim()
			effects.spawn_soil_particles(mres["pos"] - Vector2(0, 12))
			Sfx.play("mine")
			if mres["broken"]:
				var iid: String = mres["item"]
				player.add_item(iid, int(mres["qty"]))
				effects.spawn_harvest_particles(mres["pos"] - Vector2(0, 16), Config.ItemDB[iid]["color"])
				effects.spawn_floating_text(mres["pos"] - Vector2(0, 42), "+%d %s!" % [mres["qty"], Config.ItemDB[iid]["name"]], Config.ItemDB[iid]["color"])
				Sfx.play("harvest")
			set_status(mres["msg"], Config.COLORS["msg_ok"])
		else:
			Sfx.play("error")
			set_status(mres["msg"], Config.COLORS["msg_warn"])
		return

	# B. Aksi Alat Khusus: KAPAK [5] (Tebang Pohon Hutan)
	if player.active_tool == Config.TOOL_AXE:
		if not player.has_stamina(Config.STAMINA_COST_CHOP):
			Sfx.play("error")
			set_status("Stamina tidak cukup untuk menebang! Makan [C] atau Tidur [N].", Config.COLORS["msg_err"])
			return
		var res := farm_grid.systems.try_chop_tree(inter_pt)
		if res["ok"]:
			player.use_stamina(Config.STAMINA_COST_CHOP)
			player.trigger_action_anim()
			effects.spawn_soil_particles(res["pos"] - Vector2(0, 20))
			Sfx.play("till")
			if res["felled"]:
				player.add_item("kayu", int(res["wood"]))
				effects.spawn_floating_text(res["pos"] - Vector2(0, 48), "+%d Kayu!" % res["wood"], Config.ItemDB["kayu"]["color"])
				Sfx.play("harvest")
			set_status(res["msg"], Config.COLORS["msg_ok"])
		else:
			Sfx.play("error")
			set_status(res["msg"], Config.COLORS["msg_warn"])
		return

	# C. Aksi Alat Khusus: PANCING [6] (Memancing di Sungai / Jembatan)
	if player.active_tool == Config.TOOL_ROD:
		if not farm_grid.systems.is_near_water(player.position, inter_pt):
			Sfx.play("error")
			set_status("Berdirilah di tepi Sungai atau Jembatan Timur untuk memancing!", Config.COLORS["msg_warn"])
			return
		if not player.has_stamina(Config.STAMINA_COST_FISH):
			Sfx.play("error")
			set_status("Stamina tidak cukup untuk memancing! Makan [C] atau Tidur [N].", Config.COLORS["msg_err"])
			return
		player.use_stamina(Config.STAMINA_COST_FISH)
		player.trigger_action_anim()
		farm_grid.systems.start_fishing(inter_pt)
		effects.spawn_water_particles(farm_grid.systems.fish_pos)
		Sfx.play("water")
		set_status("Kail dilempar! Tekan [SPASI] saat kursor di zona hijau!", Config.COLORS["msg_info"])
		return

	# D. Isi air gembor dari Sungai juga bisa saat pegang Penyiram [3]
	if player.active_tool == Config.TOOL_WATER and farm_grid.systems.is_near_water(player.position, inter_pt):
		player.refill_water()
		player.trigger_action_anim()
		effects.spawn_water_particles(inter_pt)
		Sfx.play("water")
		set_status("Mengambil air dari Sungai! Gembor penuh (%d/%d)." % [player.water_level, player.max_water], Config.COLORS["msg_ok"])
		return

	# E. Interaksi Peternakan Harvest Moon:
	#    1) Isi Palung Pakan Jerami (beri makan semua ternak sekaligus)
	if Config.TROUGH_RECT.grow(22.0).has_point(inter_pt) or Config.TROUGH_RECT.grow(14.0).has_point(ppos):
		var tres := farm_grid.systems.fill_feed_trough()
		if tres["ok"]:
			player.trigger_action_anim()
			effects.spawn_seed_particles(Config.TROUGH_RECT.get_center())
			for a in farm_grid.systems.animals:
				effects.spawn_floating_text(a["pos"] - Vector2(0, 38), "♥", Color8(255, 100, 120))
			Sfx.play("harvest")
			set_status(tres["msg"], Config.COLORS["msg_ok"])
		else:
			set_status(tres["msg"], Config.COLORS["msg_info"])
		return

	#    2) Pungut Telur Ayam fisik dari sarang di tanah
	var egg_res := farm_grid.systems.try_pickup_egg(ppos, inter_pt)
	if egg_res["ok"]:
		var eqty: int = int(egg_res["qty"])
		player.add_item("telur", eqty)
		player.trigger_action_anim()
		effects.spawn_harvest_particles(egg_res["pos"] - Vector2(0, 10), Config.ItemDB["telur"]["color"])
		effects.spawn_floating_text(egg_res["pos"] - Vector2(0, 34), "+%d Telur!" % eqty, Config.ItemDB["telur"]["color"])
		Sfx.play("harvest")
		set_status(egg_res["msg"], Config.COLORS["msg_ok"])
		return

	#    3) Perah Susu Sapi & Elus/Beri Makan Ayam/Sapi (Sapi siap perah diprioritaskan!)
	var ani_res := farm_grid.systems.try_interact_animal(ppos, inter_pt)
	if ani_res["ok"]:
		player.trigger_action_anim()
		if ani_res["action"] == "milk":
			var mqty: int = int(ani_res["qty"])
			player.add_item("susu", mqty)
			effects.spawn_water_particles(ani_res["pos"] - Vector2(0, 16))
			effects.spawn_floating_text(ani_res["pos"] - Vector2(0, 44), "+%d Susu Segar! ♥" % mqty, Config.ItemDB["susu"]["color"])
			Sfx.play("harvest")
		else:
			effects.spawn_floating_text(ani_res["pos"] - Vector2(0, 40), "♥", Color8(255, 100, 120))
			Sfx.play("plant")
		set_status(ani_res["msg"], Config.COLORS["msg_ok"])
		return

	# F. Tanam Bibit Pohon Buah di Kebun Buah (timur jembatan)
	if player.active_tool == Config.TOOL_SEED and Config.TreeSeedDB.has(player.selected_seed):
		var sid := player.selected_seed
		if player.seed_inventory.get(sid, 0) <= 0:
			Sfx.play("error")
			set_status("Stok bibit pohon buah habis! Beli di Warung [B].", Config.COLORS["msg_err"])
			return
		if not player.has_stamina(Config.STAMINA_COST_PLANT):
			Sfx.play("error")
			set_status("Stamina habis! Makan [C] atau Tidur [N].", Config.COLORS["msg_err"])
			return
		var ores := farm_grid.systems.try_plant_fruit_tree(ppos, inter_pt, sid, is_raining)
		if ores["ok"]:
			player.consume_seed(sid)
			player.use_stamina(Config.STAMINA_COST_PLANT)
			player.trigger_action_anim()
			effects.spawn_seed_particles(ores["pos"])
			Sfx.play("plant")
			set_status(ores["msg"], Config.COLORS["msg_ok"])
		else:
			Sfx.play("error")
			set_status(ores["msg"], Config.COLORS["msg_warn"])
		return

	# F2. Siram Pohon Buah dengan Gembor [3] agar tumbuh 2x lebih cepat!
	if player.active_tool == Config.TOOL_WATER:
		var wores := farm_grid.systems.try_water_fruit_tree(ppos, inter_pt, player.water_level > 0)
		if wores.get("found", false):
			if wores["ok"]:
				player.use_water()
				player.trigger_action_anim()
				effects.spawn_water_particles(wores["pos"])
				effects.spawn_floating_text(wores["pos"] - Vector2(0, 48), "Tumbuh Cepat!", Config.COLORS["water_blue"])
				Sfx.play("water")
				set_status(wores["msg"], Config.COLORS["msg_ok"])
			else:
				if wores.get("no_water", false):
					Sfx.play("error")
				set_status(wores["msg"], Config.COLORS["msg_err"] if wores.get("no_water", false) else Config.COLORS["msg_info"])
			return

	# G. Panen / Cek Status Pertumbuhan Pohon Buah (bisa pakai Panen [4] atau klik langsung!)
	var fres := farm_grid.systems.try_harvest_fruit_tree(ppos, inter_pt)
	if fres.get("found", false):
		if fres["ok"]:
			var fid: String = fres["fruit_id"]
			player.add_item(fid, int(fres["qty"]))
			player.trigger_action_anim()
			effects.spawn_harvest_particles(fres["pos"] - Vector2(0, 40), Config.ItemDB[fid]["color"])
			effects.spawn_floating_text(fres["pos"] - Vector2(0, 68), "+%d %s!" % [fres["qty"], Config.ItemDB[fid]["name"]], Config.ItemDB[fid]["color"])
			Sfx.play("harvest")
			set_status(fres["msg"], Config.COLORS["msg_ok"])
		else:
			Sfx.play("click")
			set_status(fres["msg"], Config.COLORS["msg_info"])
		return

	# H. Aksi Farming Standar pada Kebun Rempah 10x8
	var target := player.get_target_tile()
	if not farm_grid.is_valid_pos(target.x, target.y):
		Sfx.play("error")
		set_status("Hadapkan karakter ke petak kebun, ternak, pohon, atau sumur!", Config.COLORS["msg_warn"])
		return

	var tile_center := farm_grid.get_tile_center(target.x, target.y)
	match player.active_tool:
		Config.TOOL_HOE:
			if not player.has_stamina(Config.STAMINA_COST_TILL):
				Sfx.play("error")
				set_status("Stamina habis! Makan masakan [C] atau Tidur [N].", Config.COLORS["msg_err"])
				return
			var tilled_any: int = 0
			var last_msg: String = ""
			var targets_h: Array[Vector2i] = _get_tool_area(target, player.hoe_range)
			for tc in targets_h:
				if farm_grid.is_valid_pos(tc.x, tc.y):
					var r_t := farm_grid.till(tc.x, tc.y)
					last_msg = r_t["msg"]
					if r_t["ok"]:
						tilled_any += 1
						if is_raining:
							farm_grid.get_tile(tc.x, tc.y).is_watered = true
						effects.spawn_soil_particles(farm_grid.get_tile_center(tc.x, tc.y))
			if tilled_any > 0:
				player.use_stamina(Config.STAMINA_COST_TILL)
				player.trigger_action_anim()
				Sfx.play("till")
				set_status("Berhasil mencangkul %d petak!" % tilled_any if tilled_any > 1 else last_msg, Config.COLORS["msg_ok"])
			else:
				Sfx.play("error")
				set_status(last_msg, Config.COLORS["msg_warn"])

		Config.TOOL_SEED:
			var cid := player.selected_seed
			if player.seed_inventory.get(cid, 0) <= 0:
				Sfx.play("error")
				set_status("Stok bibit habis! Beli di Warung [B] atau ganti [Tab].", Config.COLORS["msg_err"])
				return
			if not player.has_stamina(Config.STAMINA_COST_PLANT):
				Sfx.play("error")
				set_status("Stamina habis! Makan [C] atau Tidur [N].", Config.COLORS["msg_err"])
				return
			var res := farm_grid.plant(target.x, target.y, cid)
			if res["ok"]:
				player.consume_seed(cid)
				player.use_stamina(Config.STAMINA_COST_PLANT)
				player.trigger_action_anim()
				effects.spawn_seed_particles(tile_center)
				Sfx.play("plant")
				set_status(res["msg"], Config.COLORS["msg_ok"])
			else:
				Sfx.play("error")
				set_status(res["msg"], Config.COLORS["msg_warn"])

		Config.TOOL_WATER:
			if player.water_level <= 0:
				Sfx.play("error")
				set_status("Air gembor habis! Ambil air dulu di Sumur Desa atau Sungai!", Config.COLORS["msg_err"])
				return
			if not player.has_stamina(Config.STAMINA_COST_WATER):
				Sfx.play("error")
				set_status("Stamina habis! Makan [C] atau Tidur [N].", Config.COLORS["msg_err"])
				return
			var watered_any: int = 0
			var last_wmsg: String = ""
			var targets_w: Array[Vector2i] = _get_tool_area(target, player.water_range)
			for wc in targets_w:
				if farm_grid.is_valid_pos(wc.x, wc.y):
					var r_w := farm_grid.water(wc.x, wc.y)
					last_wmsg = r_w["msg"]
					if r_w["ok"]:
						watered_any += 1
						effects.spawn_water_particles(farm_grid.get_tile_center(wc.x, wc.y))
			if watered_any > 0:
				player.use_water()
				player.use_stamina(Config.STAMINA_COST_WATER)
				player.trigger_action_anim()
				Sfx.play("water")
				var w_lbl := "Menyiram %d petak!" % watered_any if watered_any > 1 else last_wmsg
				set_status("%s (Air: %d/%d)" % [w_lbl, player.water_level, player.max_water], Config.COLORS["msg_ok"])
			else:
				Sfx.play("error")
				set_status(last_wmsg, Config.COLORS["msg_warn"])

		Config.TOOL_HAND:
			var res := farm_grid.harvest(target.x, target.y)
			if res["crop_id"] != null:
				var h_id: String = res["crop_id"]
				player.add_item(h_id, 1)
				player.trigger_action_anim()
				effects.spawn_harvest_particles(tile_center, Config.CropDB[h_id]["color"])
				effects.spawn_floating_text(tile_center - Vector2(0, 18), "+1 %s" % Config.CropDB[h_id]["name"], Config.CropDB[h_id]["color"])
				Sfx.play("harvest")
				set_status(res["msg"], Config.COLORS["msg_ok"])
			else:
				Sfx.play("error")
				set_status(res["msg"], Config.COLORS["msg_warn"])


func do_buy_seed(seed_id: String) -> void:
	var res := player.buy_seed(seed_id)
	Sfx.play("coin" if res["ok"] else "error")
	set_status(res["msg"], Config.COLORS["msg_ok"] if res["ok"] else Config.COLORS["msg_err"])


func do_buy_animal(kind: String) -> void:
	if not Config.AnimalShopDB.has(kind):
		return
	var price: int = int(Config.AnimalShopDB[kind]["price"])
	if player.coins < price:
		Sfx.play("error")
		set_status("Koin kurang! Butuh %d Koin untuk membeli %s." % [price, Config.AnimalShopDB[kind]["name"]], Config.COLORS["msg_err"])
		return
	var res := farm_grid.systems.buy_animal(kind)
	if res["ok"]:
		player.coins -= price
		effects.spawn_harvest_particles(res["pos"] - Vector2(0, 20), Config.COLORS["gold"])
		Sfx.play("coin")
		set_status("%s (-%d Koin)" % [res["msg"], price], Config.COLORS["msg_ok"])
	else:
		Sfx.play("error")
		set_status(res["msg"], Config.COLORS["msg_warn"])


func do_cook(recipe_idx: int, eat_now: bool) -> void:
	if recipe_idx < 0 or recipe_idx >= Config.RECIPES.size():
		return
	var res := player.cook_recipe(Config.RECIPES[recipe_idx], eat_now)
	Sfx.play("harvest" if res["ok"] else "error")
	set_status(res["msg"], Config.COLORS["msg_ok"] if res["ok"] else Config.COLORS["msg_err"])


func _get_tool_area(center: Vector2i, tool_range: int) -> Array[Vector2i]:
	var arr: Array[Vector2i] = []
	if tool_range >= 9:
		for dr in range(-1, 2):
			for dc in range(-1, 2):
				arr.append(center + Vector2i(dc, dr))
	else:
		for i in range(tool_range):
			arr.append(center + player.facing * i)
	return arr


func do_buy_upgrade(upg_idx: int) -> void:
	if upg_idx < 0 or upg_idx >= Config.UPGRADES.size():
		return
	var res := player.buy_upgrade(Config.UPGRADES[upg_idx])
	if res["ok"]:
		if res["id"] == "barn_large":
			farm_grid.systems.barn_upgraded = true
			farm_grid.systems.fill_feed_trough()
		elif res["id"] == "sprinkler_set":
			farm_grid.systems.sprinklers_unlocked = true
			farm_grid.apply_sprinklers()
		Sfx.play("coin")
		set_status(res["msg"], Config.COLORS["msg_ok"])
	else:
		Sfx.play("error")
		set_status(res["msg"], Config.COLORS["msg_err"])


func do_deliver_quest() -> void:
	## Menyerahkan pesanan harian ke Mbok Jamu / Papan Misi untuk hadiah bonus Koin!
	var q: Dictionary = farm_grid.systems.active_quest
	if q.is_empty() or farm_grid.systems.quest_completed:
		set_status("Mbok Jamu: 'Terima kasih nak! Pesanan baru datang besok pagi ya!'", Config.COLORS["msg_info"])
		return
	var req_item: String = q["item"]
	var req_qty: int = int(q["qty"])
	var have: int = player.item_inventory.get(req_item, 0)
	if have < req_qty:
		Sfx.play("click")
		set_status("%s: 'Tolong kumpulkan %s (%d/%d), hadiah +%d Koin!'" % [q["giver"], q["desc"], have, req_qty, q["reward"]], Config.COLORS["msg_warn"])
		return
	player.item_inventory[req_item] -= req_qty
	player.coins += int(q["reward"])
	farm_grid.systems.quest_completed = true
	effects.spawn_harvest_particles(farm_grid.systems.npc_pos - Vector2(0, 26), Config.COLORS["gold"])
	effects.spawn_floating_text(player.position - Vector2(0, 52), "MISI SELESAI! +%d Koin!" % q["reward"], Config.COLORS["gold"])
	Sfx.play("coin")
	set_status("Misi %s selesai! Bonus +%d Koin!" % [q["giver"], q["reward"]], Config.COLORS["msg_ok"])
	check_win_condition()


func do_sell_all() -> void:
	var fest: bool = farm_grid.systems.is_festival_day(current_day)
	var mult: float = 1.5 if fest else 1.0
	var res := player.sell_all_items(mult)
	if res["count"] == 0:
		Sfx.play("error")
		set_status("Belum ada hasil panen/ternak/kayu/ikan untuk dijual.", Config.COLORS["msg_warn"])
		return
	Sfx.play("coin")
	var tag := " (Bonus Festival +50%!)" if fest else ""
	effects.spawn_floating_text(player.position - Vector2(0, 48), "+%d Koin!" % res["earned"], Config.COLORS["gold"])
	set_status("Terjual %d item (+%d Koin)%s!" % [res["count"], res["earned"], tag], Config.COLORS["msg_ok"])
	check_win_condition()


func check_win_condition() -> void:
	if not endless_mode and player.coins >= Config.TARGET_COINS and current_day <= Config.MAX_DAYS:
		shop_open = false
		cook_open = false
		state = Config.STATE_WIN
		Sfx.play("sleep")
		_sync_ui()


func do_next_day() -> void:
	if _sleep_phase != 0:
		return
	shop_open = false
	cook_open = false
	upgrade_open = false
	_sleep_phase = 1


func _finish_next_day() -> void:
	current_day += 1
	if not endless_mode and current_day > Config.MAX_DAYS and player.coins < Config.TARGET_COINS:
		state = Config.STATE_GAMEOVER
		_sleep_fade = 0.0
		_sleep_phase = 0
		Sfx.play("error")
		_sync_ui()
		return

	game_hour = 6.0
	in_house = false
	is_raining = tomorrow_is_raining
	tomorrow_is_raining = randf() < 0.40
	var grown_count := farm_grid.next_day(current_day, is_raining)
	player.restore_stamina()
	day_tint.color = Color(0.76, 0.84, 0.94, 1.0) if is_raining else Color(1.0, 1.0, 0.97, 1.0)
	Sfx.play("sleep")
	var note := ""
	if farm_grid.systems.is_festival_day(current_day):
		note = "FESTIVAL PANEN RAYA! Harga jual +50% & temui Pak Lurah untuk +300 Koin!"
		status_color = Config.COLORS["gold"]
	elif is_raining:
		note = "HUJAN TROPIS! Kebun tersiram otomatis & Arwana muncul!"
		status_color = Config.COLORS["water_blue"]
	else:
		note = "%d rempah tumbuh & misi harian baru tersedia!" % grown_count
		status_color = Config.COLORS["msg_ok"]
	status_msg = "Pagi Hari %d! %s" % [current_day, note]
	_sync_ui()
