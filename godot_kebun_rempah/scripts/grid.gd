class_name FarmGrid
extends Node2D
## grid.gd
## Peta desa Nusantara lengkap (1632x1056): Hutan Kayu, Peternakan, Kebun Rempah 10x8,
## Sumur Desa, Tungku Masak, Sungai Mancing + Jembatan, & Kebun Pohon Buah.

const WorldSystemsScript = preload("res://scripts/world_systems.gd")


class Tile:
	var is_tilled: bool = false
	var is_watered: bool = false
	var crop_id: Variant = null
	var growth_stage: int = 0

	func is_ready_to_harvest() -> bool:
		if crop_id == null:
			return false
		return growth_stage >= Config.CropDB[crop_id]["max_stage"]


var cols: int = Config.GRID_COLS
var rows: int = Config.GRID_ROWS
var tiles: Array = []
var target_tile: Vector2i = Vector2i(-1, -1)
var systems: WorldSystemsScript = null

var _tex: Dictionary = {}
var _anim_time: float = 0.0
var _world_objects: Node2D = null
var _crop_nodes: Array = []
var _sway_nodes: Array = []
var _static_obstacles: Array[Rect2] = []


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_load_textures()
	reset()


func _load_textures() -> void:
	var names := [
		"grass_0", "grass_1", "grass_2", "path_tile",
		"tile_grass", "tile_grass_1", "soil_dry", "soil_wet", "soil_dry_fill", "soil_wet_fill",
		"water_0", "water_1", "bridge_h", "rock_moss",
		"fence_h", "fence_v", "fence_post",
		"house_joglo", "shop_warung", "shipping_bin", "village_well", "kitchen_stove", "animal_barn",
		"banana_tree", "coconut_tree", "tropical_bush",
		"forest_tree", "tree_stump", "orchard_spot", "orchard_spot_wet",
		"fruit_stage_0", "fruit_stage_1", "fruit_stage_2", "fruit_tree_sapling",
		"mango_tree_grown", "mango_tree_ripe", "banana_tree_grown", "banana_tree_ripe",
		"river_fish_0", "river_fish_1",
		"chicken_0", "chicken_1", "cow_0", "cow_1",
		"ground_egg", "feed_trough_empty", "feed_trough_full", "icon_heart",
		"mbok_jamu_0", "mbok_jamu_1", "quest_board", "icon_arwana",
		"cat_0", "cat_1", "pak_lurah", "cave_arch", "ore_stone", "ore_iron", "ore_gold",
		"machine_coffee", "machine_jamu", "machine_cheese", "sprinkler",
		"icon_kopi_bubuk", "icon_jamu", "icon_keju",
		"crop_seed_0",
		"jahe_1", "jahe_2",
		"kunyit_1", "kunyit_2", "kunyit_3",
		"kopi_1", "kopi_2", "kopi_3", "kopi_4",
		"icon_egg", "icon_milk",
	]
	for n in names:
		_tex[n] = load("res://assets/%s.png" % n)


