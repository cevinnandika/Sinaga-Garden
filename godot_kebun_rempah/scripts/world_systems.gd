class_name WorldSystems
extends RefCounted
## world_systems.gd
## Sistem lingkungan desa ala Harvest Moon & Stardew Valley:
## 1. Hutan Kayu (tebang pohon pakai Kapak [5])
## 2. Peternakan Harvest Moon:
##    - Ayam Kampung bertelur fisik di sarang tanah (ground_eggs) yang bisa dipungut!
##    - Sapi Desa bisa diperah susunya tiap pagi + sistem Hati (1-3 ♥) meningkatkan hasil!
##    - Palung Pakan (isi jerami untuk beri makan semua ternak sekaligus) & Beli Ternak baru!
## 3. Kebun Pohon Buah / Orchard (tanam & panen buah Mangga/Pisang berulang)
## 4. Mini-game Memancing di Sungai / Jembatan ([6] Pancing)

var forest_trees: Array = []
var animals: Array = []
var ground_eggs: Array = []
var orchard_spots: Array = []
var mine_rocks: Array = []
var artisan_machines: Array = []
var feed_trough_filled: bool = false
var barn_upgraded: bool = false
var sprinklers_unlocked: bool = false

# Kucing Oren Peliharaan Setia
var cat_pos: Vector2 = Vector2(615, 340)
var cat_node: Sprite2D = null
var cat_gift_today: bool = false

# NPC Mbok Jamu, Pak Lurah (Festival Hari ke-5), & Misi Harian
var npc_pos: Vector2 = Vector2(860, 252)
var npc_dir: float = -1.0
var npc_node: Sprite2D = null
var lurah_pos: Vector2 = Vector2(655, 252)
var lurah_node: Sprite2D = null
var festival_claimed: bool = false
var active_quest: Dictionary = {}
var quest_completed: bool = false

# State mini-game memancing
var fishing_active: bool = false
var fish_pos: Vector2 = Vector2.ZERO
var fish_cursor: float = 0.0
var fish_dir: float = 1.0
var fish_zone_start: float = 0.36
var fish_zone_end: float = 0.64

var _world_objects: Node2D = null
var _tex: Dictionary = {}
var _anim_time: float = 0.0


func init_systems(world_objects: Node2D, tex: Dictionary) -> void:
	_world_objects = world_objects
	_tex = tex
	reset()


