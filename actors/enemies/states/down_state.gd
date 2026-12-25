class_name DownState
extends HelplessState
## Unconscious or dead. Unconscious guards wake up, unless they are carried or hidden.

const UNCONSCIOUS_SECONDS := 60.0
## A guard who is found wakes up sooner, with help from the finder.
const FOUND_SECONDS := 4.0
const WAKE_HEALTH := 50.0

var wakes_in := 0.0
## Taken from behind, a guard falls forward instead of on his back.
# shortcut: not saved, so after loading he lies on his back; save it if players notice.
var falls_forward := false


func enter() -> void:
	super()
	wakes_in = UNCONSCIOUS_SECONDS
	enemy.interaction.lie_down(falls_forward)
	enemy.add_to_group("bodies")


func exit() -> void:
	super()
	enemy.interaction.get_up()
	falls_forward = false
	enemy.remove_from_group("bodies")
	enemy.discovered = false
	enemy.missed = false
	enemy.tied = false


func animate(model: CharacterModel) -> void:
	model.show_part("Rifle", enemy.carrier == null)
	if enemy.carrier:
		model.play(&"carried")
		falls_forward = false
		enemy.interaction.lie_down()
	elif model.current() == &"carried":
		model.play(&"down")
	elif model.current() != &"down":
		model.play(&"collapse" if falls_forward else &"die")


func update(delta: float) -> void:
	if enemy.carrier or enemy.hidden_away:
		return
	enemy.stand_still(delta)
	if enemy.health.condition != Health.Condition.UNCONSCIOUS or enemy.drugged:
		return
	if not enemy.tied:
		wakes_in -= delta
	if enemy.discovered:
		enemy.tied = false
		wakes_in = minf(wakes_in, FOUND_SECONDS)
	if wakes_in <= 0.0:
		enemy.health.wake_up(WAKE_HEALTH)
		if enemy.uniform_taken:
			Events.uniform_missed.emit(enemy.data)
		enemy.point_of_interest = enemy.global_position
		enemy.states.change_to(enemy.alert_state)