func setup_world_objects(world_objects: Node2D) -> Array[Rect2]:
	_world_objects = world_objects
	_static_obstacles.clear()
	_sway_nodes.clear()

	# 1. Kolisi pondasi bangunan, pagar kebun SOLID, pagar kandang SOLID, & sungai (jembatan bebas!)
	_static_obstacles.append(Config.HOUSE_COLLIDER)
	_static_obstacles.append(Config.STOVE_COLLIDER)
	_static_obstacles.append(Config.WELL_COLLIDER)
	_static_obstacles.append(Config.BIN_COLLIDER)
	_static_obstacles.append(Config.SHOP_COLLIDER)
	_static_obstacles.append(Config.BARN_COLLIDER)
	_static_obstacles.append(Rect2(Config.CAVE_RECT.position.x + 6, Config.CAVE_RECT.position.y + 6, Config.CAVE_RECT.size.x - 12, 54))
	# Pagar Kebun 10x8 SOLID (gerbang terbuka: Utara c=4..5, Barat r=3..4, Timur r=3..4)
	var gx: float = Config.GRID_OFFSET_X
	var gy: float = Config.GRID_OFFSET_Y
	var gw: float = cols * Config.TILE_SIZE
	var gh: float = rows * Config.TILE_SIZE
	var ts_f: float = Config.TILE_SIZE
	_static_obstacles.append(Rect2(gx - 12, gy - 12, 4.0 * ts_f + 12, 14))
	_static_obstacles.append(Rect2(gx + 6.0 * ts_f, gy - 12, 4.0 * ts_f + 12, 14))
	_static_obstacles.append(Rect2(gx - 12, gy + gh - 2, gw + 24, 14))
	_static_obstacles.append(Rect2(gx - 12, gy - 12, 14, 3.0 * ts_f + 12))
	_static_obstacles.append(Rect2(gx - 12, gy + 5.0 * ts_f, 14, 3.0 * ts_f + 12))
	_static_obstacles.append(Rect2(gx + gw - 2, gy - 12, 14, 3.0 * ts_f + 12))
	_static_obstacles.append(Rect2(gx + gw - 2, gy + 5.0 * ts_f, 14, 3.0 * ts_f + 12))
	# Pagar Kandang Peternakan SOLID (pintu masuk di sisi kanan atas)
	var pr: Rect2 = Config.PASTURE_RECT
	_static_obstacles.append(Rect2(pr.position.x - 6, pr.position.y, 12, pr.size.y))
	_static_obstacles.append(Rect2(pr.position.x - 6, pr.end.y - 6, pr.size.x + 12, 12))
	_static_obstacles.append(Rect2(pr.end.x - 6, pr.position.y + 96, 12, pr.size.y - 96))
	# Sungai (kecuali Jembatan)
	_static_obstacles.append(Rect2(Config.RIVER_X_START + 6, 0, Config.RIVER_X_END - Config.RIVER_X_START - 12, Config.BRIDGE_Y_START))
	_static_obstacles.append(Rect2(Config.RIVER_X_START + 6, Config.BRIDGE_Y_END, Config.RIVER_X_END - Config.RIVER_X_START - 12, Config.WORLD_HEIGHT - Config.BRIDGE_Y_END))

	# 2. Bangunan desa Y-Sorted
	_spawn_ysort_sprite("house_joglo", Vector2(Config.HOUSE_RECT.get_center().x, Config.HOUSE_RECT.end.y), Config.HOUSE_RECT.size)
	_spawn_ysort_sprite("kitchen_stove", Vector2(Config.STOVE_RECT.get_center().x, Config.STOVE_RECT.end.y), Config.STOVE_RECT.size)
	_spawn_ysort_sprite("village_well", Vector2(Config.WELL_RECT.get_center().x, Config.WELL_RECT.end.y), Config.WELL_RECT.size)
	_spawn_ysort_sprite("shipping_bin", Vector2(Config.BIN_RECT.get_center().x, Config.BIN_RECT.end.y), Config.BIN_RECT.size)
	_spawn_ysort_sprite("shop_warung", Vector2(Config.SHOP_RECT.get_center().x, Config.SHOP_RECT.end.y), Config.SHOP_RECT.size)
	_spawn_ysort_sprite("quest_board", Vector2(Config.QUEST_BOARD_RECT.get_center().x, Config.QUEST_BOARD_RECT.end.y), Config.QUEST_BOARD_RECT.size)
	_spawn_ysort_sprite("animal_barn", Vector2(Config.BARN_RECT.get_center().x, Config.BARN_RECT.end.y), Config.BARN_RECT.size)
	_spawn_ysort_sprite("cave_arch", Vector2(Config.CAVE_RECT.get_center().x, Config.CAVE_RECT.end.y), Config.CAVE_RECT.size)

	# 3. Dekorasi Pohon Kelapa Nusantara di pinggiran desa & seberang sungai
	for pos in [
		Vector2(560, 880), Vector2(880, 885), Vector2(1015, 290), Vector2(1020, 745),
		Vector2(1545, 180), Vector2(1560, 860), Vector2(1290, 895),
	]:
		var sp := _spawn_ysort_sprite("coconut_tree", pos, Vector2(96, 132))
		_sway_nodes.append({"node": sp, "phase": pos.x * 0.02 + pos.y * 0.01, "amp": 0.045})
		_static_obstacles.append(Rect2(pos.x - 14, pos.y - 20, 28, 20))

	# Semak tropis & batu kali pemanis
	for pos in [
		Vector2(445, 830), Vector2(720, 855), Vector2(1005, 625),
		Vector2(1285, 210), Vector2(1545, 560), Vector2(1410, 830),
	]:
		_spawn_ysort_sprite("tropical_bush", pos, Vector2(44, 44))
	for pos in [Vector2(490, 760), Vector2(1042, 360), Vector2(1042, 690), Vector2(1265, 760)]:
		_spawn_ysort_sprite("rock_moss", pos, Vector2(38, 38))

	# 4. Pool Sprite2D tanaman rempah 10x8
	_crop_nodes.clear()
	for r in range(rows):
		var row_nodes: Array = []
		for c in range(cols):
			var sp := Sprite2D.new()
			sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			sp.centered = false
			sp.visible = false
			var base_x: float = Config.GRID_OFFSET_X + c * Config.TILE_SIZE
			var base_y: float = Config.GRID_OFFSET_Y + r * Config.TILE_SIZE + Config.TILE_SIZE - 4.0
			sp.position = Vector2(base_x, base_y)
			sp.scale = Vector2(3.0, 3.0)
			sp.offset = Vector2(0.0, -18.5)
			_world_objects.add_child(sp)
			row_nodes.append(sp)
		_crop_nodes.append(row_nodes)

	# 5. Inisialisasi Hutan, Peternakan, & Kebun Buah
	systems = WorldSystemsScript.new()
	systems.init_systems(world_objects, _tex)

	_refresh_crop_nodes()
	return _static_obstacles


