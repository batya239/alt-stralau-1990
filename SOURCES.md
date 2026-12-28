# Sources (all from Geoportal Berlin, gdi.berlin.de, downloaded 2026-12-23)
| Data | Files | Date | Licence |
|---|---|---|---|
| Aerial photos 1:12,000 (Interflug) | raw/aerial1990 | catalogue: 1 May 1990 | DL-DE Zero 2.0 |
| Aerial photos 1:12,500 (BSF) | raw/aerial1994 | catalogue: Oct 1994 | DL-DE Zero 2.0 |
| LoD2 buildings | raw/lod2 | feed updated 2026-03-26 | DL-DE Zero 2.0 |
| DGM1 terrain | raw/dgm1 | 2025 (file name) | DL-DE Zero 2.0 (checked 2026-12-28) |
| ALKIS buildings, trees, monuments (WFS) | raw/wfs | current | DL-DE Zero 2.0 (checked 2026-12-28) |

# Measured accuracy
- Camera 14_90, buildings held out of the fit: median 0.64 m, 90% within 1.82 m, 90% under 2 m (n=31)
- Camera 13_206, same test: median 0.90 m, 90% within 4.91 m, 82% under 2 m (n=28)
- 1994 frame: aligned to 1990 by image matching; checked by eye only. The residual in camb_94.json is NOT
  a valid accuracy figure (blank patches took part in the match).
- Dense stereo (dsm.py): FAILED, 14% valid. Shadows differ between the two 1990 frames. Do not use dsm1990.npy.
- Per-roof stereo (survivors.py): median error 1.8-2.2 m against LoD2, n=6-12. Not good enough yet.
- Survivor colours in checkpoint_1990.jpg are automatic edge scores, not yet verified by eye.

# Update after modelling (replaces the per-roof stereo line above)
- Heights: on held-out buildings with clear evidence, median error 1.0 m, 71% within 2 m (n=14). 94 traced
  buildings use a blend of measurement and storey estimate; the rest are storey estimates.
- Date: fitted sun height suggests late May-July rather than 1 May 1990. A hint, not proof.
- Goldenes Haus (Alt-Stralau 53): 8 storeys in 1990, 3 added later (heinze.de, berlin-visavis.de). 30 m is an estimate.
- Monument texts: denkmaldatenbank.berlin.de. Colour references (Wikimedia Commons, CC BY-SA, viewed only,
  not included in the model): church 1984 (Ulrich Waack), glassworks and bottle tower (Jörg Zägel).
- Invented: most facades, street surface, fences, walls, lamps, cars. Tree positions are derived automatically.

# Realistic version (assets that are NOT evidence about Stralau)
- Surface textures, sky photo (kloofendal_48d_partly_cloudy_puresky) and weeds/shrubs: Poly Haven, CC0. Generic scans,
  chosen to look plausible. List: web/public/ph/sizes.json.
- Trees: generated with ez-tree (MIT). Position and size come from the 1990 photo; species and shape are invented.
- Ambient occlusion: n8ao (CC0).
- City beyond the map edge: today's LoD2 buildings under 27 m and today's terrain, as a backdrop only. It is not 1990.
- Ground: grass and bare soil follow the brightness and texture of the 1990 photo; the colours are invented (the photo is
  black and white). The shoreline was smoothed over about one 4 m grid step, and the ground lowered under the road.
- Church: rebuilt on the LoD2 corner points because the LoD2 walls have gaps. Windows, buttresses and louvres are simplified.
- Cars are generic shapes in the proportions of East German saloons and vans, not models of specific vehicles.
- Weathering, dirt, curtains and broken panes are random.
- web/src/main_v1.js is the earlier, simpler version of the scene.

## Second realistic version (23 Dec 2026)
Evidence for buildings seen around 1984-2002 is in `data/photos90s.md`. No street-level photo dated 1990 was found.
Corrections made from it (`pipeline/evidence90.py`): carpet factory (t31) added as a five-storey brick block with a concrete chimney,
workshop t2 raised to 11.9/14 m, church tower changed from white to bare brick, Alt-Stralau 46 gables made blank.

