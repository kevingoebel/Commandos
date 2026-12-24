extends MissionTest
## The benchmark scene of the new look: the new models have to play like the old ones.

const MISSION := "res://levels/benchmark/benchmark.tres"
const HOUSE := Vector3(-8, 0, -4)

var _guard: Enemy


func test_large_bushes_hide_who_crouches() -> void:
	await _begin()
	_guard.states.change_to(_guard.idle_state)
	_guard.set_physics_process(false)
	for kind: String in ["Hazel1", "Hawthorn1", "Privet1"]:
		var bush: Node3D = _level.get_node("Navigation/" + kind)
		_operative.global_position = bush.global_position
		_guard.global_position = bush.global_position + Vector3(0, 0, 4.0)
		_guard.look_at(bush.global_position, Vector3.UP, true)
		await _wait(5)
		assert(_guard.perception.visible_point(_operative) != Vector3.INF, kind + ": standing up shows the head")
		_operative.toggle_crouch()
		await _wait(5)
		assert(_guard.perception.visible_point(_operative) == Vector3.INF, kind)
		_operative.toggle_crouch()


func test_fences_block_the_way_but_not_the_view() -> void:
	await _begin()
	var fence: Node3D = _level.get_node("Navigation/Fence1")
	var across := fence.global_basis.z.normalized() * 1.5
	_guard.states.change_to(_guard.idle_state)
	_guard.set_physics_process(false)
	_operative.global_position = fence.global_position + across
	_guard.global_position = fence.global_position - across
	_guard.look_at(_operative.global_position, Vector3.UP, true)
	_operative.toggle_crouch()
	await _wait(5)
	assert(_guard.perception.visible_point(_operative) != Vector3.INF)
	var path := NavigationServer3D.map_get_path(_operative.get_world_3d().navigation_map,
			_operative.global_position, _guard.global_position, true, 1)
	var length := 0.0
	for i in range(1, path.size()):
		length += path[i].distance_to(path[i - 1])
	assert(length > 6.0, "Only around the end of the fence: %.1f m" % length)


func test_every_floor_can_be_reached() -> void:
	await _begin()
	_guard.free()
	for place: Vector3 in [HOUSE + Vector3(-2, 0, 0), HOUSE + Vector3(3, 3, 1), HOUSE + Vector3(-1, 6, -2.5), Vector3(6, 0, -10), Vector3(-1, 0, 13)]:
		_operative.order_move(place, true)
		await _until(_operative.is_idle)
		assert(_operative.global_position.distance_to(place) < 0.8, "%s instead of %s" % [_operative.global_position, place])


func test_the_gallery_shows_every_model_with_shared_materials() -> void:
	await _start_level("res://levels/gallery/gallery.tres")
	var shown := 0
	for model: Node in _level.get_children():
		if not model.scene_file_path.begins_with("res://assets/models/"):
			continue
		shown += 1
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			for i in mesh.mesh.get_surface_count():
				var material := mesh.mesh.surface_get_material(i)
				# Plain colours, such as iron, stay in the model.
				assert(material.resource_path.begins_with("res://assets/materials/") or material is StandardMaterial3D)
				assert(not material.resource_name.begins_with("twigs") or material is ShaderMaterial, material.resource_name)
	assert(shown > 60, str(shown))


func _begin() -> void:
	await _start_level(MISSION)
	_guard = _level.get_node("Enemies/YardGuard")


func _start_level(mission: String) -> void:
	MissionManager.mission = load(mission)
	_main = (load("res://core/main.tscn") as PackedScene).instantiate()
	add_child(_main)
	_level = _main.get_node("World/Level")
	_operative = _level.get_node("Operatives/GreenBeret")
	await _wait(10)
