extends "res://tests/guard_test.gd"
## Every state must be recognisable by its animation.

const BEHIND := POST + Vector3(-4, 0, 0)
const FAR_AWAY := Vector3(14, 0, -14)


func test_moving_operatives_walk_run_and_sneak() -> void:
	await _start(FAR_AWAY)
	assert(_operative.model.current() == &"idle")
	_operative.order_move(FAR_AWAY + Vector3(-8, 0, 0))
	await _wait(20)
	assert(_operative.model.current() == &"walk")
	_operative.order_move(FAR_AWAY + Vector3(-8, 0, 0), true)
	await _wait(5)
	assert(_operative.model.current() == &"run")
	_operative.crouching = true
	await _wait(5)
	assert(_operative.model.current() == &"crouch_walk")


func test_takedown_and_carrying() -> void:
	await _start(BEHIND)
	_operative.crouching = true
	_operative.order_interact(_guard.interaction)
	while _operative.states.current != _operative.attack_state:
		await _wait(1)
	await _wait(2)
	assert(_operative.model.current() == &"takedown")
	assert(_guard.model.current() == &"held")
	await _wait(90)
	assert(_guard.model.current() == &"collapse", "Falls away from the attacker")
	_operative.pick_up(_guard)
	await _wait(2)
	assert(_operative.model.current() == &"carry_idle")
	assert(_guard.model.current() == &"carried")
	_operative.put_down()
	await _wait(2)
	assert(_guard.model.current() == &"down")


func test_guards_look_around_and_aim() -> void:
	await _start(FAR_AWAY)
	var shown: Array[StringName] = []
	for state: EnemyState in [_guard.suspicious_state, _guard.alert_state]:
		_guard.point_of_interest = _guard.global_position
		_guard.states.change_to(state)
		await _wait(2)
		shown.append(_guard.model.current())
	assert(shown == ([&"look_around", &"aim"] as Array[StringName]), str(shown))
	_guard.shoot(_operative)
	assert(_guard.model.current() == &"aim", "There is no shot without a line of sight")


func test_a_loaded_body_already_lies_down() -> void:
	await _start(FAR_AWAY)
	_guard.health.kill()
	var state := _guard.save_state()
	_guard.load_state(state, {})
	await _wait(2)
	assert(_guard.model.current() == &"down")


func test_disguise_swaps_the_cap_for_a_helmet() -> void:
	await _start(FAR_AWAY)
	_operative.queue_free()
	var spy: Operative = (load("res://actors/operatives/operative.tscn") as PackedScene).instantiate()
	spy.data = load("res://actors/operatives/spy/spy.tres")
	_level.add_child(spy)
	var skeleton: Skeleton3D = spy.model.find_children("*", "Skeleton3D", true, false)[0]
	assert((skeleton.get_node("Cap") as Node3D).visible)
	assert(not skeleton.has_node("Helmet"))
	var jacket := (skeleton.get_node("Body") as MeshInstance3D).mesh
	(spy.get_ability(&"disguise") as Disguise).put_on(spy, load("res://actors/enemies/sentry/sentry.tres") as EnemyData)
	assert(not (skeleton.get_node("Cap") as Node3D).visible)
	assert((skeleton.get_node("Helmet") as Node3D).visible)
	assert((skeleton.get_node("Body") as MeshInstance3D).mesh != jacket)
	(spy.get_ability(&"disguise") as Disguise).put_on(spy, load("res://actors/enemies/camp_guard/camp_guard.tres") as EnemyData)
	assert(skeleton.find_children("Helmet*", "", true, false).size() == 1, "The second uniform replaces the first")


func test_every_character_has_all_animations() -> void:
	var everyone: Array[StringName] = [&"idle", &"turn", &"walk", &"run", &"talk", &"die", &"down", &"carried"]
	var operatives: Array[StringName] = [&"crouch_idle", &"crouch_walk", &"climb", &"swim",
			&"tread_water", &"punch", &"takedown", &"throw", &"kneel", &"carry_idle", &"carry_walk"]
	var guards: Array[StringName] = [&"look_around", &"search", &"aim", &"shoot", &"held", &"collapse", &"sit", &"enjoy"]
	_check_animations("res://actors/operatives/green_beret/green_beret.tres", everyone + operatives)
	_check_animations("res://actors/operatives/spy/spy.tres", everyone + operatives)
	_check_animations("res://actors/enemies/sentry/sentry.tres", everyone + guards)


func _check_animations(path: String, names: Array[StringName]) -> void:
	var model: Node = (load(path).get("model") as PackedScene).instantiate()
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	for animation: StringName in names:
		assert(player.has_animation(animation), "%s: %s" % [path, animation])
	model.free()