func reset() -> void:
	_clear_nodes()
	fishing_active = false
	feed_trough_filled = false
	barn_upgraded = false
	sprinklers_unlocked = false
	festival_claimed = false
	cat_gift_today = false

	npc_pos = Vector2(860, 252)
	npc_dir = -1.0
	npc_node = _make_sprite("mbok_jamu_0", npc_pos, Vector2(38, 56))
	lurah_node = _make_sprite("pak_lurah", lurah_pos, Vector2(38, 56))
	lurah_node.visible = false
	cat_pos = Vector2(615, 340)
	cat_node = _make_sprite("cat_0", cat_pos, Vector2(34, 34))
	pick_daily_quest(1)

	# 0. AREA TAMBANG BATU & BIJIH (Utara Hutan)
	var rock_defs := [
		{"pos": Vector2(88, 128), "kind": "stone"},
		{"pos": Vector2(150, 140), "kind": "iron"},
		{"pos": Vector2(215, 134), "kind": "gold"},
		{"pos": Vector2(280, 128), "kind": "iron"},
		{"pos": Vector2(342, 140), "kind": "stone"},
		{"pos": Vector2(120, 168), "kind": "iron"},
		{"pos": Vector2(260, 168), "kind": "gold"},
	]
	for rd in rock_defs:
		var sp := _make_sprite("ore_%s" % rd["kind"], rd["pos"], Vector2(44, 40))
		mine_rocks.append({"pos": rd["pos"], "kind": rd["kind"], "hp": 2, "broken": false, "shake": 0.0, "node": sp})

	# 0B. MESIN PENGOLAH ARTISAN (Teras Barat Kebun)
	var mach_defs := [
		{"id": "coffee", "name": "Gilingan Kopi", "tex": "machine_coffee", "pos": Vector2(404, 326), "in": "kopi", "out": "kopi_bubuk"},
		{"id": "jamu", "name": "Tong Jamu", "tex": "machine_jamu", "pos": Vector2(404, 388), "in": "jahe", "out": "jamu_botol"},
		{"id": "cheese", "name": "Alat Keju", "tex": "machine_cheese", "pos": Vector2(404, 450), "in": "susu", "out": "keju"},
	]
	for md in mach_defs:
		var sp := _make_sprite(md["tex"], md["pos"], Vector2(44, 52))
		artisan_machines.append({
			"id": md["id"], "name": md["name"], "pos": md["pos"],
			"input": md["in"], "output": md["out"],
			"working": false, "ready": false, "hours_left": 0.0, "node": sp,
		})

	# 1. HUTAN KAYU (8 Pohon Jati di Barat Laut peta, di bawah tebing Tambang)
	for p in [
		Vector2(108, 240), Vector2(218, 232), Vector2(325, 252),
		Vector2(105, 345), Vector2(215, 355), Vector2(315, 380),
		Vector2(125, 462), Vector2(255, 478),
	]:
		var sp := _make_sprite("forest_tree", p, Vector2(90, 124))
		forest_trees.append({"pos": p, "hp": 3, "max_hp": 3, "is_cut": false, "regrow_days": 0, "shake": 0.0, "node": sp})

	# 2. PETERNAKAN HARVEST MOON (2 Ayam Kampung + 2 Sapi Desa)
	_add_animal_entry("chicken", Vector2(160, 760), false, 1)
	_add_animal_entry("chicken", Vector2(285, 790), false, 1)
	_add_animal_entry("cow", Vector2(185, 865), true, 1)
	_add_animal_entry("cow", Vector2(315, 875), true, 1)

	# 2 Telur fisik sudah bertelur di sarang Hari ke-1 supaya langsung bisa dipungut!
	_spawn_ground_egg(Vector2(215, 745), 1)
	_spawn_ground_egg(Vector2(318, 748), 1)

	# 3. KEBUN POHON BUAH / ORCHARD (6 petak di timur seberang jembatan — 5 fase pertumbuhan!)
	for od in [
		{"pos": Vector2(1335, 320), "type": "mangga_tree", "age": 4, "has_fruit": true},
		{"pos": Vector2(1475, 320), "type": "pisang_tree", "age": 2, "has_fruit": false},
		{"pos": Vector2(1335, 480), "type": "mangga_tree", "age": 1, "has_fruit": false},
		{"pos": Vector2(1475, 480), "type": "pisang_tree", "age": 0, "has_fruit": false},
		{"pos": Vector2(1335, 640), "type": "", "age": 0, "has_fruit": false},
		{"pos": Vector2(1475, 640), "type": "", "age": 0, "has_fruit": false},
	]:
		var sp := _make_sprite("fruit_stage_0", od["pos"], Vector2(88, 110))
		var ttype: String = od["type"]
		var gd: int = int(Config.TreeSeedDB[ttype]["grow_days"]) if ttype != "" else 4
		var rd: int = int(Config.TreeSeedDB[ttype]["regrow_days"]) if ttype != "" else 3
		var spot := {
			"pos": od["pos"], "tree_type": ttype, "age": int(od["age"]),
			"grow_days": gd, "regrow_days": rd, "watered": false,
			"has_fruit": bool(od["has_fruit"]), "regrow_fruit": 0, "node": sp,
		}
		_sync_orchard_sprite(spot)
		orchard_spots.append(spot)


func _add_animal_entry(kind: String, pos: Vector2, can_milk_now: bool, start_hearts: int = 1) -> void:
	var sz := Vector2(36, 36) if kind == "chicken" else Vector2(56, 46)
	var sp := _make_sprite("%s_0" % kind, pos, sz)
	animals.append({
		"kind": kind,
		"name": "Ayam Kampung" if kind == "chicken" else "Sapi Desa",
		"pos": pos,
		"vel": Vector2.ZERO,
		"move_timer": randf_range(0.6, 2.0),
		"fed_today": false,
		"petted_today": false,
		"can_milk": can_milk_now if kind == "cow" else false,
		"hearts": start_hearts,
		"node": sp,
		"phase": float(animals.size()) * 1.4,
	})


func _spawn_ground_egg(pos: Vector2, qty: int = 1) -> void:
	var bounds := Config.PASTURE_RECT.grow(-30.0)
	var p := pos.clamp(bounds.position, bounds.end)
	# Jangan menumpuk persis di atas palung pakan
	if Config.TROUGH_RECT.grow(16.0).has_point(p):
		p.y = Config.TROUGH_RECT.end.y + 28.0
	var sp := _make_sprite("ground_egg", p, Vector2(30, 30))
	ground_eggs.append({"pos": p, "qty": qty, "node": sp})


