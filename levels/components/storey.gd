class_name Storey
extends Node3D
## One floor of a building. Its origin is at floor level.
##
## Children are either structure (walls, floors, stairs) or contents (physics bodies, such as
## doors and containers) and lamps. Hidden structure keeps casting shadows so the lighting does not change.
## Outer walls belong in the "outer_walls" group, with their local +Z axis pointing outdoors. They
## may be parts of an imported building.

const OUTER_WALLS := &"outer_walls"


## Hides the whole storey, or only the outer walls between the camera and the interior.
## to_camera is a horizontal direction. Zero keeps every wall.
func update_view(hidden_from_view: bool, to_camera: Vector3) -> void:
	for child: Node in get_children():
		if child is CollisionObject3D:
			(child as CollisionObject3D).visible = not hidden_from_view
		elif child is Light3D:
			(child as Light3D).visible = not hidden_from_view
		else:
			_show_structure(child, not hidden_from_view, to_camera)


func _show_structure(node: Node, shown: bool, to_camera: Vector3) -> void:
	if node.is_in_group(OUTER_WALLS) and (node as Node3D).global_basis.z.dot(to_camera) > 0.1:
		shown = false
	var geometry := node as GeometryInstance3D
	if geometry:
		var setting := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shown \
				else GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		# Setting it again, even to the same value, redraws the shadows of every lamp nearby.
		if geometry.cast_shadow != setting:
			geometry.cast_shadow = setting
	for child: Node in node.get_children():
		_show_structure(child, shown, to_camera)
