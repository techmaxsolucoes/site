# Publicar o site

> **Decisão atual:** o site roda no **CapRover** como imagem Docker (app \site\, porta 80).
> Este documento descreve as alternativas de host estático e o cuidado com o site antigo.
> Para o caminho em produção, veja o [README](../README.md) e [docker/README.md](../docker/README.md).

Site estático, sem build, sem dependências externas. Funciona em qualquer host que sirva arquivos.

> **Caminho recomendado:** `docker/docker-compose.yml` sobe o site com HTTPS automático (Caddy) e o
> analytics (Umami + Postgres) numa única rede. Instruções em [`docker/README.md`](../docker/README.md).
> As opções abaixo servem se você preferir um host estático sem servidor próprio.

```
site/
├── index.html          # PT-BR (primária)
├── en/index.html       # EN (público internacional)
├── assets/styles.css   # design compartilhado
├── assets/app.js       # menu mobile + ano do rodapé
├── assets/favicon.svg
├── robots.txt
├── sitemap.xml
└── CNAME               # techmaxsolucoes.com.br (GitHub Pages)
```

## Antes de publicar — 4 pendências

1. **E-mail de contato.** Hoje está `contato@techmaxsolucoes.com.br` como placeholder. Confirme que existe (ou troque nos dois arquivos HTML, nos blocos `#contato`).
2. **GitHub.** O link aponta para `github.com/techmaxsolucoes` (organização). Se quiser o perfil pessoal, troque nos dois HTMLs.
3. **Preços.** R$ 8.000 / R$ 25.000 / R$ 5.000 e US$ 1.600 / US$ 5.000 / US$ 1.000 estão publicados como "a partir de". Revise antes de ir ao ar — preço publicado é promessa.
4. **Caso da telco.** O texto diz "zero downtime desde 2014". Se o cliente não puder ser citado, anonimize mais ("uma operadora na América Central").

## Opção A — Cloudflare Pages (recomendada)

Grátis, CDN com presença no Brasil, HTTPS automático e deploy por `git push`.

1. Crie um repositório (privado serve) e suba o conteúdo de `site/` na raiz.
2. Em **Workers & Pages → Create → Pages → Connect to Git**, selecione o repositório.
3. Build command: *(vazio)* · Output directory: `/` (ou `site` se o repo tiver a pasta).
4. Em **Custom domains**, adicione `techmaxsolucoes.com.br` e `www.techmaxsolucoes.com.br`.
5. No DNS do domínio, aponte o `CNAME` de `www` para o domínio gerado pelo Pages e o apex via `A/AAAA` ou `CNAME flattening` conforme a instrução que o painel mostrar.

## Opção B — GitHub Pages

1. Suba `site/` como raiz do repositório (ou em `docs/` e ajuste Settings → Pages).
2. **Settings → Pages → Source: Deploy from a branch → main / root.**
3. O arquivo `CNAME` já está pronto; em **Custom domain** confirme `techmaxsolucoes.com.br` e ative **Enforce HTTPS**.
4. No DNS: `A` do apex para `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`; `CNAME` de `www` para `<usuario>.github.io`.

## Cuidado com o site atual

`techmaxsolucoes.com.br` hoje serve o site feito em ERPNext. Publicar por cima **derruba o site atual**. Faço assim:

1. **Primeiro em `novo.techmaxsolucoes.com.br`** (subdomínio CNAME para o host escolhido).
2. Revise no celular e no desktop, confira os links do fórum e do LinkedIn apontando para lá.
3. Só então troque o apex. Guarde o export do site antigo antes.

## Pós-publicação

- **Search Console**: envie `https://www.techmaxsolucoes.com.br/sitemap.xml`.
- **Analytics**: use Cloudflare Web Analytics (sem cookie, sem banner) ou Plausible. Evite GA4 se não quiser banner de consentimento LGPD.
- **Formulário**: hoje o contato é `mailto:`. Se quiser formulário, use Formspree ou um Worker do Cloudflare — sem backend próprio.
- **Open Graph**: as imagens de compartilhamento usam `og:*` sem `og:image`. Para o LinkedIn mostrar um cartão, adicione um PNG 1200×630 em `assets/og.png` e a meta `og:image` nas duas páginas.
- **Revisão trimestral**: os casos, os números do fórum e os preços envelhecem. Uma hora por trimestre resolve.