### Facades made from photos of the actual building
- File:Berlin, Friedrichshain, Alt-Stralau, Fabrikgebaeude Teppichfabrik M. Protzen & Sohn 02.jpg by Jörg Zägel, CC BY-SA 3.0 -> carpet factory; also borrowed for other brick halls
- File:AltStralau34Schule.jpg by Global Fish, CC BY-SA 4.0 -> school
- File:Berlin, Friedrichshain, Alt-Stralau, Zentralbuero der Stralauer Glashuette 02.jpg by Jörg Zägel, CC BY-SA 3.0 -> glassworks office
- File:Berlin, Friedrichshain, Stralau, Krachtstrasse, Flaschenturm.jpg by Jörg Zägel, CC BY-SA 3.0 -> bottle tower and its north wing
- File:Berlin-Stralau Palmkernölspeicher 2018.jpg by Assenmacher, CC BY-SA 4.0 -> palm kernel warehouse

These photos are from 2009-2018, so boarded windows and wear may be later than 1990. These licences are share-alike:
textures made from them (`web/public/fac/`) must keep the same licence if the scene is published.

### Facades borrowed from OTHER real buildings (not evidence about Stralau)
All tenements, halls and small houses not listed above wear facades cut from these scans:
- "Door #29 - Red Door" by Azad Balabanian, CC Attribution, https://sketchfab.com/3d-models/door-29-red-door-410139291c3a4c349aa790f8601f288d
- "Brick Warehouse Facade" by craggle, CC Attribution, https://sketchfab.com/3d-models/brick-warehouse-facade-6a41071293b44d0291eb0843634fbd89
- "Abandoned Old Soviet Factory Facade #FREE" by Abandoned Scans, CC Attribution, https://sketchfab.com/3d-models/abandoned-old-soviet-factory-facade-free-b3801b97dcda485c9148f361eeec0c60
- "wall with windows and door" by SPLEEN VISION, CC Attribution, https://sketchfab.com/3d-models/wall-with-windows-and-door-587bf49353934f29891e93c5415f25bc
- "Old Factory Facade 01" by Abandoned Scans, CC Attribution, https://sketchfab.com/3d-models/old-factory-facade-01-4a31d813346b43bdadef9815197f2703
- "Arched Walkway in Friedrichshain, Berlin" by Azad Balabanian, CC Attribution, https://sketchfab.com/3d-models/arched-walkway-in-friedrichshain-berlin-18a4319949444f4ebcb6cb09a41a3dd2

