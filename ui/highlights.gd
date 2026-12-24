class_name Highlights
extends Control
## Marks everything that can be used and every guard on the screen, until the key is pressed
## again. What is inside a closed building stays secret.

const USABLE := Color(1.0, 0.87, 0.35)
const GUARD := Color(1.0, 0.25, 0.15)
const SHADOW := Color(0, 0, 0, 0.75)
const TEXT_SIZE := 17

## Set by the HUD.
var player_controller: PlayerController


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("highlight"):
		visible = not visible


func _process(_delta: float) -> void:
	if visible:
		queue_redraw()


func _draw() -> void:
	for it: Interactable in get_tree().get_nodes_in_group(Interactable.GROUP):
		if it.is_visible_in_tree() and it is not EnemyInteraction and it is not Exchange:
			_mark(it.global_position + Vector3.UP * it.focus_height, it.prompt(player_controller.selected), USABLE)
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		if guard.is_visible_in_tree():
			_mark(guard.interaction.focus_point(null), "", GUARD)


func _mark(point: Vector3, text: String, colour: Color) -> void:
	var camera := player_controller.camera
	if camera.is_position_behind(point) or Building.is_secret(get_tree(), point):
		return
	var place := camera.unproject_position(point)
	var diamond := PackedVector2Array([Vector2(0, -8), Vector2(8, 0), Vector2(0, 8), Vector2(-8, 0)])
	draw_colored_polygon(Transform2D(0.0, Vector2.ONE * 1.4, 0.0, place) * diamond, SHADOW)
	draw_colored_polygon(Transform2D(0.0, place) * diamond, colour)
	var font := get_theme_default_font()
	draw_string_outline(font, place + Vector2(14, 6), text, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT_SIZE, 6, SHADOW)
	draw_string(font, place + Vector2(14, 6), text, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT_SIZE, colour)