func _spawn_ysort_sprite(tex_key: String, foot_pos: Vector2, draw_size: Vector2) -> Sprite2D:
	var tex: Texture2D = _tex[tex_key]
	var sp := Sprite2D.new()
	sp.texture = tex
	sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sp.centered = false
	sp.position = foot_pos
	sp.scale = Vector2(draw_size.x / float(tex.get_width()), draw_size.y / float(tex.get_height()))
	sp.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height())
	_world_objects.add_child(sp)
	return sp


func _process(delta: float) -> void:
	_anim_time += delta
	for item in _sway_nodes:
		var sp: Sprite2D = item["node"]
		sp.skew = sin(_anim_time * 1.7 + float(item["phase"])) * float(item["amp"])
	if not _crop_nodes.is_empty():
		for r in range(rows):
			for c in range(cols):
				var sp: Sprite2D = _crop_nodes[r][c]
				if sp.visible:
					sp.skew = sin(_anim_time * 2.2 + float(c) * 0.7 + float(r) * 0.4) * 0.045
	if int(_anim_time * 4.0) != int((_anim_time - delta) * 4.0):
		queue_redraw()


func reset() -> void:
	tiles.clear()
	for r in range(rows):
		var row_arr: Array = []
		for c in range(cols):
			row_arr.append(Tile.new())
		tiles.append(row_arr)
	if systems != null:
		systems.reset()
	_refresh_crop_nodes()
	queue_redraw()


func _refresh_crop_nodes() -> void:
	if _crop_nodes.is_empty():
		return
	for r in range(rows):
		for c in range(cols):
			var tile: Tile = tiles[r][c]
			var sp: Sprite2D = _crop_nodes[r][c]
			if tile.crop_id == null:
				sp.visible = false
			else:
				var tex_key := "crop_seed_0"
				if tile.growth_stage > 0:
					var max_st: int = Config.CropDB[tile.crop_id]["max_stage"]
					tex_key = "%s_%d" % [tile.crop_id, mini(tile.growth_stage, max_st)]
				sp.texture = _tex[tex_key]
				sp.visible = true


func get_tile_center(col: int, row: int) -> Vector2:
	return Vector2(
		Config.GRID_OFFSET_X + col * Config.TILE_SIZE + Config.TILE_SIZE * 0.5,
		Config.GRID_OFFSET_Y + row * Config.TILE_SIZE + Config.TILE_SIZE * 0.5
	)


func is_valid_pos(col: int, row: int) -> bool:
	return col >= 0 and col < cols and row >= 0 and row < rows


func get_tile(col: int, row: int) -> Tile:
	if not is_valid_pos(col, row):
		return null
	return tiles[row][col]


func set_target_tile(pos: Vector2i) -> void:
	if target_tile != pos:
		target_tile = pos
		queue_redraw()