func _clear_nodes() -> void:
	for t in forest_trees:
		if is_instance_valid(t["node"]):
			t["node"].queue_free()
	for a in animals:
		if is_instance_valid(a["node"]):
			a["node"].queue_free()
	for e in ground_eggs:
		if is_instance_valid(e["node"]):
			e["node"].queue_free()
	for o in orchard_spots:
		if is_instance_valid(o["node"]):
			o["node"].queue_free()
	for r in mine_rocks:
		if is_instance_valid(r["node"]):
			r["node"].queue_free()
	for m in artisan_machines:
		if is_instance_valid(m["node"]):
			m["node"].queue_free()
	if is_instance_valid(npc_node):
		npc_node.queue_free()
	if is_instance_valid(lurah_node):
		lurah_node.queue_free()
	if is_instance_valid(cat_node):
		cat_node.queue_free()
	npc_node = null
	lurah_node = null
	cat_node = null
	forest_trees.clear()
	animals.clear()
	ground_eggs.clear()
	orchard_spots.clear()
	mine_rocks.clear()
	artisan_machines.clear()


func _make_sprite(tex_key: String, foot_pos: Vector2, draw_size: Vector2) -> Sprite2D:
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


func get_orchard_stage_name(spot: Dictionary) -> String:
	if spot["tree_type"] == "":
		return "Kosong"
	var age: int = int(spot["age"])
	var gd: int = maxi(1, int(spot["grow_days"]))
	if age >= gd:
		return "Berbuah!" if spot["has_fruit"] else "Dewasa"
	if age == 0:
		return "Bibit"
	if float(age) / float(gd) < 0.5:
		return "Tunas"
	return "Remaja"


func _sync_orchard_sprite(spot: Dictionary) -> void:
	var sp: Sprite2D = spot["node"]
	if spot["tree_type"] == "":
		sp.visible = false
		return
	sp.visible = true
	var age: int = int(spot["age"])
	var gd: int = maxi(1, int(spot["grow_days"]))
	var key := "fruit_stage_0"
	if age >= gd:
		if spot["tree_type"] == "mangga_tree":
			key = "mango_tree_ripe" if spot["has_fruit"] else "mango_tree_grown"
		else:
			key = "banana_tree_ripe" if spot["has_fruit"] else "banana_tree_grown"
	elif age == 0:
		key = "fruit_stage_0"
	elif float(age) / float(gd) < 0.5:
		key = "fruit_stage_1"
	else:
		key = "fruit_stage_2"
	sp.texture = _tex[key]
	var tex: Texture2D = _tex[key]
	sp.scale = Vector2(88.0 / float(tex.get_width()), 110.0 / float(tex.get_height()))
	sp.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height())


func count_animals(kind: String) -> int:
	var c: int = 0
	for a in animals:
		if a["kind"] == kind:
			c += 1
	return c


func get_animal_cap(kind: String) -> int:
	var base_cap: int = int(Config.AnimalShopDB[kind]["max_count"])
	return base_cap + (2 if barn_upgraded else 0)


func buy_animal(kind: String) -> Dictionary:
	## Menambahkan Ayam Kampung / Sapi Desa baru langsung ke dalam kandang!
	if not Config.AnimalShopDB.has(kind):
		return {"ok": false, "msg": "Hewan tidak ditemukan."}
	var info: Dictionary = Config.AnimalShopDB[kind]
	var cap: int = get_animal_cap(kind)
	if count_animals(kind) >= cap:
		return {"ok": false, "msg": "Kandang %s sudah penuh (maks %d)! Upgrade di [U]." % [info["name"], cap]}
	var b := Config.PASTURE_RECT.grow(-36.0)
	var pos := Vector2(randf_range(b.position.x + 60, b.end.x), randf_range(b.position.y + 40, b.end.y))
	_add_animal_entry(kind, pos, kind == "cow", 1)
	return {"ok": true, "pos": pos, "msg": "%s baru masuk ke Kandang Peternakan!" % info["name"]}


func fill_feed_trough() -> Dictionary:
	## Mengisi Palung Pakan Jerami -> memberi makan seluruh Ayam & Sapi di kandang sekaligus!
	if feed_trough_filled:
		return {"ok": false, "msg": "Palung pakan sudah terisi penuh hari ini!"}
	feed_trough_filled = true
	var fed_count: int = 0
	for a in animals:
		if not a["fed_today"]:
			a["fed_today"] = true
			a["hearts"] = mini(3, int(a["hearts"]) + 1)
			fed_count += 1
	return {"ok": true, "count": fed_count, "msg": "Palung diisi jerami! Semua %d ternak kenyang & senang ♥" % animals.size()}


