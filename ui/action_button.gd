class_name ActionButton
extends Button
## A button that does the same as a key on the keyboard, and shows which key that is.

@export var action: StringName


func _ready() -> void:
	# Keyboard focus would steal the arrow keys from the camera.
	focus_mode = Control.FOCUS_NONE
	if action:
		var key := InputMap.action_get_events(action)[0] as InputEventKey
		($Key as Label).text = OS.get_keycode_string(key.physical_keycode).replace("Escape", "Esc")
		pressed.connect(_send)


func _send() -> void:
	for down: bool in [true, false]:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = down
		Input.parse_input_event(event)
