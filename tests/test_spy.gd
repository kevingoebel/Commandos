extends "res://tests/guard_test.gd"
## The second operative: disguise and distraction, and working with the Green Beret.

const IN_FRONT := POST + Vector3(5, 0, 0)
const FAR_AWAY := Vector3(14, 0, -14)

const SENTRY: EnemyData = preload("res://actors/enemies/sentry/sentry.tres")
const OFFICER: EnemyData = preload("res://actors/enemies/officer/officer.tres")

var _spy: Operative


func test_takes_the_uniform_of_a_guard_who_is_down() -> void:
	await _start_with_spy(POST + Vector3(0, 0, -3))
	assert(_guard.interaction.prompt(_spy) == "Talk to guard")
	_guard.health.kill()
	assert(_guard.interaction.prompt(_operative) == "Pick up body")
	assert(_guard.interaction.prompt(_spy) == "Take uniform")
	await _use(_guard.interaction)
	assert(_disguise().worn)
	assert(_guard.uniform_taken)
	assert(_guard.interaction.prompt(_spy) == "Pick up body")


func test_a_uniform_can_be_taken_once() -> void:
	await _start_with_spy(POST + Vector3(0, 0, -3))
	_guard.health.kill()
	_guard.lose_uniform()
	await _use(_guard.interaction)
	assert(not _disguise().worn)


func test_guards_recognise_the_spy_without_a_uniform() -> void:
	await _start_with_spy(IN_FRONT)
	await _until_state("Alert", 200)


func test_a_uniform_fools_guards() -> void:
	await _start_with_spy(IN_FRONT, true)
	_spy.order_move(IN_FRONT + Vector3(0, 0, -2))
	await _wait(200)
	assert(_guard.perception.suspicion == 0.0)
	assert(_state() == "Idle")


func test_crouching_gives_the_spy_away() -> void:
	await _start_with_spy(IN_FRONT, true)
	_spy.crouching = true
	await _until_state("Alert", 200)


func test_running_gives_the_spy_away() -> void:
	await _start_with_spy(POST + Vector3(5, 0, 3), true)
	_spy.order_move(POST + Vector3(5, 0, -20), true)
	for i in 120:
		await get_tree().physics_frame
		if _guard.perception.suspicion > 0.0:
			return
	assert(false, "Nobody noticed")


func test_guards_on_edge_look_at_faces() -> void:
	await _start_with_spy(IN_FRONT, true)
	_guard.states.change_to(_guard.search_state)
	assert(not _guard.is_fooled_by(_spy))
	_guard.states.change_to(_guard.idle_state)
	assert(_guard.is_fooled_by(_spy))
	_guard.perception.alertness = Alarm.ALERTNESS
	assert(not _guard.is_fooled_by(_spy), "During an alarm")


func test_talking_lets_the_green_beret_sneak_up() -> void:
	# The Green Beret is in plain view of the post, crouching at a distance.
	await _start_with_spy(POST + Vector3(-3, 0, 0), true)
	await _use(_guard.interaction)
	assert(_state() == "Talking", _state())
	await _wait(60)
	assert(_guard.global_basis.z.x < -0.9, "Looks at the spy")
	_operative.global_position = POST + Vector3(6, 0, 0)
	_operative.crouching = true
	await _wait(5)
	_operative.order_interact(_guard.interaction)
	for i in 900:
		await get_tree().physics_frame
		if _guard.is_down():
			break
	assert(_guard.health.condition == Health.Condition.DEAD)


func test_walking_away_ends_the_talk() -> void:
	await _start_with_spy(POST + Vector3(3, 0, 0), true)
	await _use(_guard.interaction)
	assert(_state() == "Talking", _state())
	_spy.order_move(POST + Vector3(6, 0, 0))
	await _until_state("Idle", 400)


