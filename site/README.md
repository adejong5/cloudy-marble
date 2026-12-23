# clouds.duotronic.dev

The VitePress site for Cloudy Marble.

    npm ci
    npm run images -- ../out     # or a folder holding a download of the "latest" release
    npm run dev

`scripts/images.mjs` lays the maps out under `public/images/{size}/{file}`, which is their public address.
Layers listed in the pipeline's `layers.json` show up on the home, map and download pages by themselves. Describe new ones in `docs/layers.md`.
`.github/workflows/site.yml` publishes to GitHub Pages after each refresh and whenever this folder changes.
