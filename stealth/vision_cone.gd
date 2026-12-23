class_name VisionCone
extends MeshInstance3D
## Draws what a guard can see on the ground. The strong part sees everyone, and the faint part
## only operatives who stand up. Walls cut it off.

const RAYS := 28
const UPDATE_SECONDS := 0.05
## Aims at the chest of a standing operative.
const AIM_HEIGHT := 1.0
const GROUND_OFFSET := 0.06
const NEAR_ALPHA := 0.34
const FAR_ALPHA := 0.14

@export var enemy: Enemy

var _mesh := ImmediateMesh.new()
var _until_update := randf() * UPDATE_SECONDS


func _ready() -> void:
	mesh = _mesh


func _process(delta: float) -> void:
	_until_update -= delta
	if _until_update > 0.0 or not is_visible_in_tree():
		return
	_until_update = UPDATE_SECONDS
	if enemy.states.current is HelplessState:
		_mesh.clear_surfaces()
	else:
		_draw_cone()


func _draw_cone() -> void:
	var data := enemy.data
	var near_range := data.vision_range * data.near_part
	var color := Color(0.35, 0.95, 0.3).lerp(Color(1.0, 0.85, 0.1), minf(enemy.perception.suspicion * 2.0, 1.0))
	if (enemy.states.current as EnemyState).is_hostile():
		color = Color(1.0, 0.15, 0.1)

	var eyes := enemy.perception.global_position
	var space := get_world_3d().direct_space_state
	var directions: Array[Vector3] = []
	var lengths: Array[float] = []
	for i in RAYS + 1:
		var angle := deg_to_rad(data.vision_angle_degrees) * (float(i) / RAYS - 0.5)
		var direction := Vector3.BACK.rotated(Vector3.UP, angle)
		var end := enemy.global_position + enemy.global_basis * direction * data.vision_range
		end.y += AIM_HEIGHT
		var hit := space.intersect_ray(
				PhysicsRayQueryParameters3D.create(eyes, end, Perception.SIGHT_MASK))
		directions.append(direction)
		lengths.append(data.vision_range * (1.0 if hit.is_empty() \
				else eyes.distance_to(hit["position"]) / eyes.distance_to(end)))

	_mesh.clear_surfaces()
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in RAYS:
		_add_band(directions, lengths, i, 0.0, near_range, Color(color, NEAR_ALPHA))
		_add_band(directions, lengths, i, near_range, data.vision_range, Color(color, FAR_ALPHA))
	_mesh.surface_end()


func _add_band(directions: Array[Vector3], lengths: Array[float], i: int,
		from: float, to: float, color: Color) -> void:
	var corners: Array[Vector3] = [
		directions[i] * minf(from, lengths[i]), directions[i] * minf(to, lengths[i]),
		directions[i + 1] * minf(to, lengths[i + 1]), directions[i + 1] * minf(from, lengths[i + 1]),
	]
	for corner: int in [0, 1, 2, 0, 2, 3]:
		_mesh.surface_set_color(color)
		_mesh.surface_add_vertex(corners[corner] + Vector3.UP * GROUND_OFFSET)
