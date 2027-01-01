| 2027-01-01 | Owner request: a AAA equipment window, all the conventional armour slots and an image of the hero | DONE | ~45; 11.2M tokens (0.4M new), 43 steps, Opus, helpers 0.1M | draft 1 green (run 829); the final commit's run is the pull request's check | The Bag tab opens the hero in a niche as he is dressed, fourteen slots, his numbers, a comparison and the bag; 51 pictures rendered at eye level; the Lookout REVISE 6/10 and Weatherby REVISE 5/10 on draft 1, fixed but for the item icons; over the 40-call budget for a second render of every picture (doubled hands and neck holes the field's 88 px never showed). |

Parking lot:
- Gear: only weapon, chest and rings have items; the other ten kinds of slot wait on the owner's loot decision (GEAR.md), then on what of them is drawn on him
- Balance: two rings count at once now; tools/balance.py and T203's boss table were weighed with one
- The item icons (items/, 64 px) read small and plain in the equipment window (the Lookout): re-render larger
- The field's hero sets draw the base body's own undyed brows over the dyed pair (render_chars.setup_ue; fixed for the equipment window's pictures only)
