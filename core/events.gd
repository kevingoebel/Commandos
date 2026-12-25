extends Node
## Signals between systems that do not know each other. Available everywhere as Events.

## Something can be heard within the given radius.
@warning_ignore("unused_signal")
signal noise_made(position: Vector3, radius: float)
## A guard calls for help. The point is where the trouble is.
@warning_ignore("unused_signal")
signal guard_shouted(guard: Enemy, point: Vector3)
@warning_ignore("unused_signal")
signal alarm_changed(active: bool)
## A guard was found without his uniform, so someone may be wearing it.
@warning_ignore("unused_signal")
signal uniform_missed(kind: EnemyData)
## Someone who was rescued now takes orders.
@warning_ignore("unused_signal")
signal operative_joined(operative: Operative)
## A short message for the player.
@warning_ignore("unused_signal")
signal notice(text: String)
