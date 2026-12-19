# Impressions Roulette

Live at [impressionsroulette.com](https://impressionsroulette.com).

Impression Cam is a phone recorder for impression videos. Press record and a roulette picks a celebrity voice and a brand to pitch. The roulette fills the top half of a 1080×1920 clip, the hook sits across the middle ("If Christopher Walken had to sell Poppi"), and your front camera fills the bottom half. When you stop, the clip is ready to share to TikTok or Instagram from the phone's share sheet. Recordings never leave the phone.

On iPhone, open the site in Safari, tap Share, then **Add to Home Screen** to use it like an app.

## Repository layout

| Path | What it is |
|---|---|
| `index.html` | The built app that Vercel serves. Generated; don't edit it by hand. |
| `src/recorder.html` | Recorder page template (camera, recording, share, settings). |
| `src/template.html` | The older roulette page. Its data, sound and picking code is shared into the recorder at build time. |
| `src/people.py` | Impressions list from the Impressions List sheet: name, skill, priority, Wikipedia page. |
| `src/companies.txt` | The 500 brands: `Name\|Product\|Category\|Description`. |
| `src/brand-colors.txt` | Tile colors for brands that have no logo file. |
| `src/photos/`, `src/photos.json` | Headshots from Wikimedia Commons, with author and license for the on-screen credit. |
| `src/logos.js` | Matches companies to logos from SVG Logos and Simple Icons (both CC0). |
| `src/fetch_photos.py` | Downloads headshots for anyone in `people.py` who doesn't have one yet. Needs access to en.wikipedia.org and upload.wikimedia.org. |

## Rebuilding

```bash
cd src
npm install
node logos.js
python3 build.py
python3 build_cam.py
```

`build.py` writes `src/build/pitch-roulette.html` (the roulette page), and `build_cam.py` writes `index.html` at the repo root. Pushing to `main` deploys to Vercel.

## Picking rules

- A person's chances are skill + priority. A blank priority counts as 0.
- People with skill 1 are never picked.
- With "no repeats" on, everyone gets a turn before anyone repeats.

## Credits

Photos come from Wikimedia Commons under the licenses listed in `src/photos.json`, and each photo's credit appears on screen when that person is picked. Logos come from SVG Logos by Gil Barbara and Simple Icons, both CC0. All logos are trademarks of their owners.
