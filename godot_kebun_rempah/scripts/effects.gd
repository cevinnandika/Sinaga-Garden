class_name EffectsLayer
extends Node2D
## effects.gd
## Partikel pixel prosedural (gumpalan tanah, percikan air, benih, bintang panen)
## serta teks mengambang (+Koin / +Panen) bergaya Stardew Valley.

var _particles: Array = []
var _popups: Array = []
var _butterflies: Array = []
var _raindrops: Array = []
var _time: float = 0.0
var is_raining: bool = false
var is_night: bool = false
var cam_center: Vector2 = Vector2(640, 400)


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var b_cols := [Color8(255, 224, 88), Color8(255, 248, 220), Color8(255, 168, 92)]
	for i in range(8):
		_butterflies.append({
			"origin": Vector2(220.0 + i * 175.0, 220.0 + (i % 3) * 230.0),
			"phase": float(i) * 1.35,
			"speed": randf_range(0.6, 1.1),
			"color": b_cols[i % b_cols.size()],
		})
	for i in range(75):
		_raindrops.append({
			"ox": randf_range(-520.0, 520.0),
			"oy": randf_range(-360.0, 360.0),
			"spd": randf_range(360.0, 520.0),
		})


func set_environment(raining: bool, night: bool, center: Vector2) -> void:
	is_raining = raining
	is_night = night
	cam_center = center


func spawn_soil_particles(world_pos: Vector2) -> void:
	## Gumpalan tanah gembur saat mencangkul.
	var cols := [Color8(168, 110, 62), Color8(124, 76, 38), Color8(204, 146, 94)]
	for i in range(10):
		_particles.append({
			"pos": world_pos + Vector2(randf_range(-10, 10), randf_range(-6, 6)),
			"vel": Vector2(randf_range(-75, 75), randf_range(-120, -45)),
			"gravity": 320.0,
			"life": randf_range(0.28, 0.48),
			"max_life": 0.48,
			"size": randf_range(3.0, 5.5),
			"color": cols[i % cols.size()],
		})


func spawn_seed_particles(world_pos: Vector2) -> void:
	## Butiran benih & daun kecil saat menanam.
	var cols := [Color8(236, 212, 138), Color8(122, 206, 84), Color8(186, 152, 86)]
	for i in range(8):
		_particles.append({
			"pos": world_pos + Vector2(randf_range(-8, 8), randf_range(-6, 4)),
			"vel": Vector2(randf_range(-50, 50), randf_range(-90, -35)),
			"gravity": 260.0,
			"life": randf_range(0.25, 0.42),
			"max_life": 0.42,
			"size": randf_range(3.0, 4.5),
			"color": cols[i % cols.size()],
		})


func spawn_water_particles(world_pos: Vector2) -> void:
	## Percikan tetes air biru berkilau saat menyiram.
	var cols := [Color8(116, 206, 245), Color8(66, 162, 224), Color8(210, 242, 255)]
	for i in range(14):
		_particles.append({
			"pos": world_pos + Vector2(randf_range(-14, 14), randf_range(-8, 8)),
			"vel": Vector2(randf_range(-60, 60), randf_range(-110, -40)),
			"gravity": 280.0,
			"life": randf_range(0.26, 0.45),
			"max_life": 0.45,
			"size": randf_range(3.0, 5.0),
			"color": cols[i % cols.size()],
		})


func spawn_harvest_particles(world_pos: Vector2, crop_color: Color) -> void:
	## Kilau panen & warna rempah saat memetik hasil.
	var cols := [crop_color, Color8(255, 242, 120), Color.WHITE]
	for i in range(14):
		_particles.append({
			"pos": world_pos + Vector2(randf_range(-10, 10), randf_range(-10, 6)),
			"vel": Vector2(randf_range(-85, 85), randf_range(-135, -55)),
			"gravity": 220.0,
			"life": randf_range(0.35, 0.6),
			"max_life": 0.6,
			"size": randf_range(3.5, 6.0),
			"color": cols[i % cols.size()],
		})


func spawn_floating_text(world_pos: Vector2, text: String, color: Color = Color8(255, 232, 88)) -> void:
	## Teks mengambang di atas lokasi aksi (+1 Jahe, +150 Koin!).
	_popups.append({
		"pos": world_pos,
		"text": text,
		"color": color,
		"life": 1.05,
		"max_life": 1.05,
	})


func clear_all() -> void:
	_particles.clear()
	_popups.clear()
	queue_redraw()


