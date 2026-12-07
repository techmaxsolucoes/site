# Preview local

Roda **a mesma imagem** que o CapRover constrói — nginx puro, sem proxy, sem TLS — na porta 8080.

```bash
cd docker
docker compose up --build
# http://localhost:8080
```

O `SITE_URL` padrão aqui é `http://localhost:8080`, então canonical e sitemap apontam para local.

## Analytics no preview

```bash
UMAMI_WEBSITE_ID=5ae60c6a9ac49c21ba5929a3439522f30e0ebe713778944d16bcc5eeede63e40 \
docker compose up --build
```

O script vem direto de `https://umami.tmx.tec.br/script.js` (cross-origin, o Umami aceita).
Como em `localhost` o `track.js` sai cedo de propósito, para ver eventos no preview use um túnel
(`cloudflared tunnel --url http://localhost:8080`) ou um domínio de teste no CapRover.

## Diferença para produção

| | Local | CapRover |
|---|---|---|
| Porta | 8080 → 80 | 80 |
| TLS | nenhum | nginx do CapRover + Let's Encrypt |
| `SITE_URL` | `http://localhost:8080` | `https://www.tmx.tec.br` |
| Build | `docker compose` | `captain-definition` → `Dockerfile` |
