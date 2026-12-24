extends HSlider
## Sets the volume of the whole game, and remembers it on this computer.

const PATH := "user://settings.cfg"
const DEFAULT := 0.8

var _settings := ConfigFile.new()


func _ready() -> void:
	max_value = 1.0
	step = 0.05
	_settings.load(PATH)
	value = _settings.get_value("audio", "volume", DEFAULT)
	_apply(value)
	value_changed.connect(_apply)
	drag_ended.connect(func(_changed: bool) -> void: _save())
	focus_exited.connect(_save)


func _apply(volume: float) -> void:
	AudioServer.set_bus_volume_linear(0, volume)


func _save() -> void:
	_settings.set_value("audio", "volume", value)
	_settings.save(PATH)