### Vehicles and props (invented placement)
- "Trabant" by Declan McCulloch, CC Attribution, https://sketchfab.com/3d-models/trabant-b2506c44e3004c998ce656cd07527124
- "Low poly Trabant" by brukabi, CC Attribution, https://sketchfab.com/3d-models/low-poly-trabant-9b3cae90481148188f4c1b3c2070ecf1
- "VAZ-2106" by domhathair, CC Attribution, https://sketchfab.com/3d-models/vaz-2106-a73b3cdeddd846209bf7c73d5f04d20f
- "VAZ-2104 FREE" by sMoKi, CC Attribution, https://sketchfab.com/3d-models/vaz-2104-free-ba563a31b4754a66a5f0e7f893145922
- "Multicar M25" by SimonStrikesBack, CC Attribution, https://sketchfab.com/3d-models/multicar-m25-b78027532f97420da166d62da5d6d150
- "Zastava 101" by 3DDomino, CC Attribution, https://sketchfab.com/3d-models/zastava-101-32c0f7ce412344568414f1e74353f9ac
- "VW Golf 2" by Teofels, CC Attribution, https://sketchfab.com/3d-models/vw-golf-2-c9f47e2e291241d2a490adab1d1ca921
- "Opel Kadett E" by poormancantaffordto3dmodels, CC Attribution, https://sketchfab.com/3d-models/opel-kadett-e-ebfcbe8a80464f2aa65fb19c90070647
- "Trabant" by haricsiko, CC Attribution, https://sketchfab.com/3d-models/trabant-c39a112a1d8242e5a913141f703f2687
- "Abandoned Soviet Car — IZH-2715 "Пирожок"" by Mikhail Volkov, CC Attribution, https://sketchfab.com/3d-models/abandoned-soviet-car-izh-2715-b97884f0730d42a68c1a6a9a9874159d
- "Trash bin metal waste garbage can - free" by matousekfoto, CC Attribution, https://sketchfab.com/3d-models/trash-bin-metal-waste-garbage-can-free-e915c0da07ce42a2b5ba080da135a751
- "Old red bicycle" by patrakeevasveta, CC Attribution, https://sketchfab.com/3d-models/old-red-bicycle-577376dfd2f142359dbac143a49a2489
- "Vintage Bicycle" by VladNeko, CC Attribution, https://sketchfab.com/3d-models/vintage-bicycle-1795f6e907634afda88fdaf45f67b279
- "Victorian Row Boat" by Ashley Aslett, CC Attribution, https://sketchfab.com/3d-models/victorian-row-boat-3e9093b6f0ce474da4d8cfea7e01f420
- "Pile of Brick 3D Scan" by grafi, CC Attribution, https://sketchfab.com/3d-models/pile-of-brick-3d-scan-d2bf6fa937e6452c87c7b56ce51901a5
- "Brick Building #free" by Abandoned Scans, CC Attribution, https://sketchfab.com/3d-models/brick-building-free-e48dc73afd864eac9b5a5c73a7ee74ff (`shed.glb`, included but not placed in the scene)

No Wartburg or Barkas with an open licence was found. The East German number plate is made up.
Ground textures, barrels, crates, tyres and the `wasteland_clouds_puresky` sky: polyhaven.com, CC0.

### Invented in this version
Overhead wires and poles, puddles, wet cobbles, rubble, bins, bicycles, parked cars, weather and time of day (about 18:45).
Bounced light is ray-traced from the model (`web/dump.mjs`, `pipeline/bake_gi.py`); run both again after changing buildings.
Rebuild order: export.py, evidence90.py, facades.py, dump.mjs, bake_gi.py.

## Photo carousel (click a building)
Built by `pipeline/photos.py <root>` after `pipeline/car_fetch.py`. 77 Wikimedia Commons photos, resized; one cropped. Test: `web/cartest.mjs`.
The share-alike and attribution terms apply if the scene is published. Photos of information boards may contain older images with rights of their own.
t68 = waterways research institute (Alt-Stralau 44) is inferred from position beside no. 46; its modelled height (7 m) looks too low for the three storeys in the photos.