func try_pickup_egg(player_pos: Vector2, inter_pt: Vector2) -> Dictionary:
	## Memungut telur terdekat dari posisi player maupun titik depan/klik.
	var best_idx: int = -1
	var best_d: float = 72.0
	for i in range(ground_eggs.size()):
		var e: Dictionary = ground_eggs[i]
		var epos: Vector2 = e["pos"]
		var d: float = minf(player_pos.distance_to(epos), inter_pt.distance_to(epos - Vector2(0, 12)))
		if d < best_d:
			best_d = d
			best_idx = i
	if best_idx >= 0:
		var e: Dictionary = ground_eggs[best_idx]
		var qty: int = int(e["qty"])
		var pos: Vector2 = e["pos"]
		if is_instance_valid(e["node"]):
			e["node"].queue_free()
		ground_eggs.remove_at(best_idx)
		return {"ok": true, "qty": qty, "pos": pos, "msg": "Memungut +%d Telur Ayam Kampung dari sarang!" % qty}
	return {"ok": false}


func try_interact_animal(player_pos: Vector2, inter_pt: Vector2) -> Dictionary:
	## Prioritaskan Sapi yang siap diperah, lalu hewan terdekat dari player/klik!
	var best_a: Variant = null
	var best_score: float = 9999.0
	for a in animals:
		var apos: Vector2 = a["pos"]
		var d: float = minf(player_pos.distance_to(apos), inter_pt.distance_to(apos - Vector2(0, 18)))
		if d <= 72.0:
			var score: float = d - (40.0 if (a["kind"] == "cow" and a["can_milk"]) else 0.0)
			if score < best_score:
				best_score = score
				best_a = a
	if best_a == null:
		return {"ok": false}

	var a: Dictionary = best_a
	var first_care: bool = not a["fed_today"]
	a["fed_today"] = true
	a["petted_today"] = true
	if first_care:
		a["hearts"] = mini(3, int(a["hearts"]) + 1)

	if a["kind"] == "cow":
		if a["can_milk"]:
			a["can_milk"] = false
			var qty: int = 2 if int(a["hearts"]) >= 3 else 1
			return {
				"ok": true, "action": "milk", "product": "susu", "qty": qty,
				"pos": a["pos"],
				"msg": "Memerah Sapi Desa (%d♥)! Dapat +%d Susu Segar!" % [a["hearts"], qty],
			}
		if first_care:
			return {"ok": true, "action": "pet", "product": "", "qty": 0, "pos": a["pos"], "msg": "Sapi Desa diberi makan & dielus (%d♥)! Besok siap diperah." % a["hearts"]}
		return {"ok": true, "action": "pet", "product": "", "qty": 0, "pos": a["pos"], "msg": "Sapi Desa (%d♥) sudah diperah & kenyang hari ini." % a["hearts"]}

	if first_care:
		return {"ok": true, "action": "pet", "product": "", "qty": 0, "pos": a["pos"], "msg": "Ayam Kampung diberi makan & dielus (%d♥)! Besok bertelur di kandang." % a["hearts"]}
	return {"ok": true, "action": "pet", "product": "", "qty": 0, "pos": a["pos"], "msg": "Ayam Kampung (%d♥) senang! Pungut telur di sarang tanah." % a["hearts"]}


func pick_daily_quest(day_num: int) -> void:
	var idx: int = (day_num - 1) % Config.DAILY_QUESTS.size()
	active_quest = Config.DAILY_QUESTS[idx].duplicate()
	quest_completed = false


func is_near_npc_or_board(player_pos: Vector2, inter_pt: Vector2) -> bool:
	var near_npc: bool = minf(player_pos.distance_to(npc_pos), inter_pt.distance_to(npc_pos - Vector2(0, 20))) <= 68.0
	var near_board: bool = Config.QUEST_BOARD_RECT.grow(22.0).has_point(inter_pt) or Config.QUEST_BOARD_RECT.grow(14.0).has_point(player_pos)
	return near_npc or near_board


func is_festival_day(day_num: int) -> bool:
	return day_num > 0 and day_num % 5 == 0