func till(col: int, row: int) -> Dictionary:
	var tile: Tile = get_tile(col, row)
	if tile == null:
		return {"ok": false, "msg": "Target di luar area kebun."}
	if tile.crop_id != null:
		return {"ok": false, "msg": "Ada tanaman di petak ini!"}
	if tile.is_tilled:
		return {"ok": false, "msg": "Tanah sudah dicangkul."}
	tile.is_tilled = true
	queue_redraw()
	return {"ok": true, "msg": "Tanah berhasil dicangkul."}


func plant(col: int, row: int, crop_id: String) -> Dictionary:
	var tile: Tile = get_tile(col, row)
	if tile == null:
		return {"ok": false, "msg": "Target di luar area kebun."}
	if not Config.CropDB.has(crop_id):
		return {"ok": false, "msg": "Bibit pohon buah ditanam di Kebun Buah (timur jembatan)!"}
	if not tile.is_tilled:
		return {"ok": false, "msg": "Cangkul tanah dulu [1] sebelum menanam!"}
	if tile.crop_id != null:
		return {"ok": false, "msg": "Petak ini sudah ada tanamannya."}
	tile.crop_id = crop_id
	tile.growth_stage = 0
	_refresh_crop_nodes()
	queue_redraw()
	return {"ok": true, "msg": "Menanam bibit %s." % Config.CropDB[crop_id]["name"]}


func water(col: int, row: int) -> Dictionary:
	var tile: Tile = get_tile(col, row)
	if tile == null:
		return {"ok": false, "msg": "Target di luar area kebun."}
	if not tile.is_tilled:
		return {"ok": false, "msg": "Cangkul tanah dulu sebelum menyiram."}
	if tile.is_watered:
		return {"ok": false, "msg": "Petak ini sudah disiram hari ini."}
	tile.is_watered = true
	queue_redraw()
	return {"ok": true, "msg": "Petak berhasil disiram."}


func harvest(col: int, row: int) -> Dictionary:
	var tile: Tile = get_tile(col, row)
	if tile == null:
		return {"crop_id": null, "msg": "Target di luar area kebun."}
	if tile.crop_id == null:
		return {"crop_id": null, "msg": "Tidak ada tanaman untuk dipanen."}
	if not tile.is_ready_to_harvest():
		var crop: Dictionary = Config.CropDB[tile.crop_id]
		return {"crop_id": null, "msg": "%s belum matang (%d/%d)." % [crop["name"], tile.growth_stage, crop["max_stage"]]}
	var harvested_id: String = tile.crop_id
	tile.is_tilled = true
	tile.crop_id = null
	tile.growth_stage = 0
	_refresh_crop_nodes()
	queue_redraw()
	return {"crop_id": harvested_id, "msg": "Panen %s berhasil! Masuk inventory." % Config.CropDB[harvested_id]["name"]}


func water_all_tilled() -> void:
	## Saat hujan tropis, seluruh petak kebun yang sudah dicangkul otomatis tersiram gratis!
	for r in range(rows):
		for c in range(cols):
			if tiles[r][c].is_tilled:
				tiles[r][c].is_watered = true
	queue_redraw()


func apply_sprinklers() -> void:
	## Sprinkler Bambu menyiram otomatis area 3x3 di sekitar (2,2) dan (7,5) setiap pagi!
	if systems == null or not systems.sprinklers_unlocked:
		return
	for center in [Vector2i(2, 2), Vector2i(7, 5)]:
		for dr in range(-1, 2):
			for dc in range(-1, 2):
				var t: Tile = get_tile(center.x + dc, center.y + dr)
				if t != null and t.is_tilled:
					t.is_watered = true
	queue_redraw()


func next_day(next_day_num: int = 2, is_raining_today: bool = false) -> int:
	var grown_count: int = 0
	for r in range(rows):
		for c in range(cols):
			var tile: Tile = tiles[r][c]
			if tile.crop_id != null and tile.is_watered:
				var max_stage: int = Config.CropDB[tile.crop_id]["max_stage"]
				if tile.growth_stage < max_stage:
					tile.growth_stage += 1
					grown_count += 1
			tile.is_watered = is_raining_today and tile.is_tilled
	if systems != null:
		systems.next_day(next_day_num)
	apply_sprinklers()
	_refresh_crop_nodes()
	queue_redraw()
	return grown_count


func _draw() -> void:
	_draw_world_ground()
	_draw_river_and_bridge()
	_draw_pasture_and_orchard_ground()
	_draw_paths_and_labels()
	_draw_bamboo_fence()
	_draw_farm_tiles_autotiled()
	_draw_ready_indicators()
	_draw_target_highlight()


