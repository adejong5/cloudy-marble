#!/bin/bash
# Copy the site's maps to an R2 bucket, under the same paths the site uses.
# usage: bash scripts/upload-r2.sh IMAGES_DIR BUCKET
# Needs AWS_ENDPOINT_URL, AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY.
set -euo pipefail
dir=$1 dest=s3://$2/images ttl=${TTL:-60}
export AWS_DEFAULT_REGION=auto AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
[ -s "$dir/status.json" ] && [ -s "$dir/8192x4096/clouds.jpg" ] || { echo "no maps in $dir, not uploading"; exit 1; }

put() { aws s3 sync "$dir" "$dest" --cache-control "public, max-age=$ttl" --no-progress --only-show-errors "$@"; }

# Maps first. The JSON files announce a new build, so they follow once cached copies of the old maps have expired.
put --exclude '*.json'
sleep "$ttl"
put --exclude '*' --include '*.json'
# then drop the maps of layers that are gone
put --delete
echo "uploaded $(find "$dir" -type f | wc -l) files"