- rb91.jpg: Roehrensee, CC BY-SA 4.0, 13 May 1991, https://commons.wikimedia.org/wiki/File:Ringbahnbrücke_Oberspree_910513.jpg
- 91.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Fabrikgebaeude_Teppichfabrik_M._Protzen_%26_Sohn_02.jpg
- 93.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Fabrikgebaeude_Teppichfabrik_M._Protzen_%26_Sohn.jpg
- 92.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Fabrikgebaeude_Teppichfabrik_M._Protzen_%26_Sohn_03.jpg
- 87.jpg: Dirk Eubel, CC BY-SA 3.0, 1 April 2012, https://commons.wikimedia.org/wiki/File:Berlin_alte_Teppichfabrik_-_panoramio.jpg
- 127.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_3_4-Teppichfabrik_%2809095004%29.jpg
- 97.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Zentralbuero_der_Stralauer_Glashuette_02.jpg
- 96.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Zentralbuero_der_Stralauer_Glashuette_01.jpg
- 134.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_63_67-Zentralb%C3%BCro_der_Stralauer_Glash%C3%BCtte_%2809095018%29.jpg
- 135.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_63_67-Zentralb%C3%BCro_der_Stralauer_Glash%C3%BCtte_%2809095018%292.jpg
- 95.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Werkstattgebaeude_Stralauer_Glashuette.jpg
- 133.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_63_67-Stralauer_Glash%C3%BCtte%2C_Altes_Werkstattgeb%C3%A4ude_%2809095021%293.jpg
- 131.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_63_67-Stralauer_Glash%C3%BCtte%2C_Altes_Werkstattgeb%C3%A4ude_%2809095021%29.jpg
- 132.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_63_67-Stralauer_Glash%C3%BCtte%2C_Altes_Werkstattgeb%C3%A4ude_%2809095021%292.jpg
- 199.jpg: Koard, Peter, CC BY-SA 3.0 de, 6 July 1973, https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_183-M0706-0020%2C_Stralau%2C_VEB_Glaswerk%2C_Arbeitsplatz.jpg
- 233.jpg: Nicor, CC BY-SA 2.5, 2002, https://commons.wikimedia.org/wiki/File:Flaschenturm-Fassade.jpg
- 239.jpg: Nicor, CC BY-SA 2.5, 26 September 2006, https://commons.wikimedia.org/wiki/File:Flaschenturm.jpg
- 241.jpg: Nicor, CC BY-SA 2.5, 1 December 2006, https://commons.wikimedia.org/wiki/File:Flaschenturm02.jpg
- 242.jpg: Nicor, CC BY-SA 2.5, 1 December 2006, https://commons.wikimedia.org/wiki/File:Flaschenturm03.jpg
- 240.jpg: Nicor, CC BY-SA 2.5, 1 December 2006, https://commons.wikimedia.org/wiki/File:Flaschenturm01.jpg
- 99.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Stralau%2C_Krachtstrasse%2C_Flaschenturm.jpg
- 149.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Flaschenturm.jpg
- 234.jpg: Nicor, CC BY-SA 2.5, 2002, https://commons.wikimedia.org/wiki/File:Flaschenturm-Glasdach.jpg
- 238.jpg: Nicor, CC BY-SA 2.5, 2002, https://commons.wikimedia.org/wiki/File:Flaschenturm-Treppenhaus.jpg
- 236.jpg: Nicor, CC BY-SA 2.5, 26 September 2006, https://commons.wikimedia.org/wiki/File:Flaschenturm-Halle.jpg
- 237.jpg: Nicor, CC BY-SA 2.5, 26 September 2006, https://commons.wikimedia.org/wiki/File:Flaschenturm-Raum.jpg
- 30.jpg: Colin Smith on geo.hlipp.de, CC BY-SA 2.0, 5 August 2013, https://commons.wikimedia.org/wiki/File:Alt_Stralau_-_Alter_Speicher_%28Old_Stralau_-_Old_Warehouse%29_-_geo.hlipp.de_-_40363.jpg
- 164.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_2018.jpg
- 171.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_S%C3%BCdwestansicht.jpg
- 165.jpg: Assenmacher, CC BY-SA 4.0, 26 July 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_Ansicht_von_Wasserseite.jpg
- 76.jpg: unknown, Public domain, about 1890, https://commons.wikimedia.org/wiki/File:Berlin_Palmkernaelspeicher_1890.jpg
- 173.jpg: Assenmacher, CC BY-SA 4.0, Undated, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_historische_Ansicht_%28FoP-Germany%29.jpg
- 166.jpg: Assenmacher, CC BY-SA 4.0, Undated, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_Getreidesilos%28FoP-Germany%29.jpg
- 170.jpg: Assenmacher, CC BY-SA 4.0, Undated, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_Sackrutsche%28FoP-Germany%29.jpg
- 172.jpg: Assenmacher, CC BY-SA 4.0, Undated, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Palmkern%C3%B6lspeicher_Treppenhaus_%28FoP-Germany%29.jpg
- 154.jpg: Assenmacher, CC BY-SA 4.0, Undated, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_H%C3%BCttenh%C3%A4user_Alt-Stralau_46_Hinterhaus_%28FoP-Germany%29.jpg
- 155.jpg: Assenmacher, CC BY-SA 4.0, Undated, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_H%C3%BCttenh%C3%A4user_Alt-Stralau_46_Vorderhaus%28FoP-Germany%29.jpg
- 156.jpg: Assenmacher, CC BY-SA 4.0, After wartime damage, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_H%C3%BCttenh%C3%A4user_Alt-Stralau_46_zerst%C3%B6rtes_Vorderhaus_%28FoP-Germany%29.jpg
- 46.jpg: Necrophorus, CC BY-SA 4.0, 2008 or earlier, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Gemeindeschule_2008.jpg
- 254.jpg: Fridolin freudenfett (Peter Kuley), CC BY-SA 3.0, 28 May 2012, https://commons.wikimedia.org/wiki/File:Friedrichshain_Alt-Stralau_Gemeindeschule.JPG
- 128.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_34-Gemeindeschule-%2809095011%2C09095013%29.jpg
- 48.jpg: Global Fish, CC BY-SA 4.0, 2 April 2018, https://commons.wikimedia.org/wiki/File:AltStralau34Schule.jpg
- 94.jpg: Jörg Zägel, CC BY-SA 3.0, 20 November 2009, https://commons.wikimedia.org/wiki/File:Berlin%2C_Friedrichshain%2C_Alt-Stralau%2C_Thalia-Grundschule_mit_Turnhalle.jpg
- 253.jpg: Fridolin freudenfett (Peter Kuley), CC BY-SA 3.0, 28 May 2012, https://commons.wikimedia.org/wiki/File:Friedrichshain_Alt-Stralau_Gemeindeschule-001.JPG
- 129.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_34-Gemeindeschule-%2809095011%2C09095013%292.jpg
- 130.jpg: Oliver Abels (SBT), CC BY-SA 3.0, 9 September 2014, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain-Alt-Stralau_34-Gemeindeschule-%2809095011%2C09095013%293.jpg
- 252.jpg: Fridolin freudenfett (Peter Kuley), CC BY-SA 3.0, 28 May 2012, https://commons.wikimedia.org/wiki/File:Friedrichshai_Alt-Stralau_32.JPG
- 40.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Friedhofskapelle_Friedrichshain_AMA_fec_%2892%29.JPG
- 41.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Friedhofskapelle_Friedrichshain_AMA_fec_%2898%29.JPG
- 250.jpg: Z thomas, CC BY-SA 3.0, 30 April 2016, https://commons.wikimedia.org/wiki/File:Friedhofskapellestralau.jpeg
- 213.jpg: Ulrich Waack at German Wikipedia, CC BY-SA 3.0, 1984, https://commons.wikimedia.org/wiki/File:Dorfkirche_Stralau_1984.jpg
- 214.jpg: not stated, CC BY-SA 2.0, 21 September 2003, https://commons.wikimedia.org/wiki/File:Dorfkirche_Stralau_20030921.JPG
- 37.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Dorfkirche_Friedrichshain_AMA_fec_%2891%29.JPG
- 38.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Dorfkirche_Friedrichshain_AMA_fec_%2896%29.JPG
- 107.jpg: Assenmacher, CC BY-SA 4.0, 18 January 2015, https://commons.wikimedia.org/wiki/File:Berlin-Friedrichshain_Dorfkirche_Stralau.JPG
- 215.jpg: Clemensfranz, CC BY-SA 4.0, 31 January 2021, https://commons.wikimedia.org/wiki/File:Dorfkirche_Stralau_Berlin_01.jpg
- 216.jpg: Ansgar Koreng, CC BY 3.0 de, 13 February 2016, https://commons.wikimedia.org/wiki/File:Dorfkirche_Stralau%2C_Berlin-Friedrichshain%2C_160213%2C_ako_%281%29.jpg
- 200.jpg: Keilhaus, CC BY-SA 3.0 de, April 1950, https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_183-S95745%2C_Berlin-Stralau%2C_alte_Dorfkirche.jpg
- 193.jpg: unknown, CC BY-SA 3.0 de, 1947, https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_183-19000-0940%2C_Berlin%2C_Alt-Stralau%2C_alte_Dorfkirche.jpg
- 142.jpg: Assenmacher, CC BY-SA 4.0, about 1900 (montage), https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Dorfkirche_Herrenpartie_um_1900_%28FoP-Germany%29.jpg
- 83.jpg: gezeichnet von Loeillot, gestochen von Frommel und Winkles, Public domain, about 1830, https://commons.wikimedia.org/wiki/File:Berlin_Stralau_Dorfkirche_1833.jpg
- 85.jpg: Keulenberger, CC BY-SA 4.0, 13 November 2022, https://commons.wikimedia.org/wiki/File:Berlin_Stralau_Kirche.jpg
- 82.jpg: Keulenberger, CC BY-SA 4.0, 13 November 2022, https://commons.wikimedia.org/wiki/File:Berlin_Stralau_Apsis.jpg
- 81.jpg: Keulenberger, CC BY-SA 4.0, 13 November 2022, https://commons.wikimedia.org/wiki/File:Berlin_Stralau_Altar.jpg
- 43.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Friedrichshain_AMA_fec_%28111s%29.jpg
- 44.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Friedrichshain_AMA_fec_%28112%29.JPG
- 42.jpg: Angela M. Arnold (44 penguins), CC BY-SA 2.0, 25 February 2012, https://commons.wikimedia.org/wiki/File:Alt-Stralau_Friedrichshain_AMA_fec_%28108%29.JPG
- fas17.jpg: Bundesanstalt für Wasserbau, CC BY 4.0, 1970s, per archive, https://commons.wikimedia.org/wiki/Category:Forschungsanstalt_für_Schifffahrt,_Wasser-_und_Grundbau_Berlin
- fas16.jpg: Bundesanstalt für Wasserbau, CC BY 4.0, 1970s, per archive, https://commons.wikimedia.org/wiki/Category:Forschungsanstalt_für_Schifffahrt,_Wasser-_und_Grundbau_Berlin
- 196.jpg: Thomas Lehmann, CC BY-SA 3.0 de, September 1964, https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_183-C1002-0002-005%2C_Berlin-Friedrichshain%2C_Karl-Marx-Gedenkst%C3%A4tte.jpg
- 195.jpg: Thomas Lehmann, CC BY-SA 3.0 de, September 1964, https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_183-C1002-0002-004%2C_Berlin-Friedrichshain%2C_Karl-Marx-Gedenkst%C3%A4tte.jpg
- 34.jpg: Colin Smith on geo.hlipp.de, CC BY-SA 2.0, 5 August 2013, https://commons.wikimedia.org/wiki/File:Alt-Stralau_-_Karl-Marx-Denkmal_%28Karl_Marx_Memorial%29_-_geo.hlipp.de_-_40332.jpg
- 161.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Karl-Marx-Erinnerungsst%C3%A4tte_Relief_Nordwesten.jpg
- 163.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Karl-Marx-Erinnerungsst%C3%A4tte_Relief_S%C3%BCdwesten.jpg
- 162.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Karl-Marx-Erinnerungsst%C3%A4tte_Relief_S%C3%BCdosten.jpg
- 160.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Karl-Marx-Erinnerungsst%C3%A4tte_Relief_Nordosten.jpg
- 158.jpg: Assenmacher, CC BY-SA 4.0, 28 January 2018, https://commons.wikimedia.org/wiki/File:Berlin-Stralau_Karl-Marx-Erinnerungsst%C3%A4tte_Ansicht_von_Westen.jpg

