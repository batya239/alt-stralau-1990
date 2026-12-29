# Alt-Stralau, 1990

A walkable 3D model of the Stralau peninsula in Berlin as it may have looked on 1 May 1990, just before the area was redeveloped. It runs in the browser and shows 220 buildings, placed from 1990 aerial photos.

![The school on Alt-Stralau](docs/school.jpg)

| | |
|---|---|
| ![Glassworks](docs/glassworks.jpg) Glassworks | ![Village church](docs/church.jpg) Village church |
| ![Bottle tower](docs/bottle-tower.jpg) Bottle tower | ![Krachtstrasse](docs/krachtstrasse.jpg) Krachtstrasse |

![Stralau from the air](docs/from-the-air.jpg)

These pictures were rendered in Blender. The browser version uses the same buildings with simpler light and surroundings.

## Try it

**https://batya239.io/alt-stralau-1990/**

You can start walking after about 45 MB. The rest loads while you walk, nearest things first: about 220 MB in all on a computer. Phones and tablets get a lighter version of about 60 MB, with smaller textures, less grass and simpler shadows. Walk with your left thumb, look around with your right, and tap a building to see its sources. Add `?mobile=1` or `?mobile=0` to the address to choose a version yourself.

## Run it on your computer

You need [Node.js](https://nodejs.org) and a computer with a reasonably fast graphics card.

```sh
git clone https://github.com/batya239/alt-stralau-1990.git
cd alt-stralau-1990/web
npm ci
npm run dev
```

Open the address it prints. Click the scene to look around, move with WASD, and press Esc to release the mouse. Click a building to see its sources and photos.

## Put it online

The site can be published to [Cloudflare Workers](https://developers.cloudflare.com/workers/static-assets/) with one command, from the root folder:

```sh
make deploy
```

The address is set in `wrangler.jsonc` and in `BASE` in the `Makefile`; change both to use your own domain. Pushing to `main` also publishes the site.

The Impressum page needs contact details, which are not in this repository. Put them in `web/.env.local` (ignored by git), and in the build variables at Cloudflare if it builds the site for you:

```sh
IMPRINT_NAME="…"
IMPRINT_STREET="…"
IMPRINT_CITY="…"
IMPRINT_EMAIL="…"
```

`make deploy` stops if one is missing.

The first time, this opens a Cloudflare login page. It builds the site, uploads it and prints the address. Run it again to publish changes. `make preview` serves the same build on your own computer first. Wrangler, the Cloudflare tool, needs Node.js 22.19 or newer.

## How much of this is real?

- **Positions and outlines** come from two aerial photos of 1990 and today's survey data.
- **Heights** were measured from shadows and roofs in those photos or estimated from the number of storeys. The typical error is about 1 m where the evidence is clear, and more elsewhere.
- **Facades are partly invented.** Landmarks follow photos, mostly from other years. 154 halls and small buildings have made-up walls, because no photos of them were found.
- **Street details** such as cars, fences and lamps are mostly invented.

The **Evidence** button colours each building by how well it is documented. The full list of sources, measurements and guesses is in [SOURCES.md](SOURCES.md).

## What is in here

| Folder | Contents |
|---|---|
| `web/` | The browser scene (Three.js) and its tests |
| `blender/` | Python scripts that build the houses and the Blender scene |
| `pipeline/` | Scripts that turn aerial photos and survey data into the building list |
| `data/` | The building list and research notes |

`pipeline/lite.py` makes the smaller files for phones in `web/public/lite/`. Run it, then `node loadlist.mjs` in `web/`, after changing models or textures. `pipeline/ktx.py` then makes the copies the page really loads, in `web/public/k/` and `web/public/lite/k/`: they stay compressed in graphics memory. It needs `basisu` from [Basis Universal](https://github.com/BinomialLLC/basis_universal). The original files are still used by the export button.

The original downloads and the Blender files are too large to include. You only need them to rebuild the model, not to run it.

## Licence

- **Code:** [MIT](LICENSE).
- **Models, textures, texts and pictures made for this project:** [CC BY-SA 4.0](LICENSE-ASSETS). Please credit "Alt-Stralau 1990 by Dmitry Batkovich" and link to this repository.
- **Work by others keeps its own licence:**
  - Building photos in `web/public/photos/`: mostly CC BY-SA; author and licence of each are in `web/public/photos.json`.
  - Vehicles and props in `web/public/models/` (files directly in that folder, except `kracht.glb`) and the facade scans in `web/public/fac/`: CC BY or CC BY-SA, credited in [SOURCES.md](SOURCES.md).
  - Surfaces, sky and plants in `web/public/ph/`: Poly Haven, CC0.
  - Aerial photos and survey data: Geoportal Berlin, Datenlizenz Deutschland Zero 2.0.
  - Street centre lines in `data/` and `web/public/scene.json`: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).
  - Draco decoder in `web/public/draco/`: Google, Apache 2.0.
  - Texture unpacker in `web/public/basis/`: Binomial, Apache 2.0. Files in `web/public/k/` and `web/public/lite/` are converted copies and keep the licence of their originals.
