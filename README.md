# Alt-Stralau, 1990

A walkable 3D model of the Stralau peninsula in Berlin as it may have looked on 1 May 1990, just before the area was redeveloped. It runs in the browser and shows 220 buildings, placed from 1990 aerial photos.

![The school on Alt-Stralau](docs/school.jpg)

| | |
|---|---|
| ![Glassworks](docs/glassworks.jpg) Glassworks | ![Village church](docs/church.jpg) Village church |
| ![Bottle tower](docs/bottle-tower.jpg) Bottle tower | ![Krachtstrasse](docs/krachtstrasse.jpg) Krachtstrasse |

![Stralau from the air](docs/from-the-air.jpg)

These pictures were rendered in Blender. The browser version uses the same buildings with simpler light and surroundings.

## Run it

You need [Node.js](https://nodejs.org) and a computer with a reasonably fast graphics card. The page loads about 300 MB.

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
