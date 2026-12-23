extends "res://tests/guard_test.gd"
## Attacks, damage, bodies and the alarm.

const BEHIND := POST + Vector3(-4, 0, 0)
const FAR_AWAY := Vector3(14, 0, -14)


func test_silent_takedown_from_behind() -> void:
	await _start(BEHIND)
	# Close by, but looking the other way.
	var witness := _add_guard(POST + Vector3(3, 0, 0), Vector3.RIGHT)
	_operative.crouching = true
	await _attack()
	assert(_guard.health.condition == Health.Condition.DEAD)
	assert(_operative.health.current == _operative.health.maximum)
	assert(witness.states.current == witness.idle_state, "Nobody heard it")


func test_fist_fight_knocks_out() -> void:
	await _start(POST + Vector3(3, 0, 0))
	await _wait(60)
	assert(_guard.is_watching(_operative))
	await _attack()
	assert(_guard.health.condition == Health.Condition.UNCONSCIOUS)
	assert(not _operative.is_down())


func test_unconscious_guard_wakes_up() -> void:
	await _start(FAR_AWAY)
	_guard.health.take_damage(1000.0, POST, false)
	await _wait(3000)
	assert(_state() == "Down", _state())
	await _until_state("Alert", 900)
	assert(not _guard.is_down())
	await _until_state("Idle", 3600)


func test_guard_shoots_operative_dead() -> void:
	await _start(POST + Vector3(6, 0, 0))
	await _wait(200)
	assert(_operative.health.current < _operative.health.maximum)
	assert(not _operative.is_down())
	await _wait(500)
	assert(_operative.is_down())
	_operative.order_move(FAR_AWAY)
	assert(_operative.states.current == _operative.dead_state)
	await _until_state("Idle", 3600)


func test_guards_do_not_shoot_through_cover() -> void:
	# On either side of the low wall, which runs from x -12 to -6 at z 6.
	await _start(Vector3(-9, 0, 5), Vector3(-9, 0, 9), Vector3.FORWARD)
	_operative.crouching = true
	await _wait(30)
	_guard.shoot(_operative)
	assert(_operative.health.current == _operative.health.maximum)
	_operative.crouching = false
	await _wait(30)
	var head := _operative.head_position()
	assert(_guard.perception.visible_point(_operative).is_equal_approx(head), "Only the head shows")
	_guard.shoot(_operative)
	assert(_operative.health.current < _operative.health.maximum)


func test_dying_during_a_takedown_frees_the_guard() -> void:
	await _start(BEHIND)
	_operative.crouching = true
	_operative.order_interact(_guard.interaction)
	await _until_state("Held", 600)
	_operative.health.kill()
	assert(_state() == "Alert", _state())
	assert(not _guard.is_down())


func test_new_orders_end_a_fight() -> void:
	await _start(POST + Vector3(2, 0, 0))
	await _wait(40)
	_operative.order_interact(_guard.interaction)
	while _operative.states.current != _operative.attack_state:
		await get_tree().physics_frame
	_operative.order_move(FAR_AWAY, true)
	assert(_operative.states.current == _operative.ground_state)


func test_dead_body_raises_the_alarm() -> void:
	await _start(FAR_AWAY)
	var alarm := _add_alarm()
	var changes: Array[bool] = []
	Events.alarm_changed.connect(changes.append)
	var body := _add_guard(POST + Vector3(4, 0, 0), Vector3.RIGHT)
	var distant := _add_guard(Vector3(10, 0, 14), Vector3.RIGHT)
	distant.data = distant.data.duplicate()
	distant.data.shout_range = 0.0
	await _wait(5)
	body.health.kill()
	await _wait(80)
	assert(body.discovered)
	assert(alarm.active)
	assert(distant.states.current == distant.search_state, String(distant.states.current.name))
	assert(_guard.perception.alertness == Alarm.ALERTNESS)
	alarm.quiet_seconds = 5.0
	await _wait(600)
	assert(not alarm.active)
	assert(_guard.perception.alertness == 1.0)
	assert(changes == [true, false], str(changes))


func test_unconscious_body_is_woken_without_an_alarm() -> void:
	await _start(FAR_AWAY)
	var alarm := _add_alarm()
	var body := _add_guard(POST + Vector3(4, 0, 0), Vector3.RIGHT)
	await _wait(5)
	body.health.take_damage(1000.0, POST, false)
	await _wait(420)
	assert(not body.is_down())
	assert(not alarm.active)


func test_long_fight_raises_the_alarm() -> void:
	await _start(POST + Vector3(7, 0, 0))
	var alarm := _add_alarm()
	_operative.health.current = 10000.0
	await _until_state("Combat", 240)
	await _wait(200)
	assert(not alarm.active)
	await _wait(60)
	assert(alarm.active)


