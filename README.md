# Benin3D

**A free 3D model of Benin for games, films, apps and anything you can imagine.** Version 0.1 is the Boulevard de la Marina in Cotonou and the streets around it, about 6.5 by 2 km, with 3,250 buildings and 375 named places.

![The Boulevard de la Marina](docs/boulevard.jpg)

**[Explore it in your browser](https://akotch.github.io/Benin-3D/viewer/)** · **[Play the starter game](https://akotch.github.io/Benin-3D/examples/taxi.html)**

| Place Bio Guéra | The port wall |
| --- | --- |
| ![Place Bio Guéra](docs/bio-guera.jpg) | ![The port wall](docs/port-wall.jpg) |

## Start here

| You want to | Do this |
| --- | --- |
| Try it in any 3D app | Take one file from [`models/samples/`](models/samples): `amazon-square.glb`, `bio-guera.glb`, `sofitel-and-dome.glb` or `cite-ministerielle.glb`. Each has its pictures inside |
| Make a web game | Copy [`examples/taxi.html`](examples/taxi.html) and [`examples/benin3d.js`](examples/benin3d.js), and change them |
| Build with an AI assistant | Give it the link to this repository and one of the prompts below. It should read [`AGENTS.md`](AGENTS.md) first |
| Use Unity, Unreal, Godot or Blender | See "Use it in a game engine" |

## Build with an AI assistant

Paste one of these into any AI assistant that can write code:

> Read https://github.com/Akotch/Benin-3D/blob/main/AGENTS.md. Then make a web game with three.js in which a zémidjan rider picks up passengers at hotels in Cotonou and drives them to their embassy before time runs out. Start from examples/taxi.html.

> Read https://github.com/Akotch/Benin-3D/blob/main/AGENTS.md. Then make a guided evening walk along the Boulevard de la Marina that stops at every sight and tells its name.

> Read https://github.com/Akotch/Benin-3D/blob/main/AGENTS.md. Then make a treasure hunt for school children that teaches them the places of Cotonou.

If the assistant can't open links, attach `AGENTS.md`, `examples/taxi.html`, `examples/benin3d.js` and `models/places.json`.

## What is in the repository

| Path | What it holds |
| --- | --- |
| `models/E-1_N0.glb` and so on | The city in 50 zones of 500 m, so a game loads only what is near the player |
| `models/textures/` | The surfaces of the zones. Keep this folder beside them |
| `models/samples/` | Four places as single files |
| `models/props.glb` | Trees, taxis, zémidjans, people, stalls and lamps on their own |
| `models/zones.json` | Where each zone goes: put it at `x`, 0, `z` |
| `models/places.json` | Every named place, with its kind, position and height |
| `models/traffic.json` | Paths of the main roads. Cars keep to the right |
| `models/solid.json` | Outlines of buildings, for simple collisions |
| `viewer/` | The web viewer |
| `examples/` | A small loader for three.js and a starter game |
| `src/`, `data/`, `textures/` | What the models are made from |
| `tools/` | A script that brings zones into Blender |

## Use it in a game engine

Everything is in meters, with y up, x east and z south. The Amazon statue stands at 0, 0.

- **Unity:** add the glTFast package, then copy `models` into Assets.
- **Unreal Engine 5:** drag the `.glb` files into the Content Browser.
- **Godot 4:** copy `models` into the project. It opens `.glb` files directly.
- **Blender:** import a `.glb` file, or run `tools/blender_import.py` to place several zones at once.

Trees, lamps and cars share one shape each and are separate objects named `mango.12`, `taxi.40` and so on, so a game can replace them.

## Improve it

1. **Correct a place or a building** in `data/places.json` or `data/buildings.json`. [CONTRIBUTING.md](CONTRIBUTING.md) shows how.
2. **Build again:** `npm install` once, then `npm run build`. It needs [Node.js](https://nodejs.org) 22 or later.
3. **Look at it:** `npm start`, then open http://localhost:8080.

[CHANGELOG.md](CHANGELOG.md) lists what each version changed and what could come next.

## What is accurate, and what is not

- **From OpenStreetMap:** the position and outline of buildings, streets, walls and named places.
- **From photos and videos of 2024 to 2026:** the renovated boulevard, the Place de l'Amazone, the Cité Ministérielle, Place Bio Guéra, the Sofitel park, the Dôme and Le Pavillon. A few buildings follow older photos. `data/buildings.json` names the source for each.
- **Estimated:** the height, color and front of almost every other building, and most trees, cars, people, containers and ships.
- **Simple on purpose:** statues, wall paintings and modern landmarks are plain original versions, because the real artworks belong to their artists. Signs carry no brands. Embassies and the Presidency show only simple outsides.

## License and credit

- **Code and surfaces:** [MIT](LICENSE). Use them for anything.
- **City data and models:** [ODbL](DATA-LICENSE.md). You may use them in free and paid projects. Show this credit where people can see it:

> Map data © OpenStreetMap contributors (openstreetmap.org/copyright), ODbL. City model: Benin3D. Built with OpenCities (opencities.dev).

Made by [Akotch](https://github.com/Akotch) in Cotonou.