func _process(delta: float) -> void:
	_time += delta
	var dirty := true

	for i in range(_particles.size() - 1, -1, -1):
		var p: Dictionary = _particles[i]
		p["life"] -= delta
		if p["life"] <= 0.0:
			_particles.remove_at(i)
		else:
			p["vel"].y += p["gravity"] * delta
			p["pos"] += p["vel"] * delta
		dirty = true

	for i in range(_popups.size() - 1, -1, -1):
		var pop: Dictionary = _popups[i]
		pop["life"] -= delta
		if pop["life"] <= 0.0:
			_popups.remove_at(i)
		else:
			pop["pos"].y -= 32.0 * delta
		dirty = true

	if is_raining:
		for rd in _raindrops:
			rd["oy"] += float(rd["spd"]) * delta
			rd["ox"] -= 95.0 * delta
			if rd["oy"] > 360.0:
				rd["oy"] = -360.0
				rd["ox"] = randf_range(-520.0, 540.0)
			if rd["ox"] < -540.0:
				rd["ox"] = 540.0

	if dirty:
		queue_redraw()


func _draw() -> void:
	for p in _particles:
		var alpha: float = clampf(p["life"] / p["max_life"], 0.0, 1.0)
		var c: Color = p["color"]
		c.a = alpha
		var sz: float = p["size"]
		draw_rect(Rect2(p["pos"].x - sz * 0.5, p["pos"].y - sz * 0.5, sz, sz), c, true)

	# Lentera malam menyala hangat di Rumah Joglo, Tungku Dapur, & Warung!
	if is_night:
		var pulse_g: float = 1.0 + sin(_time * 4.5) * 0.08
		for lpos in [
			Vector2(Config.HOUSE_RECT.position.x + 86, Config.HOUSE_RECT.position.y + 60),
			Config.STOVE_RECT.get_center(),
			Config.SHOP_RECT.get_center() + Vector2(0, 10),
		]:
			draw_circle(lpos, 72.0 * pulse_g, Color(1.0, 0.78, 0.32, 0.14))
			draw_circle(lpos, 42.0 * pulse_g, Color(1.0, 0.86, 0.45, 0.22))
			draw_circle(lpos, 16.0 * pulse_g, Color(1.0, 0.95, 0.70, 0.32))

	# Siang: Kupu-kupu desa | Malam: Kunang-kunang bercahaya!
	if not is_raining:
		for b in _butterflies:
			var t: float = _time * float(b["speed"]) + float(b["phase"])
			var bp: Vector2 = b["origin"] + Vector2(sin(t) * 62.0, cos(t * 1.4) * 38.0)
			if is_night:
				var glow: float = 0.55 + 0.45 * sin(_time * 5.0 + float(b["phase"]) * 3.0)
				draw_circle(bp, 10.0, Color(0.85, 1.0, 0.35, 0.22 * glow))
				draw_rect(Rect2(bp.x - 2, bp.y - 2, 4, 4), Color(0.95, 1.0, 0.55, glow), true)
			else:
				var wing_open: bool = int(_time * 10.0 + float(b["phase"]) * 4.0) % 2 == 0
				var bc: Color = b["color"]
				if wing_open:
					draw_rect(Rect2(bp.x - 4, bp.y - 2, 3, 4), bc, true)
					draw_rect(Rect2(bp.x + 2, bp.y - 2, 3, 4), bc, true)
				else:
					draw_rect(Rect2(bp.x - 2, bp.y - 3, 2, 4), bc, true)
					draw_rect(Rect2(bp.x + 1, bp.y - 3, 2, 4), bc, true)
				draw_rect(Rect2(bp.x, bp.y - 1, 2, 3), Color8(45, 28, 16), true)

	# Rintik Hujan Tropis miring di seluruh layar kamera
	if is_raining:
		for rd in _raindrops:
			var rp := cam_center + Vector2(float(rd["ox"]), float(rd["oy"]))
			draw_line(rp, rp + Vector2(-4.0, 14.0), Color(0.72, 0.88, 1.0, 0.58), 1.5)

	var font: Font = ThemeDB.fallback_font
	for pop in _popups:
		var alpha: float = clampf(pop["life"] / 0.35, 0.0, 1.0)
		var txt: String = pop["text"]
		var tw: float = font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		var pos: Vector2 = pop["pos"] - Vector2(tw * 0.5, 0.0)
		var col: Color = pop["color"]
		col.a = alpha
		draw_string(font, pos + Vector2(1, 1), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0, 0, 0, 0.75 * alpha))
		draw_string(font, pos, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, col)
