extends RefCounted
# Which rendered sprite sets the hero wears: body by armour, weapon overlay by
# weapon (`look` keys in data/items.gd), by class and gender: hero_<class>_<g>_<look>,
# hero_w_<g>_<look>. Not saved.

static func body_set(inv) -> String:
	var cls: String = inv.hero_class if inv.hero_class != "" else "sellsword"
	return "hero_%s_%s_%s" % [cls, inv.hero_gender, _look(inv, "armour", "bare")]


# "" with no weapon.
static func weapon_set(inv) -> String:
	if inv.equipped.get("weapon", "") == "":
		return ""
	return "hero_w_%s_%s" % [inv.hero_gender, _look(inv, "weapon", "rusty")]


static func _look(inv, slot: String, fallback: String) -> String:
	var id: String = inv.equipped.get(slot, "")
	if id == "":
		return fallback
	var look: String = inv.info(id).get("look", "")
	return look if look != "" else fallback


# The equipment window's picture of him (ui/hero/, tools/render_portraits.py): his body, and what he holds on the same canvas ("" for nothing).
static func picture(inv) -> Array[String]:
	var out: Array[String] = [body_set(inv).replace("hero_", "body_"), weapon_set(inv).replace("hero_w_", "arm_")]
	return out