## Reconstruction from East German era photos (23 Dec 2026)
Evidence, licences and guesses are listed in `data/photos_soviet.md`.

Rebuild order: `export.py`, `evidence90.py`, `evidence_soviet.py`, `streets.py`, `facades.py`, `facades_soviet.py`, `marx.py`, `fix_houses.py`, `photos.py`, then `node dump.mjs ../data/work/bake` (from `web/`, with the server running) and `bake_gi.py`.

- `facades_soviet.py` draws the new fronts by hand from what the photos show. No pixels from rights-reserved photos are used.
- `marx.py` makes the memorial reliefs from Commons photos (Assenmacher, CC BY-SA 4.0), so these textures are CC BY-SA 4.0 too.
- The carriageway is now worn asphalt with a sett gutter. The 1990 aerial photo and the early 1990s photos agree on this.

## Street lines (corrected)
Streets were first traced by eye. Krachtstrasse was wrong (it ran through factory yards east of the tenements), Bahrfeldtstrasse was a lane at the shipyard, Friedrich-Junge-Strasse was about 5 m off and the main street up to 12 m off at bends.
`pipeline/streets.py` now uses centre lines from OpenStreetMap (c) OpenStreetMap contributors, ODbL, compared with the 1990 aerial photo by `pipeline/streets_check.py`.
- Visible in 1990: Alt-Stralau, Krachtstrasse and its continuation into the brewery yard, the west end of Bahrfeldtstrasse, Friedrich-Junge-Strasse.
- Under trees in 1990, so partly assumed: Tunnelstrasse, the east part of Bahrfeldtstrasse. A large factory building and its yard separated the two parts of Bahrfeldtstrasse.
- Left out because the 1990 photo shows no street there: Glasblaeserallee, Jollenseglerstrasse, Bootsbauerstrasse, the present Fischzug, Friedrich-Junge-Strasse north of Bahrfeldtstrasse.
- Assumed: sett paving of Bahrfeldtstrasse (old setts are there today), carriageway widths, lamps and parked cars. The brewery gate at the top of Krachtstrasse is a guess that fits the photo.
- Bahrfeldtstrasse setts are also visible in a 2011 photo (Assenmacher, CC BY-SA 3.0, Commons).

