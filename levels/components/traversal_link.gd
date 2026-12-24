@tool
class_name TraversalLink
extends Interactable
## A special way through a level: a window, ladder or climbable wall.
##
## Its navigation layers decide who can use it. Ordinary move orders only take it when there is
## no other way, because its NavigationLink3D has a very high travel cost. (Its enter cost has no
## effect in Godot 4.8.) Clicking it always uses it.

@export var prompt_text := "Climb"
## Where an operative stands before and after crossing, relative to this node.
@export var near_end := Vector3(0, 0, 0.8):
	set(value):
		near_end = value
		_update()
@export var far_end := Vector3(0, 0, -0.8):
	set(value):
		far_end = value
		_update()
## Height to clear above the highest end, such as a window sill. Zero for ladders.
@export var over_height := 0.0:
	set(value):
		over_height = value
		_update()


func _ready() -> void:
	_update()


func prompt(_operative: Operative) -> String:
	return prompt_text


## The end with the shortest ordinary walk. The end closest in a straight line can be upstairs
## or behind a locked door.
func focus_point(operative: Operative) -> Vector3:
	var ends := _ends_from(operative.global_position)
	if operative.walking_distance(ends[1]) < operative.walking_distance(ends[0]):
		ends.reverse()
	return ends[0] + Vector3.UP * focus_height


func interact(operative: Operative) -> void:
	if not operative.can_use_route(_link().navigation_layers):
		operative.notice.emit("I can't climb that.")
		return
	var ends := _ends_from(operative.global_position)
	operative.traverse(self, ends[0], ends[1])


func look_prompt(operative: Operative) -> String:
	return "Look through" if operative.can_use_route(_link().navigation_layers) else ""


func look(operative: Operative) -> void:
	var ends := _ends_from(operative.global_position)
	operative.peek(ends[1], ends[1] - ends[0])


## Both ends in world space, closest first.
func _ends_from(from: Vector3) -> Array[Vector3]:
	var near := to_global(near_end)
	var far := to_global(far_end)
	if from.distance_squared_to(near) <= from.distance_squared_to(far):
		return [near, far]
	return [far, near]


## Applies the exported values to the child nodes, also in the editor.
func _update() -> void:
	if is_node_ready():
		_link().start_position = near_end
		_link().end_position = far_end


func _link() -> NavigationLink3D:
	return $NavigationLink3D