func test_talking_needs_a_uniform() -> void:
	await _start_with_spy(POST + Vector3(-3, 0, 0))
	var notices: Array[String] = []
	_spy.notice.connect(notices.append)
	await _use(_guard.interaction)
	assert(_state() != "Talking")
	assert(notices == ["I need a uniform that fools him, and he must not be on edge."], str(notices))


func test_an_officer_sees_through_the_uniform_of_a_sentry() -> void:
	await _start_with_spy(IN_FRONT, true)
	_guard.data = OFFICER
	assert(not _guard.is_fooled_by(_spy))
	_disguise().put_on(_spy, OFFICER)
	assert(_guard.is_fooled_by(_spy))
	_guard.data = SENTRY
	assert(_guard.is_fooled_by(_spy), "An officer's uniform fools everyone")


func test_a_better_uniform_replaces_the_old_one() -> void:
	await _start_with_spy(POST + Vector3(0, 0, -3), true)
	_guard.health.kill()
	assert(_guard.interaction.prompt(_spy) == "Pick up body", "One sentry's uniform is enough")
	_guard.data = OFFICER
	assert(_guard.interaction.prompt(_spy) == "Take uniform")
	await _use(_guard.interaction)
	assert(_disguise().uniform == OFFICER)


func test_an_undressed_body_gives_the_uniform_away() -> void:
	await _start_with_spy(FAR_AWAY, true)
	var body := _add_guard(POST + Vector3(4, 0, 0), Vector3.RIGHT)
	await _wait(2)
	body.lose_uniform()
	body.health.kill()
	await _until_state("Alert", 60)
	assert(_disguise().known and not _guard.is_fooled_by(_spy))
	_disguise().put_on(_spy, SENTRY)
	assert(not _disguise().known, "A fresh uniform is safe again")


func test_an_officers_uniform_survives_the_body_of_a_sentry() -> void:
	await _start_with_spy(FAR_AWAY)
	_disguise().put_on(_spy, OFFICER)
	Events.uniform_missed.emit(SENTRY)
	assert(not _disguise().known)


func test_sabotage_in_view_gives_the_spy_away() -> void:
	await _start_with_spy(IN_FRONT, true)
	var machine: SabotagePoint = (load("res://levels/components/sabotage_point.tscn") as PackedScene).instantiate()
	_level.add_child(machine)
	machine.global_position = IN_FRONT + Vector3(0, 0, 1)
	await _wait(60)
	assert(_guard.perception.suspicion == 0.0)
	machine.interact(_spy)
	assert(not machine.done)
	assert(_spy.is_low() and _spy.head_position().y < Operative.CROUCHING_HEIGHT)
	await _until_state("Alert", 200)


func test_the_disguise_is_saved() -> void:
	await _start_with_spy(FAR_AWAY, true)
	_guard.lose_uniform()
	var spy_state := _spy.save_state()
	var guard_state := _guard.save_state()
	_level.free()
	await _start_with_spy(FAR_AWAY)
	assert(not _disguise().worn)
	_spy.load_state(spy_state, {})
	_guard.load_state(guard_state, {})
	assert(_disguise().worn)
	assert(_guard.uniform_taken)


func _start_with_spy(spy_at: Vector3, disguised := false) -> void:
	await _start(FAR_AWAY + Vector3(2, 0, 0))
	_spy = (load("res://actors/operatives/operative.tscn") as PackedScene).instantiate()
	_spy.data = load("res://actors/operatives/spy/spy.tres")
	_spy.position = spy_at
	_level.get_node("Operatives").add_child(_spy)
	if disguised:
		_disguise().put_on(_spy, load("res://actors/enemies/sentry/sentry.tres") as EnemyData)
	await _wait(5)


func _disguise() -> Disguise:
	return _spy.get_ability(&"disguise")


func _use(target: Interactable) -> void:
	_spy.order_interact(target)
	for i in 900:
		await get_tree().physics_frame
		if _spy.is_idle():
			return
	assert(false, "Still busy")