## Kynaststrasse, railway, chimneys (28 Dec 2026)
Step order: `evidence_soviet.py`, `west_dem.py`, `streets.py`, `facades_soviet.py`.
- Terrain west of x = 0 was wrong until now (the city tile 394_5816 was missing and the edge value was smeared). Fixed with DGM1 394_5816; the ring railway embankment, 6-7 m high, comes from it. It shows today's ground, not 1990.
- Kynaststrasse: OpenStreetMap line corrected to the asphalt in the 1990 aerial photo.
- Works railway: rails lay in the street until 2009 (stralau.in-berlin.de, 25 Feb 2010). Rails in a strip of setts, asphalt beside, brick wall below the railway: two 1967 photos on that page (K.-F. Seitz, rights reserved, looked at only). Exact route of the siding is approximate.
- Chimneys: `chimneys.py` solves position and height from their lean in two 1990 frames: 57, 57, 49 and 29 m (error a few metres). A local history says "about sixty metres" for the two left in 2000. One of the four had been placed 23 m off.
- Five works buildings on Kynaststrasse (t203-t207) traced from the 1990 photo; heights and fronts are guesses.
- Assumed: the railway bridge over Alt-Stralau, wall materials and height, number of tracks.
- Alt-Stralau 34: window bars from several former inmates' comments (fhzz.de, buergerforum-stralau.de); pattern assumed. Glass on the yard wall and the fenced roof terrace are not modelled because their place is unknown.

