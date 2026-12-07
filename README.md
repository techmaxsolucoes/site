# techmaxsolucoes/site

Site pessoal de Maxwell Morais — ERPNext e conformidade fiscal brasileira.
Estático, sem build de front-end: um container nginx que só serve arquivos.

**Produção:** https://www.tmx.tec.br · **Analytics:** https://umami.tmx.tec.br

> **Divisão de responsabilidade:** o container serve HTML/CSS/imagem na porta 80.
> TLS, domínio, gzip na borda e reverse proxy são do **CapRover**. Não há proxy, certificado
> nem configuração de HTTPS dentro da imagem.

## Estrutura

```
site/                     conteúdo publicado (HTML, CSS, JS, imagens)
Dockerfile                imagem: nginx:alpine + arquivos
nginx.conf                rotas, cache, 404, headers de segurança
entrypoint.d/             injeta SITE_URL e UMAMI_WEBSITE_ID em runtime
captain-definition        build do CapRover
docker/                   preview local (mesma imagem)
docs/                     SEO e decisões de deploy
.github/workflows/        CI/CD
```

## Rodar local

```bash
cd docker
docker compose up --build      # http://localhost:8080
```

## Deploy (CapRover)

1. App `site` no CapRover, tipo **Dockerfile**, repositório `github.com/techmaxsolucoes/site`, branch `main`.
2. **Container HTTP Port: 80.**
3. Variáveis de ambiente do app:

| Variável | Valor |
|---|---|
| `SITE_URL` | `https://www.tmx.tec.br` |
| `UMAMI_WEBSITE_ID` | `5ae60c6a9ac49c21ba5929a3439522f30e0ebe713778944d16bcc5eeede63e40` |
| `UMAMI_SCRIPT_SRC` | `https://umami.tmx.tec.br/script.js` |

4. Domínios: `www.tmx.tec.br` (principal) e `techmaxsolucoes.com.br` (alternativo).
5. **Enable HTTPS** + **Force HTTPS** nos dois apps (`site` e `umami`) — sem certificado válido no
   Umami, o navegador bloqueia o script de analytics e nada é registrado.

O `SITE_URL` controla `canonical`, `hreflang`, `og:url`, `sitemap.xml` e `robots.txt`. Trocar de
domínio é mudar a variável e reiniciar o app — sem editar HTML.

### CI/CD

`.github/workflows/deploy.yml` roda em todo push para `main`:

1. constrói a imagem;
2. sobe o container e verifica rotas, injeção de runtime, cache, 404 e o sitemap;
3. dispara o webhook do CapRover.

Configure o secret **`CAPROVER_WEBHOOK`** com a URL do webhook do app
(CapRover → Apps → site → Deployment → *Enable App Token* → Build Webhook).

Sem o secret, o pipeline valida o build e apenas avisa que o deploy foi pulado.

## Conteúdo

- `site/index.html` — PT (fiscal brasileiro)
- `site/en/index.html` — EN (ERPNext internacional)
- `site/erpnext-nf-e/`, `reforma-tributaria-erpnext/`, `consultor-erpnext/` — guias
- `site/assets/` — CSS, eventos de analytics, foto, favicon
