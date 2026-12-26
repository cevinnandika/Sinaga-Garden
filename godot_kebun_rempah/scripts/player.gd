class_name Player
extends Node2D
## player.gd
## Petani Indonesia bergaya Stardew Valley: 6 alat (Cangkul, Bibit, Siram, Panen, Kapak, Pancing),
## kapasitas air gembor (isi ulang di Sumur), inventory semua produk, & memasak.

var facing: Vector2i = Vector2i(0, 1)
var stamina: int = Config.MAX_STAMINA
var max_stamina: int = Config.MAX_STAMINA
var water_level: int = Config.MAX_WATER
var max_water: int = Config.MAX_WATER
var coins: int = Config.START_COINS
var active_tool: int = Config.TOOL_HOE
var selected_seed: String = Config.ALL_SEED_ORDER[0]

var seed_inventory: Dictionary = {}
var item_inventory: Dictionary = {}
var unlocked_upgrades: Dictionary = {}
var hoe_range: int = 1
var water_range: int = 1

var _tex_farmer: Dictionary = {}
var _tex_tools: Dictionary = {}
var _walk_timer: float = 0.0
var _walk_frame: int = 0
var _action_timer: float = 0.0
var _idle_timer: float = 0.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_load_textures()
	reset()


func _load_textures() -> void:
	for dir_name in ["down", "up", "left", "right"]:
		for f in range(3):
			var key := "%s_%d" % [dir_name, f]
			_tex_farmer[key] = load("res://assets/farmer_%s.png" % key)
	for tool_id in Config.TOOLS_ORDER:
		var icon_name: String = Config.TOOLS_INFO[tool_id]["icon"]
		_tex_tools[tool_id] = load("res://assets/%s.png" % icon_name)


func reset() -> void:
	position = Vector2(
		Config.GRID_OFFSET_X + 4 * Config.TILE_SIZE + Config.TILE_SIZE * 0.5,
		Config.GRID_OFFSET_Y + Config.TILE_SIZE * 0.5
	)
	facing = Vector2i(0, 1)
	stamina = max_stamina
	max_water = Config.MAX_WATER
	water_level = max_water
	hoe_range = 1
	water_range = 1
	unlocked_upgrades.clear()
	coins = Config.START_COINS
	active_tool = Config.TOOL_HOE
	selected_seed = Config.ALL_SEED_ORDER[0]
	_walk_timer = 0.0
	_walk_frame = 0
	_action_timer = 0.0

	seed_inventory.clear()
	for sid in Config.ALL_SEED_ORDER:
		seed_inventory[sid] = Config.START_SEEDS.get(sid, 0)
	item_inventory.clear()
	for iid in Config.ITEM_ORDER:
		item_inventory[iid] = 0
	queue_redraw()


func trigger_action_anim() -> void:
	_action_timer = 0.16
	queue_redraw()


func get_player_rect() -> Rect2:
	var half: float = Config.PLAYER_SIZE * 0.5
	return Rect2(position.x - half, position.y - half, Config.PLAYER_SIZE, Config.PLAYER_SIZE)


func process_movement(delta: float, obstacles: Array[Rect2]) -> void:
	_idle_timer += delta
	if _action_timer > 0.0:
		_action_timer = maxf(0.0, _action_timer - delta)
		queue_redraw()

	var move_x: int = 0
	var move_y: int = 0
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		move_x -= 1
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		move_x += 1
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		move_y -= 1
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		move_y += 1

	if move_x == 0 and move_y == 0:
		if _walk_frame != 0:
			_walk_frame = 0
			_walk_timer = 0.0
		if int(_idle_timer * 2.5) != int((_idle_timer - delta) * 2.5):
			queue_redraw()
		return

	var old_facing := facing
	if move_y != 0 and move_x == 0:
		facing = Vector2i(0, move_y)
	elif move_x != 0 and move_y == 0:
		facing = Vector2i(move_x, 0)
	elif facing.x != move_x and facing.y != move_y:
		facing = Vector2i(move_x, 0)

	var dir := Vector2(move_x, move_y).normalized()
	var step := dir * Config.PLAYER_SPEED * delta
	_move_axis(step.x, 0.0, obstacles)
	_move_axis(0.0, step.y, obstacles)

	_walk_timer += delta * 8.0
	var seq := [1, 0, 2, 0]
	var new_frame: int = seq[int(_walk_timer) % 4]
	if new_frame != _walk_frame or facing != old_facing:
		_walk_frame = new_frame
		queue_redraw()


