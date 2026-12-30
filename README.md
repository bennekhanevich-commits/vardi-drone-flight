# Vardi drone flight

Fly a drone through a real scanned school floor. Take off in חדר 2 at 70 cm, go between the upturned desk legs in the hallway, then visit every room. It works on phones and computers.

## [▶ Play now](https://bennekhanevich-commits.github.io/vardi-drone-flight/)

Opens on a phone or a computer, nothing to install. Pick a drone and press Take off.

To keep it on your phone, press **Install app**. **Save offline** downloads everything, so it also works without internet.

## Controls

| | Phone | Computer |
|---|---|---|
| Look around | drag | drag |
| Zoom | pinch | scroll |
| Go to a room | room buttons, or tap the map twice | room buttons, map, keys 1–7 |
| Fly it yourself | Fly it, then two pads | T, then W A S D and arrows |
| Pause, camera, full screen | bottom buttons | Space, C, F |

## For developers

Run it on your own computer. This does not work on a phone:

```bash
python3 -m http.server 8000 -d web
```

Then type `localhost:8000` in the browser on that same computer.

The web page is the `gh-pages` branch. After a merge, update it with `tools/publish_site.sh`.

For one offline file, run `python3 tools/build_single.py`. It is about 185 MB, saved in `dist/`, too large for git.

## What is where

- `web/` – the app. `sim.js` flight and screen, `photo.js` 360° photos, `drones.js` drone list and suggestions.
- `web/ph/` – photos: `t#` full size, `m#` phones, `t#s` weak phones. `web/hd/` – detailed scan for the view from above. `web/bk/` – fallback if the photos fail.
- `tests/` – layout at seven screen sizes, touch and mouse gestures, the whole route with 25 drones, and flying offline.
- `tools/` – single-file build and the scripts that prepared the scan. These need raw scan data that is not in this repository. `tools/history/` keeps earlier versions.

## Privacy

This is the inside of a real school. People were removed from every photo. Photos from before that must never be committed.
