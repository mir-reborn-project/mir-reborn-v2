extends RefCounted
# Which rendered sprite sets the hero wears: body by armour, weapon overlay by
# weapon (`look` keys in data/items.gd). Not saved.

static func body_set(inv) -> String:
	return "hero_" + _look(inv, "armour", "bare")


# "" with no weapon.
static func weapon_set(inv) -> String:
	if inv.equipped.get("weapon", "") == "":
		return ""
	return "hero_w_" + _look(inv, "weapon", "rusty")


static func _look(inv, slot: String, fallback: String) -> String:
	var id: String = inv.equipped.get(slot, "")
	if id == "":
		return fallback
	var look: String = inv.info(id).get("look", "")
	return look if look != "" else fallback