func _move_axis(dx: float, dy: float, obstacles: Array[Rect2]) -> void:
	var half: float = Config.PLAYER_SIZE * 0.5
	var min_x: float = 40.0 + half
	var max_x: float = Config.WORLD_WIDTH - 40.0 - half
	var min_y: float = 76.0 + half
	var max_y: float = Config.WORLD_HEIGHT - 44.0 - half

	var old_pos := position
	position.x = clampf(position.x + dx, min_x, max_x)
	position.y = clampf(position.y + dy, min_y, max_y)

	var p_rect := get_player_rect()
	for obs in obstacles:
		if p_rect.intersects(obs):
			position = old_pos
			break


func get_target_tile() -> Vector2i:
	var cur_col: int = int(floor((position.x - Config.GRID_OFFSET_X) / Config.TILE_SIZE))
	var cur_row: int = int(floor((position.y - Config.GRID_OFFSET_Y) / Config.TILE_SIZE))
	return Vector2i(cur_col + facing.x, cur_row + facing.y)


func get_interaction_point() -> Vector2:
	return position + Vector2(facing.x, facing.y) * (Config.PLAYER_SIZE * 1.35)


func has_stamina(amount: int) -> bool:
	return stamina >= amount


func use_stamina(amount: int) -> bool:
	if stamina < amount:
		return false
	stamina = maxi(0, stamina - amount)
	return true


func add_stamina(amount: int) -> void:
	stamina = mini(max_stamina, stamina + amount)


func restore_stamina() -> void:
	stamina = max_stamina


func use_water() -> bool:
	if water_level <= 0:
		return false
	water_level -= 1
	return true


func refill_water() -> void:
	water_level = max_water


func select_tool(tool_id: int) -> void:
	active_tool = tool_id
	queue_redraw()


func select_seed(seed_id: String) -> void:
	if Config.ALL_SEED_ORDER.has(seed_id):
		selected_seed = seed_id


func cycle_seed() -> void:
	var idx: int = Config.ALL_SEED_ORDER.find(selected_seed)
	selected_seed = Config.ALL_SEED_ORDER[(idx + 1) % Config.ALL_SEED_ORDER.size()]


func get_seed_info(seed_id: String) -> Dictionary:
	if Config.CropDB.has(seed_id):
		return Config.CropDB[seed_id]
	return Config.TreeSeedDB[seed_id]


func buy_seed(seed_id: String) -> Dictionary:
	if not Config.ALL_SEED_ORDER.has(seed_id):
		return {"ok": false, "msg": "Bibit tidak ditemukan."}
	var info := get_seed_info(seed_id)
	var price: int = info["seed_price"]
	if coins < price:
		return {"ok": false, "msg": "Koin kurang! Butuh %d Koin." % price}
	coins -= price
	seed_inventory[seed_id] = seed_inventory.get(seed_id, 0) + 1
	return {"ok": true, "msg": "Beli 1 %s (-%d Koin)." % [info["name"], price]}


func consume_seed(seed_id: String) -> bool:
	if seed_inventory.get(seed_id, 0) <= 0:
		return false
	seed_inventory[seed_id] -= 1
	return true


func add_item(item_id: String, qty: int = 1) -> void:
	if item_inventory.has(item_id):
		item_inventory[item_id] += qty


func can_cook(recipe: Dictionary) -> bool:
	var req: Dictionary = recipe["ingredients"]
	for iid in req.keys():
		if item_inventory.get(iid, 0) < int(req[iid]):
			return false
	return true


func cook_recipe(recipe: Dictionary, eat_now: bool) -> Dictionary:
	if not can_cook(recipe):
		return {"ok": false, "msg": "Bahan kurang! Butuh: %s" % recipe["desc"]}
	var req: Dictionary = recipe["ingredients"]
	for iid in req.keys():
		item_inventory[iid] -= int(req[iid])
	if eat_now:
		add_stamina(int(recipe["stamina"]))
		return {"ok": true, "msg": "Masak & makan %s! (+%d Stamina)" % [recipe["name"], recipe["stamina"]]}
	add_item(recipe["id"], 1)
	return {"ok": true, "msg": "Masak %s berhasil! Siap dijual (%dk)." % [recipe["name"], recipe["sell_price"]]}


