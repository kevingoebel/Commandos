class_name HidingPlace
extends Interactable
## A haystack, cupboard or bin where bodies can be hidden. Hidden bodies are never found.

@export var display_name := "haystack"
@export var capacity := 2

var bodies: Array[Enemy] = []


func prompt() -> String:
	return "Hide a body in the %s" % display_name


func interact(operative: Operative) -> void:
	if operative.carrying == null:
		operative.notice.emit("I have no body to hide.")
	elif bodies.size() >= capacity:
		operative.notice.emit("There is no more room in the %s." % display_name)
	else:
		var body := operative.put_down()
		body.hide_away()
		bodies.append(body)
