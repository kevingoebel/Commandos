extends "res://levels/benchmark/benchmark.gd"
## Shows every generated model with its name and number of triangles, in the light of the benchmark
## scene. New models appear by themselves. See art_source/generate.py.

const MODELS := "res://assets/models/"
const ROOMS: Array[String] = ["vegetation/trees", "vegetation/bushes", "vegetation/grass", "vegetation/plants",
		"vegetation/forest_floor", "environment/rocks", "environment/fences", "environment/props"]
## Buildings are shown whole, not in parts.
const BUILDINGS: Array[String] = ["res://levels/buildings/farmhouse_02.tscn", "res://levels/buildings/barn_02.tscn"]
const WIDTH := 46.0
const GAP := 1.0

var _x := -WIDTH / 2.0
var _z := 0.0
var _depth := 0.0


func _ready() -> void:
	super()
	for path: String in BUILDINGS:
		_show(path)
	for room: String in ROOMS:
		_new_row()
		_write(room, Vector3(-WIDTH / 2.0 - 5.0, 0.3, _z + 2.0), 0.022, false)
		_z += 1.5
		for file: String in ResourceLoader.list_directory(MODELS + room):
			if file.ends_with(".glb"):
				_show(MODELS + room + "/" + file)


func _show(path: String) -> void:
	var model: Node3D = (load(path) as PackedScene).instantiate()
	add_child(model)
	var box := AABB()
	var triangles := 0
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var part := (model.global_transform.affine_inverse() * mesh.global_transform) * mesh.get_aabb()
		box = part if triangles == 0 else box.merge(part)
		for i in mesh.mesh.get_surface_count():
			triangles += (mesh.mesh as ArrayMesh).surface_get_array_index_len(i) / 3 if mesh.mesh is ArrayMesh else 0
	var title := "%s\n%d" % [path.get_file().get_basename(), triangles]
	# Room for the name, too.
	var width := maxf(box.size.x, 1.7)
	if _x + width > WIDTH / 2.0:
		_new_row()
	model.position = Vector3(_x + width / 2.0 - box.get_center().x, 0, _z - box.position.z)
	_write(title, Vector3(_x + width / 2.0, 0.3, _z + box.size.z + 0.8), 0.011, true)
	_x += width + GAP
	_depth = maxf(_depth, box.size.z + 1.0)


func _new_row() -> void:
	_x = -WIDTH / 2.0
	_z += _depth + 1.5
	_depth = 0.0


func _write(text: String, place: Vector3, pixel: float, centred: bool) -> void:
	var label := Label3D.new()
	label.text = text
	label.font = load("res://assets/fonts/BarlowCondensed-Medium.ttf")
	label.pixel_size = pixel
	label.position = place
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if centred else HORIZONTAL_ALIGNMENT_LEFT
	add_child(label)