func update(delta: float, player_pos: Vector2 = Vector2.ZERO, game_hours_delta: float = 0.0) -> void:
	_anim_time += delta

	# Kucing Oren setia mengikuti petani!
	if is_instance_valid(cat_node) and player_pos != Vector2.ZERO:
		var diff: Vector2 = player_pos - cat_pos
		var dist: float = diff.length()
		if dist > 48.0:
			var step: Vector2 = diff.normalized() * minf(dist - 42.0, 145.0 * delta)
			cat_pos += step
			cat_node.flip_h = step.x < -0.5
			cat_node.texture = _tex["cat_%d" % (int(_anim_time * 7.0) % 2)]
		else:
			cat_node.texture = _tex["cat_0"]
		cat_node.position = cat_pos

	# Getar batu tambang & mesin artisan yang sedang mengolah
	for r in mine_rocks:
		var sp: Sprite2D = r["node"]
		if r["shake"] > 0.0:
			r["shake"] = maxf(0.0, r["shake"] - delta * 6.0)
			sp.position = r["pos"] + Vector2(sin(_anim_time * 60.0) * 3.5 * r["shake"], 0.0)
		else:
			sp.position = r["pos"]

	for m in artisan_machines:
		var sp: Sprite2D = m["node"]
		if m["working"]:
			m["hours_left"] -= game_hours_delta
			sp.position = m["pos"] + Vector2(sin(_anim_time * 24.0) * 1.5, 0.0)
			if m["hours_left"] <= 0.0:
				m["working"] = false
				m["ready"] = true
				sp.position = m["pos"]
		else:
			sp.position = m["pos"]

	# NPC Mbok Jamu jalan santai di depan Warung & Rumah
	if is_instance_valid(npc_node):
		npc_pos.x += npc_dir * 32.0 * delta
		if npc_pos.x < 560.0:
			npc_pos.x = 560.0
			npc_dir = 1.0
		elif npc_pos.x > 990.0:
			npc_pos.x = 990.0
			npc_dir = -1.0
		npc_node.position = npc_pos
		npc_node.texture = _tex["mbok_jamu_%d" % (int(_anim_time * 4.0) % 2)]
		npc_node.flip_h = npc_dir < 0.0

	for t in forest_trees:
		var sp: Sprite2D = t["node"]
		if t["shake"] > 0.0:
			t["shake"] = maxf(0.0, t["shake"] - delta * 6.0)
			sp.position = t["pos"] + Vector2(sin(_anim_time * 55.0) * 4.0 * t["shake"], 0.0)
		else:
			sp.position = t["pos"]
		sp.skew = 0.0 if t["is_cut"] else sin(_anim_time * 1.6 + t["pos"].x * 0.02) * 0.04

	for o in orchard_spots:
		var sp: Sprite2D = o["node"]
		if sp.visible:
			sp.skew = sin(_anim_time * 1.8 + o["pos"].x * 0.02) * 0.04

	var bounds := Config.PASTURE_RECT.grow(-24.0)
	for a in animals:
		a["move_timer"] -= delta
		if a["move_timer"] <= 0.0:
			if randf() < 0.45:
				a["vel"] = Vector2.ZERO
				a["move_timer"] = randf_range(1.0, 2.2)
			else:
				var ang: float = randf_range(0.0, TAU)
				var spd: float = 34.0 if a["kind"] == "chicken" else 22.0
				a["vel"] = Vector2(cos(ang), sin(ang)) * spd
				a["move_timer"] = randf_range(1.0, 2.4)

		var next_pos: Vector2 = a["pos"] + a["vel"] * delta
		if not bounds.has_point(next_pos) or Config.TROUGH_RECT.grow(8.0).has_point(next_pos):
			a["vel"] = -a["vel"]
			next_pos = a["pos"].clamp(bounds.position, bounds.end)
		a["pos"] = next_pos

		var sp: Sprite2D = a["node"]
		sp.position = a["pos"]
		var moving: bool = a["vel"].length_squared() > 1.0
		var frame_idx: int = int(_anim_time * 5.0 + a["phase"]) % 2 if moving else 0
		sp.texture = _tex["%s_%d" % [a["kind"], frame_idx]]
		if a["vel"].x < -1.0:
			sp.flip_h = true
		elif a["vel"].x > 1.0:
			sp.flip_h = false

	if fishing_active:
		fish_cursor += fish_dir * delta * 1.35
		if fish_cursor >= 1.0:
			fish_cursor = 1.0
			fish_dir = -1.0
		elif fish_cursor <= 0.0:
			fish_cursor = 0.0
			fish_dir = 1.0


