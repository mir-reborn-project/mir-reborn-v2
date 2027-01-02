| 2027-01-02 | Owner request: potions in small, medium and large, packs of six that open in the bag at a second tap, sold by Odric, and a new bottle | DONE | ~35; 4.9M tokens (0.3M new), 23 steps, Opus | local: playthrough, supply, shop, economy, hud, equipment, mana, stones, screen_fit, skills, light, classes, saves, yard_leave, power, builds, levels, names, load_size pass; the pull request's check is the rest | Three sizes of potion and tonic share the belt's 20 places and the ring drinks the largest that is not wasted; packs stack in the bag, drop from chests and the two bosses; the shop has Supplies and Gear tabs; the bottle re-rendered to the owner's four notes (no neck, rounder, brown cap, string). |

Parking lot:
- The three salts have no icon: blank slots in Odric's Supplies (older than this; items/salt.png is the Salts ring's bottle and could serve)
- Balance: the bosses were weighed (T203, fight_bot.gd) with ten small potions; large ones heal four times as much a sip at the same gold, sold from level 9
- tools/mockups/ui_preview.gd still tints items/potion.png blue for the tonic: the new bottle has items/tonic.png
