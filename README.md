# Vardi drone flight

Fly a drone through a real scanned school floor. Take off in חדר 2 at 70 cm, go between the upturned desk legs in the hallway, then visit every room. It works on phones and computers.

## Run it

```bash
python3 -m http.server 8000 -d web
```

Then open http://localhost:8000. For one offline file, run `python3 tools/build_single.py` (about 185 MB, saved in `dist/`, too large for git).

## Controls

| | Phone | Computer |
|---|---|---|
| Look around | drag | drag |
| Zoom | pinch | scroll |
| Go to a room | room buttons, or tap the map twice | room buttons, map, keys 1–7 |
| Fly it yourself | Fly it, then two pads | T, then W A S D and arrows |
| Pause, camera, full screen | bottom buttons | Space, C, F |

## What is where

- `web/` – the app. `sim.js` flight and screen, `photo.js` 360° photos, `drones.js` drone list and suggestions.
- `web/ph/` – photos: `t#` full size, `m#` phones, `t#s` weak phones. `web/hd/` – detailed scan for the view from above. `web/bk/` – fallback if the photos fail.
- `tests/` – layout at six screen sizes, touch and mouse gestures, and the whole route with 25 drones.
- `tools/` – single-file build and the scripts that prepared the scan. These need raw scan data that is not in this repository. `tools/history/` keeps earlier versions.

## Privacy

This is the inside of a real school. People were removed from every photo. Photos from before that must never be committed.
