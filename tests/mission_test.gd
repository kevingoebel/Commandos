class_name MissionTest
extends Node
## Base for tests that play a whole level.

var _main: Node
var _level: Node
var _operative: Operative
var _spy: Operative


func _start_mission(path: String, without_guards := false) -> void:
	MissionManager.mission = load(path)
	_main = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(_main)
	_level = _main.get_node("World/Level")
	_operative = _level.get_node("Operatives/GreenBeret")
	_spy = _level.get_node("Operatives/Spy")
	if without_guards:
		for guard: Node in get_tree().get_nodes_in_group("enemies"):
			guard.free()
	# Navigation takes longer to be ready in a large level.
	await _wait(30)


## Plays for two minutes. Every guard must reach every stop of its route, and none may notice the
## operatives where they start.
func _watch_guards(count: int) -> void:
	var guards := get_tree().get_nodes_in_group("enemies")
	assert(guards.size() == count, str(guards.size()))
	var seen := {}
	for guard: Enemy in guards:
		seen[guard] = {}
	for i in 7200:
		await get_tree().physics_frame
		for guard: Enemy in guards:
			seen[guard][guard.patrol_state.index % maxi(guard.route.get_child_count(), 1) if guard.route else 0] = true
			assert(guard.perception.suspicion == 0.0, "%s sees the start" % guard.name)
	for guard: Enemy in guards:
		assert(guard.states.current == guard.duty_state(), String(guard.name))
		if guard.route:
			assert(seen[guard].size() == guard.route.get_child_count(), "%s only reaches %s" % [guard.name, seen[guard]])


## Checks that the Spy can walk to the places, without climbing walls or swimming.
func _check_walks(places: Array[Vector3]) -> void:
	var map := _spy.get_world_3d().navigation_map
	for place: Vector3 in places:
		var path := NavigationServer3D.map_get_path(map, _spy.global_position, place, true, 0b101011)
		# Things to use are within reach from 2.1 m.
		assert(path[-1].distance_to(place) < 2.2, "%s ends at %s" % [place, path[-1]])


func _go(who: Operative, to: Vector3) -> void:
	who.order_move(to, true)
	await _until(who.is_idle)
	assert(who.global_position.distance_to(to) < 0.8, "At %s instead of %s" % [who.global_position, to])


func _until(condition: Callable) -> void:
	for i in 6000:
		await get_tree().physics_frame
		if condition.call():
			return
	assert(false, "Still waiting: Green Beret at %s, Spy at %s, %s" % [_operative.global_position, _spy.global_position, MissionManager.facts])


func _wait(physics_frames: int) -> void:
	for i in physics_frames:
		await get_tree().physics_frame
