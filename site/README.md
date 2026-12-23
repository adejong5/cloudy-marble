# clouds.duotronic.dev

The VitePress site for Cloudy Marble.

    npm ci
    npm run images -- ../out     # or a folder holding a download of the "latest" release
    npm run dev

`scripts/images.mjs` lays the maps out under `public/images/{size}/{file}`, which is their public address.
Layers listed in the pipeline's `layers.json` show up on the home, map and download pages by themselves. Describe new ones in `docs/layers.md`.
`.github/workflows/site.yml` publishes to GitHub Pages after each refresh and whenever this folder changes.

## Serving the maps from R2

GitHub Pages has a soft limit of 100 GB of traffic a month, so the maps can be served from a Cloudflare R2 bucket at the same `/images/` addresses. Pages keeps its own copy.

The upload step in `site.yml` stays off until the repo has these, under Settings > Secrets and variables > Actions:

- variables `R2_BUCKET` and `R2_ACCOUNT_ID`
- secrets `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY`, from an R2 API token with Object Read & Write on that bucket only

Run "Publish site" once and check that the bucket holds `images/status.json` before sending any traffic to it. Then, in Cloudflare, in this order:

1. Connect a custom domain to the bucket, such as `maps.duotronic.dev`. It must be in the same zone as the site.
2. For hostname `clouds.duotronic.dev`, add a configuration rule that sets SSL to **Full**. Not Full (strict): GitHub can't renew its own certificate behind the proxy.
3. Add a cache rule for both hostnames that sets browser TTL to **Respect origin**. Cloudflare's usual four hours would keep old maps in browsers.
4. Add a response header rule for both hostnames, on paths starting `/images/`, that sets `Access-Control-Allow-Origin: *`. Other people's globes need it to load the maps.
5. Add a Cloud Connector rule for `clouds.duotronic.dev/images/*` that points to the bucket's custom domain.
6. Turn on the proxy for the `clouds` DNS record.

To undo it, turn the proxy off again.
