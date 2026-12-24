class_name ObjectiveList
extends RichTextLabel
## The numbered objectives of the current mission, and how they stand.

const DONE := "[color=#86c45c][s]%s[/s][/color]"
const FAILED := "[color=#e0604c]%s (failed)[/color]"


func _ready() -> void:
	MissionManager.facts_changed.connect(_refresh)
	_refresh()


func _refresh() -> void:
	var lines := PackedStringArray()
	for objective: ObjectiveData in MissionManager.mission.objectives:
		var line := "%d. %s" % [lines.size() + 1, objective.description]
		if objective.optional:
			line += " (optional)"
		if MissionManager.is_failed(objective):
			line = FAILED % line
		# Something to avoid is only certain once the mission is over.
		elif MissionManager.is_met(objective) \
				and (not objective.avoid or MissionManager.status == MissionManager.Status.WON):
			line = DONE % line
		lines.append(line)
	text = "\n".join(lines)