func _draw_world_ground() -> void:
	var ts: int = Config.TILE_SIZE
	for y in range(0, Config.WORLD_HEIGHT, ts):
		for x in range(0, Config.WORLD_WIDTH, ts):
			var gx_i: int = x / ts
			var gy_i: int = y / ts
			var h_val: int = (gx_i * 7 + gy_i * 17 + (gx_i ^ gy_i) * 3) % 11
			var g_key := "grass_2" if h_val == 0 else ("grass_1" if h_val % 2 == 0 else "grass_0")
			draw_texture_rect(_tex[g_key], Rect2(x, y, ts, ts), false)


func _draw_river_and_bridge() -> void:
	var w_key := "water_0" if int(_anim_time * 2.0) % 2 == 0 else "water_1"
	var ts: int = Config.TILE_SIZE
	draw_rect(Rect2(Config.RIVER_X_START - 6, 0, Config.RIVER_X_END - Config.RIVER_X_START + 12, Config.WORLD_HEIGHT), Color8(136, 102, 62), true)
	for y in range(0, Config.WORLD_HEIGHT, ts):
		for x in range(Config.RIVER_X_START, Config.RIVER_X_END, ts):
			draw_texture_rect(_tex[w_key], Rect2(x, y, ts, ts), false)
	for bx in range(Config.RIVER_X_START - 12, Config.RIVER_X_END + 12, ts):
		for by in range(Config.BRIDGE_Y_START, Config.BRIDGE_Y_END, ts):
			draw_texture_rect(_tex["bridge_h"], Rect2(bx, by, ts, ts), false)

	# Ikan-ikan berenang di Sungai Nusantara!
	var rfk := "river_fish_%d" % (int(_anim_time * 3.0) % 2)
	for fi in range(4):
		var base_y: float = [220.0, 355.0, 610.0, 775.0][fi]
		var fx: float = float(Config.RIVER_X_START + 42) + sin(_anim_time * 1.1 + float(fi) * 1.9) * 32.0
		var fy: float = base_y + cos(_anim_time * 0.9 + float(fi) * 1.3) * 18.0
		draw_texture_rect(_tex[rfk], Rect2(fx - 16, fy - 12, 32, 24), false)


func _draw_pasture_and_orchard_ground() -> void:
	## Area rumput kandang ternak + pagar kandang + petak lubang tanam Kebun Buah.
	var pr: Rect2 = Config.PASTURE_RECT
	draw_rect(pr, Color8(122, 166, 78, 120), true)
	# Pagar kandang (terbuka di sisi kanan atas agar mudah keluar masuk)
	for px in range(int(pr.position.x), int(pr.end.x), 48):
		draw_texture_rect(_tex["fence_h"], Rect2(px, pr.end.y - 6, 48, 12), false)
	for py in range(int(pr.position.y), int(pr.end.y), 48):
		draw_texture_rect(_tex["fence_v"], Rect2(pr.position.x - 6, py, 12, 48), false)
		if py > pr.position.y + 80:
			draw_texture_rect(_tex["fence_v"], Rect2(pr.end.x - 6, py, 12, 48), false)

	# Palung Pakan Jerami di dalam kandang (Harvest Moon)
	if systems != null:
		var t_key := "feed_trough_full" if systems.feed_trough_filled else "feed_trough_empty"
		draw_texture_rect(_tex[t_key], Config.TROUGH_RECT, false)
		_draw_nameplate(Config.TROUGH_RECT, "Palung Pakan")

	# Lubang tanam pohon buah (Orchard) di timur seberang jembatan + label fase & sisa hari panen!
	if systems != null:
		for o in systems.orchard_spots:
			var p: Vector2 = o["pos"]
			var skey := "orchard_spot_wet" if o.get("watered", false) else "orchard_spot"
			draw_texture_rect(_tex[skey], Rect2(p.x - 26, p.y - 18, 52, 34), false)
			var lbl := "Kosong [T/Y]"
			if o["tree_type"] != "":
				var gd: int = int(o["grow_days"])
				var age: int = int(o["age"])
				if o["has_fruit"]:
					lbl = "PANEN! [4]"
				elif age < gd:
					var st_name: String = systems.get_orchard_stage_name(o)
					lbl = "%s (%d hr)" % [st_name, gd - age]
				else:
					lbl = "Buah: %d hr" % maxi(1, int(o["regrow_fruit"]))
			_draw_nameplate(Rect2(p.x - 42, p.y - 6, 84, 16), lbl)


