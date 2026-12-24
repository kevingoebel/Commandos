class_name PeekView
extends PanelContainer
## What the selected operative sees through a door, a window or over an edge. The mouse turns the
## view, and nobody notices.

const TURN := deg_to_rad(80.0)
const TILT := deg_to_rad(25.0)

## Set by the HUD.
var operative: Operative

@onready var _camera: Camera3D = %Camera


func _process(_delta: float) -> void:
	visible = operative != null and operative.peeking
	if visible:
		var mouse := get_viewport().get_mouse_position() / get_viewport_rect().size * 2.0 - Vector2.ONE
		_camera.global_transform = operative.peek_eye \
				* Transform3D(Basis.from_euler(Vector3(-mouse.y * TILT, -mouse.x * TURN, 0.0)), Vector3.ZERO)