## House models corrected (28 Dec 2026)
`pipeline/fix_houses.py` runs after `evidence_soviet.py`; `pipeline/audit_houses.py` lists missing or floating walls. Drawn in `web/src/kracht.js`.
- Cause: surviving houses came from today's city survey (LoD2), which splits houses into parts, leaves out shared walls and includes later additions.
- Krachtstrasse 3-4, 5-6A and 10A-14: outlines checked on two 1990 aerial frames; closed blocks with steep slopes, a flat dark top, fire walls and rows of chimneys.
- Removed as not present in 1990: Krachtstrasse 2A (s763) and the higher part of Tunnelstrasse 37 (s194).
- Street fronts of 10A-14: early 1990s scrapbook photos (p. 67, 74, rights reserved, looked at only) and "Krachtstrasse Stralau 01.JPG" (Necrophorus, 2008, CC BY-SA 4.0, Commons). Real nos. 10A and 10B are plainer than modelled.
- Assumed: street front of nos. 3-6A (same as opposite), all yard sides, north end wall of no. 10B, colours inside the loggias, exact chimney positions.
- Closed holes or floating walls: glassworks office (s40, s127), Tunnelstrasse 39 and 12.
- Boathouses, greenhouses and the small house t9 no longer wear factory or shop fronts; their walls are generic.