func _draw_paths_and_labels() -> void:
	var ts: int = Config.TILE_SIZE
	for px in range(400, 1060, ts):
		draw_texture_rect(_tex["path_tile"], Rect2(px, 226, ts, 46), false)
	for px in range(948, Config.RIVER_X_START, ts):
		draw_texture_rect(_tex["path_tile"], Rect2(px, 460, ts, 48), false)
	for px in range(360, 444, ts):
		draw_texture_rect(_tex["path_tile"], Rect2(px, 460, ts, 48), false)

	_draw_nameplate(Config.HOUSE_RECT, "[N] Rumah")
	_draw_nameplate(Config.STOVE_RECT, "[C] Masak")
	_draw_nameplate(Config.WELL_RECT, "Sumur Air")
	_draw_nameplate(Config.BIN_RECT, "[J] Jual")
	_draw_nameplate(Config.SHOP_RECT, "[B] Warung")
	_draw_nameplate(Config.QUEST_BOARD_RECT, "Misi [P]")
	_draw_nameplate(Config.BARN_RECT, "Peternakan [4]")

	# Papan penunjuk area Tambang, Hutan, Artisan, Sungai Mancing, & Kebun Buah
	_draw_zone_sign(Vector2(202, 18), "TAMBANG [7] Beliung")
	_draw_zone_sign(Vector2(215, 204), "HUTAN [5] Kapak")
	_draw_zone_sign(Vector2(382, 266), "ARTISAN")
	_draw_zone_sign(Vector2(1152, 412), "SUNGAI [6] Pancing")
	_draw_zone_sign(Vector2(1405, 224), "KEBUN BUAH [T/Y] Tanam")

	# Lampion & Umbul-umbul Festival Panen Raya (Hari ke-5 & kelipatan 5)!
	if systems != null and is_instance_valid(systems.lurah_node) and systems.lurah_node.visible:
		draw_line(Vector2(390, 266), Vector2(1070, 266), Color8(230, 190, 90), 2.0)
		for lx in range(420, 1060, 64):
			var lcol: Color = Color8(232, 54, 48) if ((lx / 64) % 2 == 0) else Color8(255, 214, 64)
			draw_rect(Rect2(lx - 6, 268, 12, 14), lcol, true)
			draw_rect(Rect2(lx - 6, 268, 12, 14), Color8(64, 24, 16), false, 1.0)
		_draw_nameplate(Rect2(systems.lurah_pos.x - 45, systems.lurah_pos.y - 12, 90, 16), "Pak Lurah")


func _draw_nameplate(rect: Rect2, label: String) -> void:
	var font: Font = ThemeDB.fallback_font
	var tw: float = font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
	var pw: float = maxf(rect.size.x - 12.0, tw + 14.0)
	var plate := Rect2(rect.get_center().x - pw * 0.5, rect.end.y + 2, pw, 17)
	draw_rect(plate, Config.COLORS["nameplate_bg"], true)
	draw_rect(plate, Config.COLORS["hud_border"], false, 1.0)
	var tx: float = plate.position.x + (plate.size.x - tw) * 0.5
	var ty: float = plate.position.y + (plate.size.y + font.get_ascent(11) - font.get_descent(11)) * 0.5
	draw_string(font, Vector2(tx, ty), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Config.COLORS["text_light"])


func _draw_zone_sign(center: Vector2, label: String) -> void:
	var font: Font = ThemeDB.fallback_font
	var tw: float = font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	var plate := Rect2(center.x - tw * 0.5 - 10, center.y - 10, tw + 20, 20)
	draw_rect(plate, Config.COLORS["hud_bg"], true)
	draw_rect(plate, Config.COLORS["gold"], false, 1.0)
	var ty: float = plate.position.y + (plate.size.y + font.get_ascent(12) - font.get_descent(12)) * 0.5
	draw_string(font, Vector2(plate.position.x + 10, ty), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Config.COLORS["gold"])


