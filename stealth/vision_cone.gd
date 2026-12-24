class_name VisionCone
extends MeshInstance3D
## Draws what a guard can see on the ground. The strong part sees everyone, and the faint part
## only operatives who stand up. Walls cut it off.

const RAYS := 40
const UPDATE_SECONDS := 0.05
## Aims at the chest of a standing operative.
const AIM_HEIGHT := 1.0
const GROUND_OFFSET := 0.07
const LINE_WIDTH := 0.07
const LINE_ALPHA := 0.85
## The surface gets stronger towards its far edge.
const NEAR_ALPHA := Vector2(0.20, 0.36)
const FAR_ALPHA := Vector2(0.10, 0.22)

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


## True while the guard is on to someone, so the player should see where it looks.
func is_important() -> bool:
	return enemy.perception.suspicion > 0.0 or (enemy.states.current as EnemyState).is_hostile()


func _draw_cone() -> void:
	var data := enemy.data
	var near_range := data.vision_range * data.near_part
	var color := Color(0.30, 0.90, 0.35).lerp(Color(1.0, 0.85, 0.1), minf(enemy.perception.suspicion * 2.0, 1.0))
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
		end.y += AIM_HEIGHT - enemy.lookout_height
		var hit := space.intersect_ray(
				PhysicsRayQueryParameters3D.create(eyes, end, Perception.SIGHT_MASK))
		directions.append(direction)
		lengths.append(data.vision_range * (1.0 if hit.is_empty() \
				else eyes.distance_to(hit["position"]) / eyes.distance_to(end)))

	# Nobody can look straight down, so there is a blind spot below a high post.
	var start := enemy.lookout_height
	position.y = GROUND_OFFSET - enemy.lookout_height
	var line := Color(color.lightened(0.25), LINE_ALPHA)
	_mesh.clear_surfaces()
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in RAYS:
		_add_band(directions, lengths, i, start, near_range, Color(color, NEAR_ALPHA.x), Color(color, NEAR_ALPHA.y))
		_add_band(directions, lengths, i, maxf(near_range, start), data.vision_range, Color(color, FAR_ALPHA.x), Color(color, FAR_ALPHA.y))
		_add_band(directions, lengths, i, near_range - LINE_WIDTH, near_range, line, line)
		# The outline follows whatever cuts off the view.
		var edge := maxf(minf(lengths[i], lengths[i + 1]), start)
		_add_band(directions, lengths, i, edge - LINE_WIDTH, maxf(edge, start), line, line)
	for i: int in [0, RAYS]:
		_add_side(directions[i], start, maxf(lengths[i], start), line)
	_mesh.surface_end()


func _add_band(directions: Array[Vector3], lengths: Array[float], i: int,
		from: float, to: float, near_color: Color, far_color: Color) -> void:
	_add_quad([
		directions[i] * minf(from, lengths[i]), directions[i] * minf(to, lengths[i]),
		directions[i + 1] * minf(to, lengths[i + 1]), directions[i + 1] * minf(from, lengths[i + 1]),
	], [near_color, far_color, far_color, near_color])


func _add_side(direction: Vector3, from: float, to: float, color: Color) -> void:
	var across := direction.cross(Vector3.UP) * LINE_WIDTH / 2.0
	_add_quad([
		direction * from - across, direction * to - across,
		direction * to + across, direction * from + across,
	], [color, color, color, color])


func _add_quad(corners: Array[Vector3], colors: Array[Color]) -> void:
	for i: int in [0, 1, 2, 0, 2, 3]:
		_mesh.surface_set_color(colors[i])
		_mesh.surface_add_vertex(corners[i])
