extends RefCounted
# Which rendered sprite sets the hero wears: body by armour, weapon overlay by
# weapon (`look` keys in data/items.gd), by class and gender: hero_<class>_<g>_<look>,
# hero_w_<g>_<look>; a helmet by its look and the head it fits (T219, tools/helmets.py), hero_h_<g>[h]_<look>, the "h" over
# the Ashcaller's hood. Not saved.

static func body_set(inv) -> String:
	var cls: String = inv.hero_class if inv.hero_class != "" else "sellsword"
	return "hero_%s_%s_%s" % [cls, inv.hero_gender, _look(inv, "armour", "bare")]


# "" with no weapon.
static func weapon_set(inv) -> String:
	if inv.equipped.get("weapon", "") == "":
		return ""
	return "hero_w_%s_%s" % [inv.hero_gender, _look(inv, "weapon", "rusty")]


# "" bareheaded.
static func helm_set(inv) -> String:
	if inv.worn("head") == "":
		return ""
	return "hero_h_%s%s_%s" % [inv.hero_gender, "h" if inv.hero_class == "ashcaller" else "", _look(inv, "head", "cap")]


static func _look(inv, slot: String, fallback: String) -> String:
	var id: String = inv.equipped.get(slot, "")
	if id == "":
		return fallback
	var look: String = inv.info(id).get("look", "")
	return look if look != "" else fallback


# The equipment window's picture of him (ui/hero/, tools/render_portraits.py): his body, what is on his head and what he holds, on the
# same canvas ("" for nothing). The woman Sellsword's knots of hair stand out past any helmet: under one she has pictures without.
static func picture(inv) -> Array[String]:
	var body := body_set(inv)
	var helm := helm_set(inv)
	if helm != "":
		helm = "helm_%s_%s_%s" % [body.split("_")[1], inv.hero_gender, _look(inv, "head", "cap")]
		if body.begins_with("hero_sellsword_f"):
			body += "_tucked"
	var out: Array[String] = [body.replace("hero_", "body_"), helm, weapon_set(inv).replace("hero_w_", "arm_")]
	return out