func _draw_bamboo_fence() -> void:
	var gx: float = Config.GRID_OFFSET_X
	var gy: float = Config.GRID_OFFSET_Y
	var gw: float = cols * Config.TILE_SIZE
	var gh: float = rows * Config.TILE_SIZE
	for c in range(cols):
		var fx: float = gx + c * Config.TILE_SIZE
		if c != 4 and c != 5:
			draw_texture_rect(_tex["fence_h"], Rect2(fx, gy - 12, Config.TILE_SIZE, 14), false)
		draw_texture_rect(_tex["fence_h"], Rect2(fx, gy + gh - 2, Config.TILE_SIZE, 14), false)
	for r in range(rows):
		var fy: float = gy + r * Config.TILE_SIZE
		if r != 3 and r != 4:
			draw_texture_rect(_tex["fence_v"], Rect2(gx - 12, fy, 14, Config.TILE_SIZE), false)
			draw_texture_rect(_tex["fence_v"], Rect2(gx + gw - 2, fy, 14, Config.TILE_SIZE), false)


func _draw_farm_tiles_autotiled() -> void:
	for r in range(rows):
		for c in range(cols):
			var tile: Tile = tiles[r][c]
			var rect := Rect2(Config.GRID_OFFSET_X + c * Config.TILE_SIZE, Config.GRID_OFFSET_Y + r * Config.TILE_SIZE, Config.TILE_SIZE, Config.TILE_SIZE)
			if not tile.is_tilled:
				var g_key := "tile_grass_1" if ((c * 7 + r * 11) % 3 == 0) else "tile_grass"
				draw_texture_rect(_tex[g_key], rect, false)
				continue

			var fill_key := "soil_wet_fill" if tile.is_watered else "soil_dry_fill"
			draw_texture_rect(_tex[fill_key], rect, false)
			var border_dark: Color = Color8(58, 34, 16) if tile.is_watered else Color8(116, 70, 36)
			var border_hi: Color = Color8(118, 76, 44) if tile.is_watered else Color8(204, 144, 92)
			var up_tilled: bool = is_valid_pos(c, r - 1) and tiles[r - 1][c].is_tilled
			var down_tilled: bool = is_valid_pos(c, r + 1) and tiles[r + 1][c].is_tilled
			var left_tilled: bool = is_valid_pos(c - 1, r) and tiles[r][c - 1].is_tilled
			var right_tilled: bool = is_valid_pos(c + 1, r) and tiles[r][c + 1].is_tilled

			if not up_tilled:
				draw_rect(Rect2(rect.position.x, rect.position.y, rect.size.x, 3), border_dark, true)
				draw_rect(Rect2(rect.position.x + 2, rect.position.y + 3, rect.size.x - 4, 2), border_hi, true)
			if not down_tilled:
				draw_rect(Rect2(rect.position.x, rect.end.y - 3, rect.size.x, 3), border_dark, true)
			if not left_tilled:
				draw_rect(Rect2(rect.position.x, rect.position.y, 3, rect.size.y), border_dark, true)
			if not right_tilled:
				draw_rect(Rect2(rect.end.x - 3, rect.position.y, 3, rect.size.y), border_dark, true)