func can_buy_upgrade(upg: Dictionary) -> bool:
	if unlocked_upgrades.get(upg["id"], false):
		return false
	return (
		coins >= int(upg["coins"])
		and item_inventory.get("kayu", 0) >= int(upg.get("wood", 0))
		and item_inventory.get("besi", 0) >= int(upg.get("iron", 0))
		and item_inventory.get("emas", 0) >= int(upg.get("gold_ore", 0))
	)


func buy_upgrade(upg: Dictionary) -> Dictionary:
	var uid: String = upg["id"]
	if unlocked_upgrades.get(uid, false):
		return {"ok": false, "msg": "%s sudah dimiliki!" % upg["name"]}
	var rw: int = int(upg.get("wood", 0))
	var ri: int = int(upg.get("iron", 0))
	var rg: int = int(upg.get("gold_ore", 0))
	if item_inventory.get("kayu", 0) < rw:
		return {"ok": false, "msg": "Kayu kurang! Tebang di Hutan [5] (butuh %d Kayu)." % rw}
	if item_inventory.get("besi", 0) < ri:
		return {"ok": false, "msg": "Bijih Besi kurang! Tambang dengan Beliung [7] (butuh %d Besi)." % ri}
	if item_inventory.get("emas", 0) < rg:
		return {"ok": false, "msg": "Emas kurang! Tambang batu emas dengan Beliung [7] (butuh %d Emas)." % rg}
	if coins < int(upg["coins"]):
		return {"ok": false, "msg": "Koin kurang! Butuh %d Koin." % upg["coins"]}
	item_inventory["kayu"] -= rw
	item_inventory["besi"] -= ri
	item_inventory["emas"] -= rg
	coins -= int(upg["coins"])
	unlocked_upgrades[uid] = true
	if uid == "hoe_iron":
		hoe_range = maxi(hoe_range, 3)
	elif uid == "water_iron":
		water_range = maxi(water_range, 3)
		max_water = 24
		water_level = max_water
	elif uid == "gold_tools":
		hoe_range = 9
		water_range = 9
		max_water = 30
		water_level = max_water
	return {"ok": true, "id": uid, "msg": "Upgrade %s berhasil dipasang!" % upg["name"]}


func get_total_inventory_value(multiplier: float = 1.0) -> int:
	var total: int = 0
	for iid in Config.ITEM_ORDER:
		total += item_inventory.get(iid, 0) * Config.ItemDB[iid]["sell_price"]
	return int(round(float(total) * multiplier))


func sell_all_items(multiplier: float = 1.0) -> Dictionary:
	var count: int = 0
	for iid in Config.ITEM_ORDER:
		count += item_inventory.get(iid, 0)
	if count == 0:
		return {"earned": 0, "count": 0}
	var earned: int = get_total_inventory_value(multiplier)
	coins += earned
	for iid in Config.ITEM_ORDER:
		item_inventory[iid] = 0
	return {"earned": earned, "count": count}


func _get_dir_name() -> String:
	if facing == Vector2i(0, -1):
		return "up"
	if facing == Vector2i(-1, 0):
		return "left"
	if facing == Vector2i(1, 0):
		return "right"
	return "down"


func _draw() -> void:
	var dir_name := _get_dir_name()
	var key := "%s_%d" % [dir_name, _walk_frame]
	if not _tex_farmer.has(key):
		return

	var step_bounce: float = -3.0 if _walk_frame in [1, 2] else 0.0
	var idle_bob: float = -1.5 if (_walk_frame == 0 and int(_idle_timer * 2.5) % 2 == 0) else 0.0
	var action_bob: float = -3.0 if _action_timer > 0.0 else 0.0
	var bob_y: float = step_bounce + idle_bob + action_bob
	draw_texture_rect(_tex_farmer[key], Rect2(-20.0, -52.0 + bob_y, 40.0, 60.0), false)

	if _tex_tools.has(active_tool):
		var tool_tex: Texture2D = _tex_tools[active_tool]
		var swing: float = 6.0 if _action_timer > 0.0 else 0.0
		var tool_pos := Vector2(10.0 + swing * facing.x, -22.0 + swing * facing.y)
		if dir_name == "left":
			tool_pos = Vector2(-28.0 - swing, -22.0)
		elif dir_name == "up":
			tool_pos = Vector2(10.0, -28.0 - swing)
		elif dir_name == "down":
			tool_pos = Vector2(10.0, -18.0 + swing)
		draw_texture_rect(tool_tex, Rect2(tool_pos.x, tool_pos.y, 20.0, 20.0), false)