func try_chop_tree(inter_pt: Vector2) -> Dictionary:
	for t in forest_trees:
		if not t["is_cut"] and inter_pt.distance_to(t["pos"]) <= 56.0:
			t["hp"] -= 1
			t["shake"] = 1.0
			if t["hp"] <= 0:
				t["is_cut"] = true
				t["regrow_days"] = 2
				var sp: Sprite2D = t["node"]
				var tex: Texture2D = _tex["tree_stump"]
				sp.texture = tex
				sp.scale = Vector2(44.0 / float(tex.get_width()), 44.0 / float(tex.get_height()))
				sp.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height())
				return {"ok": true, "felled": true, "wood": 3, "pos": t["pos"], "msg": "Pohon tumbang! Dapat +3 Kayu."}
			return {"ok": true, "felled": false, "wood": 0, "pos": t["pos"], "msg": "Menebang pohon... (sisa %d tebasan)" % t["hp"]}
	return {"ok": false, "msg": "Dekati pohon di Hutan Barat untuk menebang!"}


func try_plant_fruit_tree(player_pos: Vector2, inter_pt: Vector2, seed_id: String, is_raining: bool = false) -> Dictionary:
	if not Config.TreeSeedDB.has(seed_id):
		return {"ok": false, "msg": "Pilih bibit Pohon Mangga [T] atau Pisang [Y]!"}
	for o in orchard_spots:
		if minf(player_pos.distance_to(o["pos"]), inter_pt.distance_to(o["pos"])) <= 68.0:
			if o["tree_type"] != "":
				return {"ok": false, "msg": "Petak ini sudah ada pohon buahnya!"}
			var info: Dictionary = Config.TreeSeedDB[seed_id]
			o["tree_type"] = seed_id
			o["age"] = 0
			o["grow_days"] = int(info["grow_days"])
			o["regrow_days"] = int(info["regrow_days"])
			o["watered"] = is_raining
			o["has_fruit"] = false
			o["regrow_fruit"] = 0
			_sync_orchard_sprite(o)
			return {"ok": true, "pos": o["pos"], "msg": "Menanam %s! Dewasa %d hari (siram [3] biar 2x lebih cepat!)." % [info["full_name"], o["grow_days"]]}
	return {"ok": false, "msg": "Dekati lubang tanam di Kebun Buah (timur jembatan)!"}


func try_water_fruit_tree(player_pos: Vector2, inter_pt: Vector2, has_water: bool = true) -> Dictionary:
	for o in orchard_spots:
		if o["tree_type"] != "" and minf(player_pos.distance_to(o["pos"]), inter_pt.distance_to(o["pos"])) <= 68.0:
			if o["has_fruit"]:
				return {"ok": false, "found": true, "msg": "Buah sudah matang! Panen dulu pakai [4] Panen!"}
			if o["watered"]:
				return {"ok": false, "found": true, "msg": "Pohon buah ini sudah disiram hari ini."}
			if not has_water:
				return {"ok": false, "found": true, "no_water": true, "msg": "Air gembor habis! Ambil air di Sumur/Sungai dulu!"}
			o["watered"] = true
			return {"ok": true, "found": true, "pos": o["pos"], "msg": "Menyiram %s! Pertumbuhan besok dipercepat (+2 hari)!" % Config.TreeSeedDB[o["tree_type"]]["name"]}
	return {"ok": false, "found": false}


func try_harvest_fruit_tree(player_pos: Vector2, inter_pt: Vector2) -> Dictionary:
	for o in orchard_spots:
		if o["tree_type"] != "" and minf(player_pos.distance_to(o["pos"]), inter_pt.distance_to(o["pos"] - Vector2(0, 18))) <= 72.0:
			var info: Dictionary = Config.TreeSeedDB[o["tree_type"]]
			var age: int = int(o["age"])
			var gd: int = int(o["grow_days"])
			if age < gd:
				var rem: int = gd - age
				var st_lbl: String = get_orchard_stage_name(o)
				var w_note := " (Sudah disiram!)" if o["watered"] else " Siram [3] biar cepat besar!"
				return {"ok": false, "found": true, "msg": "%s [%s · %d/%d hr] — Panen %d hr lagi!%s" % [info["name"], st_lbl, age, gd, rem, w_note]}
			if not o["has_fruit"]:
				var rrem: int = maxi(1, int(o["regrow_fruit"]))
				return {"ok": false, "found": true, "msg": "%s [Dewasa] — Berbuah lagi dalam %d hari! (Panen tiap %d hr)" % [info["name"], rrem, o["regrow_days"]]}
			o["has_fruit"] = false
			o["regrow_fruit"] = int(o["regrow_days"])
			_sync_orchard_sprite(o)
			var fruit_id: String = info["fruit_id"]
			return {"ok": true, "found": true, "fruit_id": fruit_id, "qty": 2, "pos": o["pos"], "msg": "Panen +2 %s! Pohon berbuah lagi dalam %d hari." % [Config.ItemDB[fruit_id]["name"], o["regrow_days"]]}
	return {"ok": false, "found": false}


