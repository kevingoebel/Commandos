extends "res://tests/guard_test.gd"
## What every operative can do: lure, tie up, search, heal and share.

const FAR_AWAY := Vector3(14, 0, -14)
const BEHIND := POST + Vector3(-4, 0, 0)
const CIGARETTES: ItemData = preload("res://inventory/items/cigarettes.tres")
const WINE: ItemData = preload("res://inventory/items/wine.tres")
const KIT: ItemData = preload("res://inventory/items/first_aid_kit.tres")
const TIN: ItemData = preload("res://inventory/items/food_tin.tres")
const CLOCK: ItemData = preload("res://inventory/items/alarm_clock.tres")
const PILLS: ItemData = preload("res://inventory/items/sleeping_pills.tres")
const DRUGGED_WINE: ItemData = preload("res://inventory/items/drugged_wine.tres")


func test_cigarettes_lure_a_guard_away() -> void:
	await _start(BEHIND)
	_operative.inventory.add(CIGARETTES)
	var place := POST + Vector3(5, 0, 2)
	_operative.throw(CIGARETTES, place)
	assert(not _operative.inventory.has(CIGARETTES))
	await _until_state("Lured", 90)
	# Out of sight, or the guard would see the operative on his way back.
	_operative.global_position = FAR_AWAY
	_operative.order_move(FAR_AWAY)
	await _wait(400)
	assert(_guard.global_position.distance_to(place) < 1.5)
	assert(_guard.inventory.has(CIGARETTES), "Can be taken back from the guard")
	assert(_state() == "Lured", "Still smoking")
	await _until_state("Idle", 1800)
	assert(_guard.global_position.distance_to(POST) < 0.5)


func test_wine_puts_a_guard_to_sleep() -> void:
	await _start(FAR_AWAY)
	Pickup.drop(_level, WINE, POST + Vector3(4, 0, 0))
	await _until_state("Down", 900)
	assert(_guard.health.condition == Health.Condition.UNCONSCIOUS)
	assert(not _guard.inventory.has(WINE), "Drunk")


func test_pills_go_into_wine() -> void:
	await _start(FAR_AWAY)
	_operative.inventory.add(PILLS)
	_operative.mix(PILLS)
	assert(_operative.inventory.has(PILLS), "Nothing to put them into")
	_operative.inventory.add(WINE)
	_operative.mix(PILLS)
	assert(_operative.inventory.has(DRUGGED_WINE))
	assert(not _operative.inventory.has(PILLS) and not _operative.inventory.has(WINE))


func test_nobody_wakes_from_drugged_wine() -> void:
	await _start(FAR_AWAY)
	Pickup.drop(_level, DRUGGED_WINE, POST + Vector3(4, 0, 0))
	await _until_state("Down", 900)
	assert(_guard.health.condition == Health.Condition.UNCONSCIOUS)
	assert(_guard.interaction.prompt(_operative) == "Pick up body", "No need to tie him up")
	_guard.discovered = true
	_guard.down_state.wakes_in = 0.5
	await _wait(120)
	assert(_state() == "Down")
	assert(_guard.save_state()["drugged"])


func test_an_alarm_clock_rings_later() -> void:
	await _start(BEHIND)
	var place := POST + Vector3(-1, 0, -6)
	_operative.throw(CLOCK, place)
	assert(not _operative.inventory.has(CLOCK))
	_operative.global_position = FAR_AWAY
	_operative.order_move(FAR_AWAY)
	await _wait(400)
	assert(_state() == "Idle", "Too early")
	await _until_state("Investigate", 400)
	await _wait(300)
	assert(_guard.global_position.distance_to(place) < 2.5)


func test_taking_the_clock_back_stops_it() -> void:
	await _start(BEHIND)
	_operative.throw(CLOCK, BEHIND + Vector3(-1, 0, 0))
	assert(not _operative.inventory.has(CLOCK))
	await _wait(60)
	(get_tree().get_first_node_in_group(Pickup.DROPPED) as Pickup).interact(_operative)
	assert(_operative.inventory.has(CLOCK))
	await _wait(600)
	assert(_state() == "Idle")


func test_some_guards_stay_at_their_post() -> void:
	await _start(FAR_AWAY)
	_guard.leaves_post = false
	assert(_guard.description().contains("not leave"))
	Pickup.drop(_level, WINE, POST + Vector3(4, 0, 0))
	await _wait(120)
	assert(_state() == "Idle")
	_guard.leaves_post = true
	_guard.lookout_height = 5.0
	await _wait(120)
	assert(_state() == "Idle", "Nobody climbs down for it")


func test_only_one_guard_goes() -> void:
	await _start(FAR_AWAY)
	var other := _add_guard(POST + Vector3(0, 0, 1), Vector3.RIGHT)
	Pickup.drop(_level, CIGARETTES, POST + Vector3(5, 0, 0))
	await _wait(60)
	assert([_state(), String(other.states.current.name)].count("Lured") == 1)


