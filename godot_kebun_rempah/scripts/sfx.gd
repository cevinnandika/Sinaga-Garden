extends Node
## sfx.gd (Autoload: Sfx)
## Audio & Musik Latar Akustik Kalimba Nusantara lembut (tanpa square-wave kasar)
## tanpa file audio eksternal! Tekan [M] untuk mute/unmute musik latar.

const SAMPLE_RATE: int = 22050
var _streams: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []
var _bgm_player: AudioStreamPlayer = null
var _next_player: int = 0
var bgm_muted: bool = false


func _ready() -> void:
	for i in range(6):
		var p := AudioStreamPlayer.new()
		p.volume_db = -10.0
		add_child(p)
		_players.append(p)

	_streams["click"] = _make_soft_tone(420.0, 340.0, 0.032, 0.12, 0.05)
	_streams["till"] = _make_thud(125.0, 58.0, 0.09, 0.22)
	_streams["mine"] = _make_kalimba_chime([587.33, 440.0], 0.045, 0.18)
	_streams["plant"] = _make_soft_tone(270.0, 410.0, 0.075, 0.16, 0.08)
	_streams["water"] = _make_water_drop(0.15, 0.18)
	_streams["harvest"] = _make_kalimba_chime([523.25, 659.25], 0.075, 0.18)
	_streams["coin"] = _make_kalimba_chime([659.25, 880.0], 0.07, 0.17)
	_streams["sleep"] = _make_kalimba_chime([261.63, 329.63, 392.0, 523.25], 0.11, 0.17)
	_streams["meow"] = _make_soft_tone(540.0, 690.0, 0.15, 0.16, 0.14)
	_streams["error"] = _make_soft_tone(205.0, 155.0, 0.095, 0.15, 0.04)

	# Musik Latar Kalimba Desa Nusantara (32 ketukan akustik santai & adem)
	_bgm_player = AudioStreamPlayer.new()
	_bgm_player.volume_db = -22.0
	_bgm_player.stream = _make_nusantara_bgm()
	add_child(_bgm_player)
	_bgm_player.play()


func toggle_bgm() -> bool:
	bgm_muted = not bgm_muted
	if _bgm_player != null:
		_bgm_player.volume_db = -80.0 if bgm_muted else -22.0
	return not bgm_muted


func play(sfx_name: String) -> void:
	if not _streams.has(sfx_name) or _players.is_empty():
		return
	var p: AudioStreamPlayer = _players[_next_player]
	_next_player = (_next_player + 1) % _players.size()
	p.stream = _streams[sfx_name]
	p.play()


func _build_wav(samples: PackedByteArray, loop: bool = false) -> AudioStreamWAV:
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = SAMPLE_RATE
	wav.stereo = false
	wav.data = samples
	if loop:
		wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
		wav.loop_begin = 0
		wav.loop_end = samples.size() / 2
	return wav


func _write_s16(buf: PackedByteArray, idx: int, val: float) -> void:
	var s: int = clampi(int(val * 32767.0), -32768, 32767)
	buf[idx * 2] = s & 0xFF
	buf[idx * 2 + 1] = (s >> 8) & 0xFF


func _make_soft_tone(f_start: float, f_end: float, dur: float, amp: float, warm_harm: float) -> AudioStreamWAV:
	var count: int = int(SAMPLE_RATE * dur)
	var data := PackedByteArray()
	data.resize(count * 2)
	var phase: float = 0.0
	for i in range(count):
		var t: float = float(i) / float(maxi(1, count))
		var freq: float = lerpf(f_start, f_end, t)
		phase += TAU * freq / float(SAMPLE_RATE)
		var env: float = minf(1.0, t * 28.0) * pow(1.0 - t, 1.6)
		var wave: float = sin(phase) * (1.0 - warm_harm) + sin(phase * 2.0) * warm_harm
		_write_s16(data, i, wave * env * amp)
	return _build_wav(data)


func _make_thud(f_start: float, f_end: float, dur: float, amp: float) -> AudioStreamWAV:
	var count: int = int(SAMPLE_RATE * dur)
	var data := PackedByteArray()
	data.resize(count * 2)
	var phase: float = 0.0
	var lp: float = 0.0
	for i in range(count):
		var t: float = float(i) / float(maxi(1, count))
		var freq: float = lerpf(f_start, f_end, t)
		phase += TAU * freq / float(SAMPLE_RATE)
		lp = lp * 0.82 + randf_range(-1.0, 1.0) * 0.18
		var env: float = minf(1.0, t * 35.0) * exp(-t * 5.2)
		var wave: float = sin(phase) * 0.78 + lp * 0.22
		_write_s16(data, i, wave * env * amp)
	return _build_wav(data)


