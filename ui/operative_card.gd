class_name OperativeCard
extends Button
## One operative at the bottom of the screen: portrait, stance, health and what they carry.

const DIMMED := Color(1, 1, 1, 0.22)
const DEAD := Color(0.35, 0.3, 0.3)
## More would make the card wider. The backpack shows them all.
const SHOWN_ITEMS := 3

var operative: Operative

@onready var health_bar: ProgressBar = %HealthBar


func show_operative(shown: Operative, number: int) -> void:
	operative = shown
	(%Number as Label).text = str(number)
	(%Portrait as TextureRect).texture = operative.data.portrait
	operative.stance_changed.connect(_refresh)
	operative.health.changed.connect(_refresh)
	operative.inventory.changed.connect(_refresh)
	_refresh()


func show_selected(selected: bool) -> void:
	(%Selected as Control).visible = selected


func _refresh() -> void:
	tooltip_text = "%s\n%s" % [operative.data.display_name, operative.stance()]
	(%Stand as Control).modulate = DIMMED if operative.crouching else Color.WHITE
	(%Crouch as Control).modulate = Color.WHITE if operative.crouching else DIMMED
	(%Portrait as Control).modulate = DEAD if operative.is_down() else Color.WHITE
	health_bar.max_value = operative.health.maximum
	health_bar.value = operative.health.current
	for icon: Node in %Items.get_children():
		icon.queue_free()
	_add_icon(operative.data.emblem)
	for item: ItemData in operative.inventory.items.slice(0, SHOWN_ITEMS):
		_add_icon(item.icon)


func _add_icon(texture: Texture2D) -> void:
	var icon := TextureRect.new()
	icon.texture = texture
	icon.custom_minimum_size = Vector2(28, 28)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	%Items.add_child(icon)
