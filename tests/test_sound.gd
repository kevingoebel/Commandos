extends "res://tests/guard_test.gd"
## What players hear. Everything guards react to must be audible.

const STEPS: AudioStream = preload("res://assets/audio/footstep_ground.tres")
const WHISTLE: AudioStream = preload("res://assets/audio/whistle.ogg")
const FAR_AWAY := Vector3(14, 0, -14)


func test_footsteps_are_heard_unless_crouching() -> void:
	await _start(FAR_AWAY)
	_operative.crouching = true
	_operative.order_move(FAR_AWAY + Vector3(-3, 0, 0))
	await _wait(60)
	assert(_playing(STEPS) == 0)
	_operative.crouching = false
	await _wait(30)
	assert(_playing(STEPS) > 0)


func test_whistle_and_shots_are_heard() -> void:
	await _start(POST + Vector3(5, 0, 0))
	(_operative.get_ability(&"whistle") as Ability).activate(_operative)
	assert(_playing(WHISTLE) == 1)
	_guard.shoot(_operative)
	assert(_playing(_guard.data.weapon.sound) == 1)


func test_guards_say_what_they_notice() -> void:
	await _start(FAR_AWAY)
	_guard.states.change_to(_guard.suspicious_state)
	assert(_playing(_guard.data.asking_voice) == 1)
	_guard.states.change_to(_guard.alert_state)
	assert(_playing(_guard.data.halt_voice) == 1)


func test_the_siren_sounds_during_an_alarm() -> void:
	await _start(FAR_AWAY)
	var alarm := Alarm.new()
	alarm.quiet_seconds = 1.0
	_level.add_child(alarm)
	alarm.raise(FAR_AWAY)
	assert((alarm.get_child(0) as AudioStreamPlayer).playing)
	await _wait(1800)
	assert(not alarm.active)
	assert(not (alarm.get_child(0) as AudioStreamPlayer).playing)


func test_a_sabotaged_machine_falls_silent() -> void:
	await _start(FAR_AWAY)
	var radio: SabotagePoint = (load("res://levels/components/sabotage_point.tscn") as PackedScene).instantiate()
	radio.hum = WHISTLE
	radio.sound = WHISTLE
	_level.add_child(radio)
	var player: AudioStreamPlayer3D = radio.get_node("Hum")
	assert(player.playing)
	radio.interact(_operative)
	assert(player.playing, "It takes a moment")
	await _wait(200)
	assert(not player.playing)


func test_loading_a_game_makes_no_noise() -> void:
	await _start(FAR_AWAY)
	Sound.muted = true
	_guard.health.kill()
	assert(_level.find_children("*", "AudioStreamPlayer3D", true, false).is_empty())
	Sound.muted = false


func test_loops_repeat() -> void:
	for file: String in ResourceLoader.list_directory("res://assets/audio/"):
		if file.ends_with("_loop.ogg"):
			assert((load("res://assets/audio/" + file) as AudioStreamOggVorbis).loop, file)


func _playing(stream: AudioStream) -> int:
	return _level.find_children("*", "AudioStreamPlayer3D", true, false).filter(
			func(player: AudioStreamPlayer3D) -> bool: return player.stream == stream).size()
