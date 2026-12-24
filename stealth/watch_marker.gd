class_name WatchMarker
extends Node3D
## A mark on the ground that shows which guards can see that place. Red: they see everyone there.
## Yellow: only someone who stands. Green: nobody.

const COLOURS: Dictionary[Perception.View, Color] = {
	Perception.View.NOTHING: Color(0.35, 1.0, 0.3),
	Perception.View.STANDING: Color(1.0, 0.85, 0.15),
	Perception.View.EVERYONE: Color(1.0, 0.2, 0.12),
}
const UPDATE_SECONDS := 0.1

## The guards who see the place, and at best whom they would see there.
var watchers: Array[Enemy] = []
var view := Perception.View.NOTHING

var _until_update := 0.0

@onready var _eye: Sprite3D = $Eye
@onready var _ring: MeshInstance3D = $Ring


func _physics_process(delta: float) -> void:
	_until_update -= delta
	if visible and _until_update <= 0.0:
		_until_update = UPDATE_SECONDS
		update()


func place(point: Vector3) -> void:
	global_position = point
	show()
	update()


func remove() -> void:
	hide()
	watchers.clear()


func update() -> void:
	watchers.clear()
	view = Perception.View.NOTHING
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		var seen := guard.perception.view_of(global_position)
		if seen != Perception.View.NOTHING:
			watchers.append(guard)
			view = maxi(view, seen) as Perception.View
	_eye.modulate = COLOURS[view]
	(_ring.material_override as StandardMaterial3D).albedo_color = COLOURS[view]


## What the mark says right now, for the player.
func description() -> String:
	match view:
		Perception.View.EVERYONE:
			return "This place is being watched."
		Perception.View.STANDING:
			return "Someone who crouches is not seen here."
	return "Nobody is watching this place."