func test_carrying_and_hiding_a_body() -> void:
	await _start(BEHIND)
	var alarm := _add_alarm()
	var haystack := _add_hiding_place(POST + Vector3(0, 0, -7))
	_operative.crouching = true
	await _attack()
	await _use(_guard.interaction)
	assert(_operative.carrying == _guard)
	assert(_operative.stance() == "Carrying a body")
	assert(_operative.ground_speed() < _operative.data.walk_speed)
	assert(not _operative.can_use_route(4), "No climbing with a body")
	await _use(haystack)
	assert(_operative.carrying == null)
	assert(haystack.bodies == [_guard])
	assert(_operative.can_use_route(4))
	# Another guard looks straight at the haystack.
	_operative.global_position = FAR_AWAY
	var visitor := _add_guard(POST + Vector3(4, 0, -7), Vector3.LEFT)
	await _wait(200)
	assert(visitor.states.current == visitor.idle_state)
	assert(not alarm.active)


func test_hidden_unconscious_guard_stays_hidden() -> void:
	await _start(BEHIND)
	var haystack := _add_hiding_place(POST + Vector3(0, 0, -7))
	_guard.health.take_damage(1000.0, POST, false)
	await _use(_guard.interaction)
	await _use(haystack)
	await _wait(3700)
	assert(_state() == "Down", _state())


func test_putting_a_body_down() -> void:
	await _start(BEHIND)
	_guard.health.kill()
	await _use(_guard.interaction)
	_operative.order_move(POST + Vector3(0, 0, -3))
	await _until_arrived()
	assert(_guard.global_position.y > 1.0, "On the shoulders")
	_operative.put_down()
	await _wait(5)
	assert(_guard.global_position.distance_to(_operative.global_position) < 0.3)
	assert(_guard.is_in_group("bodies"))


func test_hiding_place_can_be_full() -> void:
	await _start(BEHIND)
	var haystack := _add_hiding_place(POST + Vector3(0, 0, -7))
	haystack.capacity = 0
	_guard.health.kill()
	await _use(_guard.interaction)
	await _use(haystack)
	assert(_operative.carrying == _guard)


func test_abilities_decide_who_fights_and_carries() -> void:
	await _start(BEHIND)
	for ability: Ability in _operative.abilities.get_children():
		ability.free()
	var notices: Array[String] = []
	_operative.notice.connect(notices.append)
	_operative.crouching = true
	await _use(_guard.interaction)
	assert(not _guard.is_down())
	_guard.health.kill()
	await _use(_guard.interaction)
	assert(_operative.carrying == null)
	assert(notices == ["I can't fight him.", "I can't carry him."], str(notices))


func test_losing_operatives() -> void:
	var main: Node = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await _wait(5)
	var controller: PlayerController = main.get_node("PlayerController")
	var hud: Control = main.get_node("UI/HUD")
	var first := controller.selected
	first.health.take_damage(40.0, Vector3.ZERO)
	assert((hud.get_node("%HealthBar") as ProgressBar).value == 60.0)
	first.health.kill()
	assert(controller.selected != first and controller.selected != null)
	assert(not (hud.get_node("%Failed") as Control).visible)
	controller.select(first)
	assert(controller.selected != first, "The dead cannot be selected")
	controller.selected.health.kill()
	assert((hud.get_node("%Failed") as Control).visible)


func test_clicking_a_guard_attacks_him() -> void:
	var main: Node = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(main)
	var controller: PlayerController = main.get_node("PlayerController")
	var guard: Enemy = main.get_node("World/Level/Enemies/RiverGuard")
	controller.camera.focus_on(guard.global_position)
	await _wait(60)
	controller.set_process(false)
	controller._hover(controller.camera.unproject_position(guard.global_position + Vector3.UP))
	assert(controller.hovered == guard.interaction)
	assert(controller.hovered.prompt() == "Attack")


func test_save_ids_in_the_guarded_level() -> void:
	var main: Node = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(main)
	var seen: Array[StringName] = []
	for node: Node in main.find_children("*", "PhysicsBody3D", true, false):
		var id: Variant = null
		if node is Enemy:
			id = (node as Enemy).save_id
		elif node is Interactable and not node is TraversalLink and not node is EnemyInteraction:
			id = (node as Interactable).save_id
		if id != null:
			assert(id != &"" and not seen.has(id), String(node.name))
			seen.append(id)
	assert(seen.size() == 14, str(seen))


func _add_alarm() -> Alarm:
	var alarm := Alarm.new()
	_level.add_child(alarm)
	return alarm


func _add_hiding_place(at: Vector3) -> HidingPlace:
	var place: HidingPlace = (load("res://levels/components/hiding_place.tscn") as PackedScene).instantiate()
	place.position = at
	_level.add_child(place)
	return place


func _attack() -> void:
	await _use(_guard.interaction)
	assert(_guard.is_down())


func _use(target: Interactable) -> void:
	_operative.order_interact(target)
	await _until_arrived()


func _until_arrived() -> void:
	for i in 1500:
		await get_tree().physics_frame
		if _operative.is_idle():
			return
	assert(false, "Still busy: %s" % _operative.stance())