func is_near_water(player_pos: Vector2, inter_pt: Vector2) -> bool:
	var in_river_x := inter_pt.x >= Config.RIVER_X_START - 20 and inter_pt.x <= Config.RIVER_X_END + 20
	var on_bridge := player_pos.x >= Config.RIVER_X_START - 28 and player_pos.x <= Config.RIVER_X_END + 28 and player_pos.y >= Config.BRIDGE_Y_START - 12 and player_pos.y <= Config.BRIDGE_Y_END + 12
	return in_river_x or on_bridge


func start_fishing(inter_pt: Vector2) -> void:
	fishing_active = true
	fish_pos = Vector2(clampf(inter_pt.x, Config.RIVER_X_START + 20, Config.RIVER_X_END - 20), inter_pt.y)
	fish_cursor = 0.05
	fish_dir = 1.0


func resolve_fishing_catch(is_raining: bool = false) -> Dictionary:
	fishing_active = false
	if fish_cursor >= fish_zone_start and fish_cursor <= fish_zone_end:
		if is_raining and randf() < 0.45:
			return {"ok": true, "fish_id": "arwana", "pos": fish_pos, "msg": "LANGKA! Berhasil memancing +1 Ikan Arwana Emas (240k)!"}
		return {"ok": true, "fish_id": "ikan", "pos": fish_pos, "msg": "Strike! Berhasil memancing +1 Ikan Nusantara!"}
	return {"ok": false, "fish_id": "", "pos": fish_pos, "msg": "Ikan lepas! Tekan SPASI tepat di zona hijau."}


func try_mine_rock(player_pos: Vector2, inter_pt: Vector2) -> Dictionary:
	## Menambang batu/bijih di Area Tambang Utara dengan Beliung [7].
	for r in mine_rocks:
		if not r["broken"] and minf(player_pos.distance_to(r["pos"]), inter_pt.distance_to(r["pos"] - Vector2(0, 14))) <= 62.0:
			r["hp"] -= 1
			r["shake"] = 1.0
			if r["hp"] <= 0:
				r["broken"] = true
				r["node"].visible = false
				var drop_id := "batu"
				var qty: int = 2
				if r["kind"] == "iron":
					drop_id = "besi"
					qty = 2
				elif r["kind"] == "gold":
					if randf() < 0.30:
						drop_id = "akik"
						qty = 1
					else:
						drop_id = "emas"
						qty = 1
				return {"ok": true, "broken": true, "item": drop_id, "qty": qty, "pos": r["pos"], "msg": "Bongkahan pecah! Dapat +%d %s!" % [qty, Config.ItemDB[drop_id]["name"]]}
			return {"ok": true, "broken": false, "item": "", "qty": 0, "pos": r["pos"], "msg": "Menambang batu... (1 pukulan lagi!)"}
	return {"ok": false, "msg": "Dekati bongkahan batu/bijih di Tambang Barat Laut!"}


func try_interact_machine(player_pos: Vector2, inter_pt: Vector2, player_inv: Dictionary) -> Dictionary:
	## Memasukkan bahan ke Mesin Artisan (Kopi/Jamu/Keju) atau mengambil hasilnya!
	for m in artisan_machines:
		if minf(player_pos.distance_to(m["pos"]), inter_pt.distance_to(m["pos"] - Vector2(0, 20))) <= 56.0:
			if m["ready"]:
				m["ready"] = false
				var out_id: String = m["output"]
				return {"ok": true, "found": true, "action": "collect", "item": out_id, "pos": m["pos"], "msg": "Ambil +1 %s dari %s!" % [Config.ItemDB[out_id]["name"], m["name"]]}
			if m["working"]:
				return {"ok": false, "found": true, "msg": "%s sedang memproses... (selesai %.1f jam / besok pagi)" % [m["name"], maxf(0.1, m["hours_left"])]}
			var in_id: String = m["input"]
			if player_inv.get(in_id, 0) <= 0:
				return {"ok": false, "found": true, "msg": "%s butuh 1 %s untuk menghasilkan %s (%dk)!" % [m["name"], Config.ItemDB[in_id]["name"], Config.ItemDB[m["output"]]["name"], Config.ItemDB[m["output"]]["sell_price"]]}
			player_inv[in_id] -= 1
			m["working"] = true
			m["hours_left"] = 1.5
			return {"ok": true, "found": true, "action": "start", "item": in_id, "pos": m["pos"], "msg": "Memasukkan 1 %s ke %s! Sedang diolah..." % [Config.ItemDB[in_id]["name"], m["name"]]}
	return {"ok": false, "found": false}


