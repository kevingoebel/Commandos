extends Node3D
## Draws the benchmark scene with smooth edges. To pay for them, large screens get fewer lines than
## in the rest of the game: with smooth edges the difference cannot be seen, but it can be heard.
# shortcut: only this level, move it to core/main.gd when the new look is approved.

const MAX_LINES := 1200.0


func _ready() -> void:
	get_window().msaa_3d = Viewport.MSAA_4X
	# After the main scene has set its own limit.
	_limit_resolution.call_deferred()
	get_window().size_changed.connect(_limit_resolution, CONNECT_DEFERRED)


func _exit_tree() -> void:
	get_window().msaa_3d = Viewport.MSAA_DISABLED


func _limit_resolution() -> void:
	get_window().scaling_3d_scale = minf(1.0, MAX_LINES / get_window().size.y)
