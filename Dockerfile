# Production image for CapRover: plain nginx serving static files on :80.
# TLS, gzip at the edge and the public hostname are CapRover's nginx, not ours.
FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY entrypoint.d/10-runtime-config.sh /docker-entrypoint.d/10-runtime-config.sh
COPY site /usr/share/nginx/html

RUN chmod +x /docker-entrypoint.d/10-runtime-config.sh

ENV SITE_URL="https://www.tmx.tec.br" \
    UMAMI_WEBSITE_ID="" \
    UMAMI_SCRIPT_SRC="https://umami.tmx.tec.br/script.js"

EXPOSE 80