func try_pet_cat(_player_pos: Vector2, inter_pt: Vector2) -> Dictionary:
	## Harus menghadap atau mengklik Kucing Oren langsung agar tidak menghalangi alat/mesin saat kucing mengikuti di belakang!
	if inter_pt.distance_to(cat_pos - Vector2(0, 10)) <= 44.0:
		if not cat_gift_today:
			cat_gift_today = true
			return {"ok": true, "gift": true, "pos": cat_pos, "msg": "Meong! Kucing Oren menemukan +45 Koin keberuntungan! ♥"}
		return {"ok": true, "gift": false, "pos": cat_pos, "msg": "Meong~ Kucing Oren senang dielus! ♥"}
	return {"ok": false}


func is_near_lurah(player_pos: Vector2, inter_pt: Vector2, day_num: int) -> bool:
	if not is_festival_day(day_num):
		return false
	return minf(player_pos.distance_to(lurah_pos), inter_pt.distance_to(lurah_pos - Vector2(0, 20))) <= 68.0


func next_day(next_day_num: int = 2) -> Dictionary:
	## Pergantian hari:
	## - Ayam yang diberi makan BERTELUR fisik di tanah kandang!
	## - Sapi yang diberi makan siap DIPERAH susunya pagi ini!
	## - Palung pakan kosong kembali (siap diisi lagi).
	var new_eggs: int = 0
	var milk_ready: int = 0

	for t in forest_trees:
		if t["is_cut"]:
			t["regrow_days"] -= 1
			if t["regrow_days"] <= 0:
				t["is_cut"] = false
				t["hp"] = t["max_hp"]
				var sp: Sprite2D = t["node"]
				var tex: Texture2D = _tex["forest_tree"]
				sp.texture = tex
				sp.scale = Vector2(90.0 / float(tex.get_width()), 124.0 / float(tex.get_height()))
				sp.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height())

	for a in animals:
		if a["fed_today"] or feed_trough_filled:
			if a["kind"] == "chicken":
				if ground_eggs.size() < 12:
					var qty: int = 2 if int(a["hearts"]) >= 3 else 1
					_spawn_ground_egg(a["pos"] + Vector2(randf_range(-20, 20), randf_range(-14, 14)), qty)
					new_eggs += 1
			elif a["kind"] == "cow":
				a["can_milk"] = true
				milk_ready += 1
		a["fed_today"] = false
		a["petted_today"] = false

	# Jika Kandang sudah di-upgrade -> Palung Pakan otomatis terisi tiap pagi!
	feed_trough_filled = barn_upgraded
	if barn_upgraded:
		for a in animals:
			a["fed_today"] = true

	# Regenerasi batu tambang & selesaikan semua mesin artisan semalaman!
	for r in mine_rocks:
		r["broken"] = false
		r["hp"] = 2
		r["node"].visible = true

	for m in artisan_machines:
		if m["working"]:
			m["working"] = false
			m["ready"] = true
			m["hours_left"] = 0.0

	cat_gift_today = false
	festival_claimed = false
	if is_instance_valid(lurah_node):
		lurah_node.visible = is_festival_day(next_day_num)

	pick_daily_quest(next_day_num)

	for o in orchard_spots:
		if o["tree_type"] != "":
			var step_grow: int = 2 if o["watered"] else 1
			var gd: int = int(o["grow_days"])
			if int(o["age"]) < gd:
				o["age"] = mini(gd, int(o["age"]) + step_grow)
				if int(o["age"]) >= gd:
					o["has_fruit"] = true
			elif not o["has_fruit"]:
				o["regrow_fruit"] = maxi(0, int(o["regrow_fruit"]) - step_grow)
				if int(o["regrow_fruit"]) <= 0:
					o["has_fruit"] = true
			o["watered"] = false
			_sync_orchard_sprite(o)

	return {"eggs": new_eggs, "milk": milk_ready}