func _draw_ready_indicators() -> void:
	var pulse: float = 1.5 if int(_anim_time * 3.0) % 2 == 0 else 0.0
	for r in range(rows):
		for c in range(cols):
			if tiles[r][c].is_ready_to_harvest():
				var sx: float = Config.GRID_OFFSET_X + c * Config.TILE_SIZE + Config.TILE_SIZE - 9.0
				var sy: float = Config.GRID_OFFSET_Y + r * Config.TILE_SIZE + 8.0 - pulse
				draw_rect(Rect2(sx - 4, sy - 1, 9, 3), Config.COLORS["ready_star"], true)
				draw_rect(Rect2(sx - 1, sy - 4, 3, 9), Config.COLORS["ready_star"], true)
				draw_rect(Rect2(sx - 1, sy - 1, 3, 3), Color.WHITE, true)

	# Sprinkler Bambu aktif di tengah petak (2,2) & (7,5)
	if systems != null and systems.sprinklers_unlocked:
		for sc in [Vector2i(2, 2), Vector2i(7, 5)]:
			var cp := get_tile_center(sc.x, sc.y)
			draw_texture_rect(_tex["sprinkler"], Rect2(cp.x - 16, cp.y - 18, 32, 32), false)
			var ang: float = _anim_time * 5.0
			draw_circle(cp + Vector2(cos(ang), sin(ang)) * 14.0, 2.5, Config.COLORS["water_blue"])
			draw_circle(cp - Vector2(cos(ang), sin(ang)) * 14.0, 2.5, Config.COLORS["water_blue"])

	# Indikator Harvest Moon di atas ternak & mesin artisan:
	# - Botol Susu melayang di atas Sapi yang siap diperah!
	# - Hati merah kecil di atas ternak yang sudah kenyang/dirawat hari ini!
	# - Kilau kecil di atas telur ayam di sarang & pohon buah matang!
	if systems != null:
		for a in systems.animals:
			var ap: Vector2 = a["pos"]
			if a["kind"] == "cow" and a["can_milk"]:
				draw_texture_rect(_tex["icon_milk"], Rect2(ap.x - 10, ap.y - 62 - pulse, 20, 20), false)
			elif a["fed_today"]:
				draw_texture_rect(_tex["icon_heart"], Rect2(ap.x - 7, ap.y - 54 - pulse, 14, 14), false)
		for e in systems.ground_eggs:
			var ep: Vector2 = e["pos"]
			draw_rect(Rect2(ep.x + 8, ep.y - 26 - pulse, 5, 2), Config.COLORS["ready_star"], true)
			draw_rect(Rect2(ep.x + 9, ep.y - 28 - pulse, 2, 5), Config.COLORS["ready_star"], true)
		for o in systems.orchard_spots:
			if o["has_fruit"]:
				var op: Vector2 = o["pos"]
				draw_rect(Rect2(op.x + 22, op.y - 88 - pulse, 9, 3), Config.COLORS["ready_star"], true)
				draw_rect(Rect2(op.x + 25, op.y - 91 - pulse, 3, 9), Config.COLORS["ready_star"], true)
		# Ikon produk matang di atas Mesin Artisan!
		for m in systems.artisan_machines:
			var mp: Vector2 = m["pos"]
			if m["ready"]:
				var ikey: String = Config.ItemDB[m["output"]]["icon"]
				draw_texture_rect(_tex[ikey], Rect2(mp.x - 10, mp.y - 72 - pulse, 20, 20), false)
			elif m["working"]:
				draw_rect(Rect2(mp.x - 16, mp.y - 60, 32, 5), Color8(38, 22, 12), true)
				var prog: float = clampf(1.0 - float(m["hours_left"]) / 1.5, 0.0, 1.0)
				draw_rect(Rect2(mp.x - 15, mp.y - 59, 30.0 * prog, 3), Config.COLORS["gold"], true)
		# Tanda seru kuning di atas Mbok Jamu / Papan Misi jika misi harian belum selesai!
		if not systems.quest_completed:
			var np: Vector2 = systems.npc_pos
			draw_rect(Rect2(np.x - 3, np.y - 68 - pulse, 6, 10), Config.COLORS["gold"], true)
			draw_rect(Rect2(np.x - 3, np.y - 56 - pulse, 6, 4), Config.COLORS["gold"], true)


func _draw_target_highlight() -> void:
	if not is_valid_pos(target_tile.x, target_tile.y):
		return
	var r := Rect2(Config.GRID_OFFSET_X + target_tile.x * Config.TILE_SIZE, Config.GRID_OFFSET_Y + target_tile.y * Config.TILE_SIZE, Config.TILE_SIZE, Config.TILE_SIZE)
	var c_len: float = 12.0
	var col: Color = Config.COLORS["highlight"]
	var shd: Color = Config.COLORS["highlight_shadow"]
	for item in [
		[r.position, Vector2(c_len, 0), Vector2(0, c_len)],
		[Vector2(r.end.x, r.position.y), Vector2(-c_len, 0), Vector2(0, c_len)],
		[Vector2(r.position.x, r.end.y), Vector2(c_len, 0), Vector2(0, -c_len)],
		[r.end, Vector2(-c_len, 0), Vector2(0, -c_len)],
	]:
		var pt: Vector2 = item[0]
		var vx: Vector2 = item[1]
		var vy: Vector2 = item[2]
		draw_line(pt + Vector2(0, 1), pt + vx + Vector2(0, 1), shd, 3.0)
		draw_line(pt + Vector2(1, 0), pt + vy + Vector2(1, 0), shd, 3.0)
		draw_line(pt, pt + vx, col, 3.0)
		draw_line(pt, pt + vy, col, 3.0)
