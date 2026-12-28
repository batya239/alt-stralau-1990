# Setting of the whole peninsula (`setting_lib.py`, `20_setting.py`, `21_all.py`, `setting_cams.json`)

Build: `20_setting.py -- <project> out/setting.blend`, then `21_all.py -- <project> <out.blend>`. Options of 21: `append` (copy buildings instead of linking), `blocks` (grey stand-ins for missing buildings, tests only), `setting=<file>`. Cameras s1..s8 are in `setting_cams.json` (`[x,y]` = on the ground, eye 1.6 m; `[x,y,z]` = free). Rebuild the setting when `scene.json` changes. Paving, plants, trees and sleepers are point clouds with instances (object property `scatter`).

## Documented (from scene.json and its sources, see SOURCES.md)
- Terrain, shoreline, street lines, tree places and sizes, boats, huts, ring railway line, works siding in setts with asphalt beside it, brick wall below the railway.
- Grass, bare and bright yard areas follow the masks made from the 1990 aerial photo.
- Krachtstrasse between u 1158 and 1278: built by `street.py` itself, with trees, lamps and cars placed as in `04_scene.py`; sky, sun and view settings are executed from `04_scene.py`.
- Large cast slabs with weeds in the joints: photo A4 (glassworks yard, 1997). Which yards have them is assumed.

## Judged by eye
- Street widths, kerb heights, gutters, pavement bands, fence kinds, lamps, poles and wires as in `web/src/main.js`. Kerbs at corners are rounded here; main.js cuts them.
- Colours of asphalt, stones, ground, grass and water.

## Assumed
- Surface types where scene.json assumes them (setts in Bahrfeldtstrasse and Shipyard lane), lamps and cars in side streets.
- Small-stone paving up to the walls of Alt-Stralau 10-12 and the Weidner works, sloping to the house base.
- Railway bridge, abutments, retaining wall, number of tracks, signal tower spot.
- Extra trees in Treptower Park where crowns merge in the aerial photo (`park trees`).

## Invented
- Tree species and shapes, shrubs, weeds, gates in the gaps main.js leaves, hut and barge details, car choice and number plates, far trees, haze and ground beyond the terrain data.

## Left out or open
- Horizon buildings are today's (`far.json`), not those of 1990.
- Rails seen in Alt-Stralau in 1972 (photo B3) are not in scene.json and not built.
- Reliefs of the memorial, street name signs, brewery gate and Binnenschiffahrt sign (`signs.js`) and yard props are not built.
- Ground is 0.35-0.65 m above the base of s894, s835, t25, t50, t116, t130 at one side, because the pavement is higher there. Where it falls more than 0.5 m below a base (t49, t58, t117) a concrete foundation strip closes the gap.
- The four lamps in Krachtstrasse have their arms towards the houses, copied from `04_scene.py`.
- Glassworks and other chimneys belong to the building files.