## Krachtstrasse in Blender (trial, 28 Dec 2026)
The five blocks nos. 3-6A and 10A-14 were modelled again in Blender 5.3.1, for still pictures and, as a lighter version, for the walkable scene.
- Files in `blender/`: `house.py` (houses), `street.py` (paving, trees), `mats.py` (surfaces), `04_scene.py` (assembly, light, cameras), `06_web.py` (light version). Stills: `blender/renders/`.
- Order: `01_surroundings.py` (from the scene's GLB export), then `run.sh <outdir> <width> <samples>`. For the walkable scene: `02_build.py` with the word `lite`, then `06_web.py`; result `web/public/models/kracht.glb`, loaded by `web/src/houses.js`.
- Evidence is the same as under "House models corrected". Outlines and heights come from the survey and the 1990 aerial photos; the front layout from the early 1990s scrapbook and the 2008 photo.
- Shapes and sizes of bays, balconies, window frames and mouldings were judged by eye from photos, not measured.
- Assumed: fronts of nos. 3-6A, all yard sides, real nos. 10A and 10B are plainer.
- Invented: where plaster is missing, curtains, balcony colours, washing, street trees (shape), weeds, cars, lamps, number plates, weather and time of day.
- Surfaces: the same Poly Haven (CC0) sets as the walkable scene. Cars: the Sketchfab models credited above.

## Whole peninsula in Blender (28 Dec 2026)
All 220 buildings are now Blender models: five on Krachtstrasse (above) and 215 in seven groups (`blender/groups.json`): glass, brewery, church, tenements, modern, halls, small.
- What is documented, judged by eye, assumed or invented is listed per building in `blender/notes/<group>.md`; the short version shown on click is `web/src/evidence.js`.
- Most works halls and small buildings (154) are known only from the 1990 aerial photo. Their outline, height and roof are evidence; every wall, window and door is invented.
- Rules for all groups: `blender/BRIEF.md`. Rebuild one group: `blender/g.sh build <group>` (stills) and `blender/g.sh web <group>` (walkable scene, writes `web/public/models/b/`). `web/public/models/b/index.json` lists the groups the scene loads. After changing shapes: `solids.py` (writes `web/public/solids.json`, collision outside the outlines).
- Setting for stills: `blender/20_setting.py`, everything together: `blender/21_all.py`.

### Corrected from two 1990 aerial frames (`pipeline/fix_aerial2.py`, after `fix_houses.py`)
Roof corners were marked by eye in frames 14_90 and 13_206 and triangulated. Error of heights about 2-3 m (control: Goldenes Haus).
- t35 removed: it was the side wall of the slab t34, seen leaning in one frame.
- t34 (Haus der Binnenschiffahrt, probable): moved about 4 m, 30 m high instead of 27.
- t29 (glassworks main block): the strip along the street is a loading canopy about 6.5 m deep; the building stands about 7 m further back and is 10.5 m high instead of 13.
- s602 (Goldenes Haus, north wing): 30 m, level with the main block; t67: 11.5 m instead of 6.
- s864: the notch in today's outline was roofed over in 1990.
- Church tower: 23.2 m to the parapet instead of 18.5. t200: single-pitch roof instead of a saddle roof.
- Facades cut from photos and borrowed scans (sections above) are no longer shown on buildings.

## List of sources and materials (button at the bottom left)
Rebuild `web/public/materials.json` and its thumbnails (`web/public/mat/`) with `.venv/bin/python -I pipeline/materials.py .` after changing this file, the notes in `data/` or the photos; run `node used.mjs` in `web/` first if textures or models changed. Test: `node mattest.mjs <outdir>` in `web/`.
