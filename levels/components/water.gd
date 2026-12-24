@tool
class_name Water
extends StaticBody3D
## A rectangle of water that operatives with the swim ability can cross. Place it at the height
## of the surface, at most 0.2 m below its banks, and bake the level's navigation mesh again.

const DEPTH := 3.0
## Swimmers on their way around a hole cut its corners by less than this.
const HOLE_EDGE := 0.5
## Matches the agent radius of the level's navigation mesh, so the two meshes meet at the bank.
const BANK_MARGIN := 0.4
## Baked navigation meshes float this far above the ground. Meshes only join at similar heights.
const MESH_HEIGHT := 0.2
## Keeps ordinary orders out of the water when there is any way around.
const AVOIDED_COST := 1000.0

@export var size := Vector2(4.0, 4.0):
	set(value):
		size = value
		_update()
## How far the visible surface continues under sloping banks. Nobody swims there.
@export var overlap := 0.0:
	set(value):
		overlap = value
		_update()
## Parts where nobody can swim, such as a ship or a quay, on the local X and Z axes. Leave out
## the 0.4 m beside a bank that swimmers should be able to reach. Such water must not have
## anything to stand on below the surface.
@export var holes: Array[Rect2] = []:
	set(value):
		holes = value
		_update()


var _reasons := {}


func _ready() -> void:
	set_process(not Engine.is_editor_hint())
	_update()


func _process(_delta: float) -> void:
	# The river is heard from its nearest point.
	var camera := get_viewport().get_camera_3d() as TacticalCamera
	if camera:
		var focus := to_local(camera.focus)
		var half := size / 2.0
		($Flow as Node3D).position = Vector3(
				clampf(focus.x, -half.x, half.x), 0.0, clampf(focus.z, -half.y, half.y))


func contains(point: Vector3) -> bool:
	return distance_inside(point) > 0.0 and absf(point.y - global_position.y) < 0.5


## Horizontal distance to the nearest bank. Negative outside the water.
func distance_inside(point: Vector3) -> float:
	var local := to_local(point)
	var distance := minf(size.x / 2.0 - absf(local.x), size.y / 2.0 - absf(local.z))
	for hole in holes:
		var away := maxf(
				maxf(hole.position.x - local.x, local.x - hole.end.x),
				maxf(hole.position.y - local.z, local.z - hole.end.y))
		distance = minf(distance, away + HOLE_EDGE)
	return distance


## While someone swims here or was sent here, routes across are as good as any. Otherwise a
## swimmer would return to the nearest bank and walk around. Each reason has a name of its own.
# shortcut: affects every swimmer, so give each their own region once two operatives can swim.
func set_wanted(reason: String, wanted: bool) -> void:
	if wanted:
		_reasons[reason] = true
	else:
		_reasons.erase(reason)
	($SwimArea as NavigationRegion3D).travel_cost = AVOIDED_COST if _reasons.is_empty() else 1.0


func _update() -> void:
	if not is_node_ready():
		return
	var box := BoxShape3D.new()
	box.size = Vector3(size.x, 0.1, size.y)
	($CollisionShape3D as CollisionShape3D).shape = box
	($Surface as Node3D).scale = Vector3(size.x + overlap * 2.0, 1.0, size.y + overlap * 2.0)

	# Removes the bed from the level's navigation mesh, which adds the bank margin itself.
	var half := size / 2.0
	var obstacle: NavigationObstacle3D = $Bed
	obstacle.position.y = -DEPTH
	obstacle.height = DEPTH + 0.5
	obstacle.vertices = _rectangle(half)
	# Water with holes has no bed. The obstacle would cut away the banks inside the rectangle.
	obstacle.affect_navigation_mesh = holes.is_empty()

	var mesh := NavigationMesh.new()
	mesh.cell_size = ProjectSettings.get_setting("navigation/3d/default_cell_size")
	mesh.cell_height = ProjectSettings.get_setting("navigation/3d/default_cell_height")
	_fill(mesh, Rect2(-half, size).grow(BANK_MARGIN))
	var swim_area: NavigationRegion3D = $SwimArea
	swim_area.position.y = MESH_HEIGHT
	swim_area.navigation_mesh = mesh


## Covers the area with cells that share their corners, except where there are holes.
func _fill(mesh: NavigationMesh, area: Rect2) -> void:
	var cuts_x: Array[float] = [area.position.x, area.end.x]
	var cuts_z: Array[float] = [area.position.y, area.end.y]
	for hole in holes:
		cuts_x.append_array([hole.position.x, hole.end.x])
		cuts_z.append_array([hole.position.y, hole.end.y])
	cuts_x.sort()
	cuts_z.sort()
	var corners := PackedVector3Array()
	for z in cuts_z:
		for x in cuts_x:
			corners.append(Vector3(x, 0, z))
	mesh.vertices = corners
	for i in cuts_z.size() - 1:
		for j in cuts_x.size() - 1:
			var middle := Vector2(cuts_x[j] + cuts_x[j + 1], cuts_z[i] + cuts_z[i + 1]) / 2.0
			if cuts_x[j] == cuts_x[j + 1] or cuts_z[i] == cuts_z[i + 1] \
					or holes.any(func(hole: Rect2) -> bool: return hole.has_point(middle)):
				continue
			var first := i * cuts_x.size() + j
			var below := first + cuts_x.size()
			mesh.add_polygon(PackedInt32Array([first, first + 1, below + 1, below]))


func _rectangle(half: Vector2) -> PackedVector3Array:
	return PackedVector3Array([
		Vector3(-half.x, 0, -half.y), Vector3(half.x, 0, -half.y),
		Vector3(half.x, 0, half.y), Vector3(-half.x, 0, half.y),
	])
