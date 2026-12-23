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

1. **Bucket address.** [R2](https://dash.cloudflare.com/?to=/:account/r2/overview) > the bucket > Settings > Custom Domains > Add > `maps.duotronic.dev`. Wait for "Active", then check that `https://maps.duotronic.dev/images/status.json` opens.
2. **SSL.** [Rules](https://dash.cloudflare.com/?to=/:account/:zone/rules/overview) > Create rule > Configuration Rule. Match `(http.host eq "clouds.duotronic.dev")`, add the SSL setting and choose **Full**. Not Full (strict): GitHub can't renew its own certificate behind the proxy.
3. **Browser cache.** [Cache Rules](https://dash.cloudflare.com/?to=/:account/:zone/caching/cache-rules) > Create rule. Match `(starts_with(http.request.uri.path, "/images/"))`, choose Eligible for cache, and set Browser TTL to respect the origin. Cloudflare's usual four hours would keep old maps in browsers.
4. **Use by other sites.** Rules > Create rule > Response Header Transform Rule. Same match as step 3. Set static `Access-Control-Allow-Origin` to `*`. Other people's globes need it to load the maps.
5. **Send image requests to the bucket.** [Cloud Connector](https://dash.cloudflare.com/?to=/:account/:zone/rules/cloud-connector) > Cloudflare R2 > the bucket and `maps.duotronic.dev`. Match `(http.host eq "clouds.duotronic.dev" and starts_with(http.request.uri.path, "/images/"))`.
6. **Switch over.** [DNS records](https://dash.cloudflare.com/?to=/:account/:zone/dns/records) > `clouds` > Edit > turn Proxy status on.

Cloudflare may offer to create a DNS record while you make these rules. Decline: `clouds` already has one.
To undo the switch, turn Proxy status off again.
