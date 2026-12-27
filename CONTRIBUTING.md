# Improve Benin3D

You don't need to code to help. Open an issue with a recent photo you took, the place's name and where it is.

## Correct a building

1. Find the building on [openstreetmap.org](https://www.openstreetmap.org), right-click it and choose "Query features". A way with the number 418199686 is `w418199686` here, and a relation starts with `r`.
2. Add it to `data/buildings.json`:

```json
"w418199686": { "name": "Example Hotel", "floors": 5, "front": "balcony", "color": "#f0e4cf", "from": "My own photo, January 2027" }
```

- `floors` counts the ground floor.
- `front` is `villa`, `claustra`, `cement`, `balcony`, `office`, `curtain` (glass), `shop`, `hotel`, `punched` (small windows), `strip` (tall strips of glass), `ribbon` (long rows of windows), `louvre` or `shed`.
- `roof` is `flat`, `tin` or `tile`. Leave it out for a flat roof.

## Add a place

Add it to `add` in `data/places.json`. `at` is latitude, then longitude:

```json
{ "name": "Example Restaurant", "kind": "food", "at": [6.3512, 2.4031] }
```

## Rules

- Use your own photos and videos, official pages or openly licensed photos. Never Google Maps, Google Earth or Street View.
- Prefer pictures from the last two years, because Cotonou changes fast.
- Never add private people, their homes or their phone numbers.
- Missing buildings and streets are best drawn on OpenStreetMap, where they help every map.
- By sending a change you agree to share it under the licenses of this project.
