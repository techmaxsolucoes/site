#!/bin/sh
# Runs from nginx's /docker-entrypoint.d/ before the server starts.
# Injects the canonical URL and the Umami website id into the static files.
set -eu

HTML_DIR=/usr/share/nginx/html
ID="${UMAMI_WEBSITE_ID:-}"
SRC="${UMAMI_SCRIPT_SRC:-https://umami.tmx.tec.br/script.js}"
URL="${SITE_URL:-https://www.tmx.tec.br}"

if [ -z "$ID" ]; then
  echo "[web] UMAMI_WEBSITE_ID empty — analytics disabled."
else
  echo "[web] analytics enabled: ${ID}"
fi
echo "[web] canonical URL: ${URL}"

find "$HTML_DIR" -name '*.html' -exec sed -i \
  -e "s|__UMAMI_ID__|${ID}|g" \
  -e "s|__UMAMI_SRC__|${SRC}|g" \
  -e "s|https://www.tmx.tec.br|${URL}|g" {} +

for f in "$HTML_DIR/sitemap.xml" "$HTML_DIR/robots.txt"; do
  [ -f "$f" ] && sed -i "s|https://www.tmx.tec.br|${URL}|g" "$f"
done
