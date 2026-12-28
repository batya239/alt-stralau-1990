# Rebuilding Stralau (reference date 1 May 1990) in Blender: rules for every group

The five Krachtstrasse tenements (`house.py`, `02_build.py`, stills in `renders/`) are the quality target: real depth in windows, sills, mouldings, gutters, weathered walls. Look at `renders/d_no14.png` (scaled down) and `house.py` first.

## Your files (create only these)
- `blender/g_<group>.py`: `IDS`, `build(c)`, optional `materials()` and `WEB`
- `blender/out/<group>*.blend`, `web/public/models/b/<group>.glb` and `.json` (written by the tools), notes in `blender/notes/<group>.md`, previews in `/tmp/bl/<group>/`

Do NOT edit shared files (`geo.py`, `mats.py`, `house.py`, `build.py`, `look.py`, `web.py`, `g.sh`, anything in `web/src`, `scene.json`, `SOURCES.md`). Subclass or wrap in your own module instead. If a shared file has a real bug, describe it in your report. Do not run the browser, the dev server or web tests; do not download anything or search the web; do not start agents.

## Tools (run from `blender/`)
- `./g.sh build <group> [ids]` -> `out/<group>.blend` (pass ids to build only some; faster)
- `./g.sh look <group> /tmp/bl/<group>/x <samples> x,y,z,tx,ty,tz,lens ...` -> JPGs 1200x800. 16-24 samples are enough. It waits for a lock because the graphics card is shared: use few, well-chosen views and do not render another way.
- `./g.sh web <group>` -> light version for the browser, prints the triangle count

## `c` in build(c)
`c.B[id]` building record, `c.D` whole scene.json, `c.ids` ids to build (respect it), `c.C` target collection, `c.M` materials by key (see `mats.house()`), `c.W` window library (`house.Win`), `c.lite` / `geo.LITE` light version flag, `c.P` project path.
- x east, y north in metres. Ground at a building: `b['g']-34`. `eaves_h`, `ridge_h` are heights above ground. `ring` = outline. For surviving buildings `walls` and `roofs` are survey polygons with ABSOLUTE z: subtract 34. `roof_type` for the rest.
- A wall frame: x to the right for a viewer standing outside, y INTO the house, z up (see `fr()` in `02_build.py`). The ring's direction varies: compute the sign.
- `geo.G`: `poly, box, sweep, tube, ball, wall (openings with reveals), tiles, make`. `house.House`: `put` (window unit), `sill`, `plainwall`, `blank`. `house.Win.get` makes tenement windows; make your own window builder for steel factory glazing, GDR windows, church windows, roller doors. Reuse one mesh for identical windows; name window OBJECTS `<id> ... window` so that the exporter instances them.

## Rules
1. Wall planes stay on the `ring` (within 5 cm; mouldings, bays, stairs may project), heights stay within 0.3 m: signs, collision and paths depend on them. Extend walls 0.6 m below ground.
2. Evidence first. Read what `data/photos90s.md`, `data/photos_soviet.md`, `SOURCES.md` say about your ids; look at the photos of your ids: `web/public/photos.json` (ids -> set index -> photos) with files in `web/public/photos/`, and `data/raw/{commons,photos90s,soviet,kita}`. The old look is in `web/src/main.js` (`plan`, `S90`) and `pipeline/facades_soviet.py`. Photos are references to look at; do not paste photo pixels into textures.
3. Where there is no evidence, model something plain and typical for the use, period and size. No showy inventions. Write what is documented, judged by eye, assumed, invented, per id, in `notes/<group>.md` (short).
4. Works were in use on 1 May 1990: dirty and worn, not ruined; few broken panes.
5. No surface in two places at once (flicker), no open holes, no floating parts; check roofs and rear sides from above too.
6. Materials: reuse `c.M`. New ones in `materials()` made with `mats.plaster/simple/paint/flat/glass`; Blender material names start with `<group> `. For every new one add `WEB['<material name>']`: `dict(k='plaster', tint=[r,g,b], decay=.5, tex='grey_plaster_02', size=2.9)`, `dict(k='tex', tex='<folder in web/public/ph>', tint=[r,g,b], size=1, rough=.85, metal=0)`, or `dict(k='flat', col=[r,g,b], rough=.8, metal=0, op=1)`. Linear colours. Only textures already in `web/public/ph/sizes.json`.
7. Light version: stay within your triangle budget (window units count once per kind). Use fewer bars, flat tiles and thinner detail under `c.lite`, same shapes and colours.
8. Dirt and damage come from materials, not from random geometry. Vary neighbouring buildings (seed by id), always deterministic.
9. Finish means: full build and web export both run without errors over all ids, and you looked at pictures of every landmark from two sides and of all generic types.

## Report (under 250 words)
ids done, triangles in the light version, what you saw in the final pictures, assumptions, problems left, shared-file bugs, and 2-3 good camera views `x,y,z,tx,ty,tz,lens` for stills.