func _make_water_drop(dur: float, amp: float) -> AudioStreamWAV:
	var count: int = int(SAMPLE_RATE * dur)
	var data := PackedByteArray()
	data.resize(count * 2)
	var lp: float = 0.0
	var phase: float = 0.0
	for i in range(count):
		var t: float = float(i) / float(maxi(1, count))
		lp = lp * 0.78 + randf_range(-1.0, 1.0) * 0.22
		phase += TAU * (320.0 + 380.0 * t) / float(SAMPLE_RATE)
		var env: float = sin(t * PI)
		var wave: float = lp * 0.55 + sin(phase) * 0.45 * (1.0 - t)
		_write_s16(data, i, wave * env * amp)
	return _build_wav(data)


func _make_kalimba_chime(notes: Array, note_dur: float, amp: float) -> AudioStreamWAV:
	var per_note: int = int(SAMPLE_RATE * note_dur)
	var tail: int = int(SAMPLE_RATE * 0.14)
	var total: int = per_note * notes.size() + tail
	var acc := PackedFloat32Array()
	acc.resize(total)
	for n_idx in range(notes.size()):
		var freq: float = float(notes[n_idx])
		var start_i: int = n_idx * per_note
		var span: int = per_note + tail
		for j in range(span):
			if start_i + j >= total:
				break
			var t: float = float(j) / float(SAMPLE_RATE)
			var nt: float = float(j) / float(maxi(1, span))
			var env: float = minf(1.0, nt * 24.0) * exp(-nt * 4.2)
			var val: float = (sin(TAU * freq * t) * 0.85 + sin(TAU * freq * 2.0 * t) * 0.15) * env * amp
			acc[start_i + j] += val
	var data := PackedByteArray()
	data.resize(total * 2)
	for i in range(total):
		_write_s16(data, i, acc[i])
	return _build_wav(data)


func _make_nusantara_bgm() -> AudioStreamWAV:
	## Melodi kalimba/angklung akustik santai 32 ketukan dengan jeda bernapas.
	var melody := [
		329.63, 0.0, 392.00, 440.00, 392.00, 0.0, 329.63, 293.66,
		261.63, 0.0, 293.66, 329.63, 293.66, 0.0, 0.0, 0.0,
		392.00, 0.0, 440.00, 523.25, 440.00, 0.0, 392.00, 329.63,
		293.66, 329.63, 392.00, 0.0, 329.63, 0.0, 0.0, 0.0,
	]
	var bass_seq := [
		130.81, 0.0, 0.0, 0.0, 196.00, 0.0, 0.0, 0.0,
		174.61, 0.0, 0.0, 0.0, 196.00, 0.0, 0.0, 0.0,
		130.81, 0.0, 0.0, 0.0, 220.00, 0.0, 0.0, 0.0,
		174.61, 0.0, 196.00, 0.0, 130.81, 0.0, 0.0, 0.0,
	]
	var step_dur: float = 0.46
	var per_step: int = int(SAMPLE_RATE * step_dur)
	var total: int = per_step * melody.size()
	var acc := PackedFloat32Array()
	acc.resize(total)
	var ring_m: int = int(SAMPLE_RATE * 1.15)
	var ring_b: int = int(SAMPLE_RATE * 1.85)
	for s_idx in range(melody.size()):
		var base_i: int = s_idx * per_step
		var mf: float = float(melody[s_idx])
		if mf > 0.0:
			for j in range(ring_m):
				var t: float = float(j) / float(SAMPLE_RATE)
				var env: float = minf(1.0, t * 40.0) * exp(-t * 3.4)
				var val: float = (sin(TAU * mf * t) * 0.88 + sin(TAU * mf * 2.0 * t) * 0.12) * env * 0.22
				acc[(base_i + j) % total] += val
		var bf: float = float(bass_seq[s_idx])
		if bf > 0.0:
			for j in range(ring_b):
				var t: float = float(j) / float(SAMPLE_RATE)
				var env: float = minf(1.0, t * 14.0) * exp(-t * 1.6)
				var val: float = sin(TAU * bf * t) * env * 0.16
				acc[(base_i + j) % total] += val
	var data := PackedByteArray()
	data.resize(total * 2)
	for i in range(total):
		_write_s16(data, i, acc[i])
	return _build_wav(data, true)