func test_a_lured_guard_still_sees() -> void:
	await _start(FAR_AWAY)
	Pickup.drop(_level, CIGARETTES, POST + Vector3(5, 0, 0))
	await _until_state("Lured", 60)
	_operative.global_position = _guard.global_position + Vector3(4, 0, 0)
	await _until_state("Alert", 200)


func test_throwing_has_limits() -> void:
	await _start(BEHIND)
	_operative.inventory.add(WINE)
	_operative.throw(WINE, POST + Vector3(20, 0, 0))
	assert(_operative.inventory.has(WINE), "Too far")
	_operative.throw(WINE, POST + Vector3(0, -3, 0))
	assert(_operative.inventory.has(WINE), "Not through the ground")


func test_tied_guards_stay_down() -> void:
	await _start(BEHIND)
	_guard.health.take_damage(1000.0, POST, false)
	assert(_guard.interaction.prompt(_operative) == "Tie up")
	_operative.order_interact(_guard.interaction, true)
	await _until_state_of_operative()
	assert(_guard.tied)
	assert(_guard.interaction.prompt(_operative) == "Pick up body")
	await _wait(4200)
	assert(_guard.is_down())
	# Another guard comes by and unties him.
	_operative.global_position = FAR_AWAY
	var friend := _add_guard(POST + Vector3(-4, 0, 0), Vector3.RIGHT)
	await _until_state("Alert", 600)
	assert(not _guard.tied and not friend.is_down())


func test_new_orders_end_the_tying() -> void:
	await _start(BEHIND)
	_guard.health.take_damage(1000.0, POST, false)
	_operative.order_interact(_guard.interaction, true)
	for i in 600:
		await get_tree().physics_frame
		if _operative.states.current == _operative.work_state:
			break
	assert(_operative.states.current == _operative.work_state)
	_operative.order_move(BEHIND)
	await _wait(180)
	assert(not _guard.tied and _operative.is_idle())


func test_bodies_can_be_searched() -> void:
	await _start(BEHIND)
	_guard.inventory.add(TIN)
	assert(_guard.interaction.look_prompt(_operative).is_empty(), "Not while on duty")
	_guard.health.kill()
	_operative.order_look(_guard.interaction, true)
	await _until_state_of_operative()
	assert(_operative.searching == _guard.inventory)
	_guard.inventory.move_to(_operative.inventory, TIN)
	assert(_operative.inventory.has(TIN))
	_operative.order_move(BEHIND)
	assert(_operative.searching == null)


func test_remedies_heal() -> void:
	await _start(FAR_AWAY)
	_operative.inventory.add(TIN)
	_operative.use_remedy(TIN)
	assert(_operative.inventory.has(TIN), "Not hurt")
	_operative.health.take_damage(60.0, POST)
	_operative.use_remedy(TIN)
	assert(_operative.health.current == 80.0 and not _operative.inventory.has(TIN))
	_operative.inventory.add(KIT)
	_operative.use_remedy(KIT)
	assert(_operative.health.current == _operative.health.maximum)


func test_a_mark_shows_who_sees_a_place() -> void:
	await _start(FAR_AWAY)
	var mark: WatchMarker = (load("res://stealth/watch_marker.tscn") as PackedScene).instantiate()
	_level.add_child(mark)
	mark.place(POST + Vector3(4, 0, 0))
	assert(mark.view == Perception.View.EVERYONE and mark.watchers == [_guard])
	mark.place(POST + Vector3(11, 0, 0))
	assert(mark.view == Perception.View.STANDING)
	mark.place(POST + Vector3(-4, 0, 0))
	assert(mark.view == Perception.View.NOTHING and mark.watchers.is_empty())
	mark.place(POST + Vector3(4, 0, 0))
	_guard.health.kill()
	mark.update()
	assert(mark.view == Perception.View.NOTHING)


func test_colleagues_swap_items() -> void:
	await _start(FAR_AWAY)
	var colleague: Operative = (load("res://actors/operatives/operative.tscn") as PackedScene).instantiate()
	colleague.data = load("res://actors/operatives/spy/spy.tres")
	colleague.position = FAR_AWAY + Vector3(-5, 0, 0)
	_level.get_node("Operatives").add_child(colleague)
	colleague.inventory.add(KIT)
	_operative.order_look(colleague.exchange)
	await _until_state_of_operative()
	assert(_operative.searching == colleague.inventory)
	assert(_operative.searching.title == "Spy")
	colleague.order_move(FAR_AWAY + Vector3(-14, 0, 0))
	await _wait(300)
	assert(_operative.searching == null, "Too far apart now")


func _until_state_of_operative() -> void:
	for i in 900:
		await get_tree().physics_frame
		if _operative.is_idle():
			return
	assert(false, "Still busy at %s" % _operative.global_position)
