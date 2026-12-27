# Building with Benin3D

This file is for AI assistants and for people. It has what you need to make a game or an app with the city, or to improve the city itself.

## The three rules

1. **Show the credit** where people can see it, in every game, app, film or picture: `Map data © OpenStreetMap contributors (openstreetmap.org/copyright), ODbL. City model: Benin3D. Built with OpenCities (opencities.dev).`
2. **Never copy or trace** Google Maps, Google Earth, Street View, Apple Maps or Bing Maps. Use OpenStreetMap, official pages, openly licensed photos and the owner's own photos and videos.
3. **Never invent accuracy.** Say what is estimated. Statues and murals stay simple original versions, and signs carry no brands.

## Make a web game

Copy `examples/taxi.html` and `examples/benin3d.js`. They use three.js 0.188 from a CDN and need no build step. Open them through a web server, not by double-clicking.

```js
import { Benin3D } from "./benin3d.js";
const city = await Benin3D.create(scene, { base: "https://akotch.github.io/Benin-3D/models/", radius: 500 });
await city.ready();                          // after the first update
city.update(x, z);                           // every frame: loads and unloads zones around the player
city.find("Erevan");                         // { name, kind, x, z, top, lat, lon }
city.near(x, z, "hotel");                    // places of a kind, nearest first
city.blocked(x, z);                          // true inside a building
city.toXZ(6.34895, 2.40755);                 // latitude and longitude to meters
city.traffic;                                // [{ name, big, oneway, three, line: [[x, z], ...] }]
```

- `base` can be `../models/` inside this repository, or the web address above from anywhere else, once GitHub Pages is on.
- Call `city.update` once before `city.ready`.
- On phones use a `radius` of 250. On computers 500 to 800 works.

## Space

- Meters. y is up, x is east, z is **south**. 0, 0 is the Amazon statue, at latitude 6.34895 and longitude 2.40755.
- The ground is flat at y = 0. The boulevard's surface is at 0.17 and pavements are at about 0.3. The sea is at about -1.3, and you draw it yourself.
- A zone's own middle is 0, 0. Put zone `E-1_N0` at its `x` and `z` from `models/zones.json`.
- Traffic keeps to the right. The boulevard has three lanes each way, at -3.6, 0 and 3.6 m from each `line` with `three`. Other two-way roads: 1.75 m to the right of the line.
- Vehicles face +x. To point one along a direction `(dx, dz)`, use `rotation.y = Math.atan2(-dz, dx)`.

## Names of things

In `models/props.glb`, and in every zone as `name.number`:

- **Plants:** `coconut`, `royal`, `mango`, `badamier`, `filao`, `shrub`, `ixora`
- **Vehicles:** `taxi`, `zem`, `zem_blue`, `moto`, `car_white`, `car_grey`, `car_red`, `suv_black`, `suv_white`, `van`
- **People:** `man`, `man2`, `woman`, `woman2`
- **Street:** `lamp1`, `lamp2`, `mast`, `spike`, `signal`, `stall`, `stall2`, `kiosk`, `kiosk2`, `obelisk`, `bollard`, `flag`, `flag_jp`, `flag_us`, `flag_fr`
- **Port and building sites:** `crane`, `mobilecrane`, `towercrane`, `ship`, `box_red`, `box_blue`, `box_orange`, `box_green`, `box_grey`
- **Roofs:** `tank_black`, `tank_blue`

Kinds of places: `hotel`, `embassy`, `government`, `sight`, `food`, `bank`, `shop`, `health`, `school`, `office`, `transport`, `area`.

## Improve the city

- Edit `data/places.json` and `data/buildings.json`, or the drawing code in `src/build.mjs`. Never edit `models/` or `viewer/city/` by hand: `npm run build` makes both.
- `src/props.mjs` draws the trees, cars and people. `src/textures.py` draws the surfaces and needs Python with Pillow and numpy.
- After a build, open the viewer and look at what you changed, from the air and from the street.
- **The Place de l'Amazone is open paving.** Never put trees on it.
- **The Boulevard de la Marina** is one wide road with a double line. It has no middle strip and no rows of palms.
- To add a new area, get its data from OpenStreetMap as in `data/osm/marina.json` (`out tags geom` in Overpass), then widen `X0`, `X1`, `N0` and `N1` in `src/build.mjs`. Take out phone numbers, e-mail addresses and the names of private people first.
- Write what changed in `CHANGELOG.md`.
