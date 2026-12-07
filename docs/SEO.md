# Plano de SEO — 3 meses

## Primeiro, o que é realista

"Primeira página em 3 meses" depende do termo. Para **"ERPNext"** ou **"consultor ERPNext"** — termos que hoje são disputados por empresas com anos de domínio — três meses não bastam: é um jogo de 9 a 12 meses, com conteúdo e links.

Para o que realmente traz cliente, dá:

| Prazo | O que é alcançável |
|---|---|
| 2–4 semanas | Indexação das 5 páginas e primeira impressão para termos de cauda longa |
| 6–8 semanas | Posição 5–15 para termos de 3–5 palavras ("nf-e erpnext", "reforma tributária erpnext") |
| 10–12 semanas | Top 3 para consultas de nicho, se houver links entrando |

A regra prática: **quanto mais específica a consulta, mais rápido o resultado.** Quem busca "erpnext nf-e" tem 10 concorrentes; quem busca "consultor erpnext" tem 100.

## O que já está pronto (técnico)

- HTML estático, sem JS bloqueante, sem fonte externa, sem cookie — Core Web Vitals tende a passar.
- `title` e `description` únicos por página, dentro do limite de exibição.
- `canonical`, `hreflang` PT/EN, `x-default`.
- JSON-LD: `ProfessionalService` (com telefone e faixa de preço), `Person`, `Article`, `BreadcrumbList`, `FAQPage` na home.
- `sitemap.xml` com as 5 URLs e `robots.txt` apontando para ele.
- Um único `h1` por página, hierarquia de `h2/h3` semântica.
- Links internos: home → 3 guias; guias → guias entre si; tudo → WhatsApp.
- 3 guias de 750–1.000 palavras, escritos para intenção de compra, não para encher.

## Palavras-chave alvo

| Consulta | Intenção | Página | Dificuldade |
|---|---|---|---|
| nf-e erpnext | técnica | `/erpnext-nf-e/` | baixa |
| erpnext nota fiscal | técnica | `/erpnext-nf-e/` | baixa |
| cbs ibs erpnext | decisão | `/reforma-tributaria-erpnext/` | baixa |
| reforma tributária erp | decisão | `/reforma-tributaria-erpnext/` | média |
| consultor erpnext | compra | `/consultor-erpnext/` | média |
| consultor erpnext certificado | compra | `/consultor-erpnext/` | baixa |
| localização brasileira erpnext | técnica | home + `/erpnext-nf-e/` | baixa |
| erpnext brasil | navegação | home | alta |

## Semanas 1–2 — Indexação

1. Publicar e abrir o **Google Search Console**; enviar `https://www.techmaxsolucoes.com.br/sitemap.xml`.
2. Pedir indexação manual das 5 URLs (Inspeção de URL → Solicitar indexação).
3. Cadastrar **Google Business Profile** (São Paulo, serviço de consultoria em TI) — para buscas locais e para o painel lateral.
4. Confirmar que o domínio responde em HTTPS. **Hoje ele não responde** — isso bloqueia indexação. Resolver antes de qualquer outra coisa.

## Semanas 3–6 — Autoridade emprestada

O site novo não tem links. O que tem é a sua reputação em outros lugares. Cada um destes é um backlink e um caminho de tráfego:

- **Assinatura no discuss.frappe.io**: nome + "ERPNext e conformidade fiscal brasileira" + link. Aparece em todos os posts, inclusive nos antigos.
- **LinkedIn**: link no campo "site" do perfil e no primeiro comentário dos posts (link no corpo do post reduz alcance).
- **GitHub**: README do perfil e dos apps (PrintNode) com link.
- **dev.to / Medium**: republicar os 3 guias com `canonical` apontando para o site (evita conteúdo duplicado e gera link).
- **1 guest post por mês** em blog de contabilidade ou de ERP brasileiro — é o link que mais move posição nesse nicho.

## Semanas 7–12 — Conteúdo que puxa cauda longa

- 2 guias novos por mês. Sugestões de maior intenção: "como importar XML de compra no ERPNext", "SPED no ERPNext: o que o ERP precisa gerar", "upgrade ERPNext v14 para v15: o que quebra no fiscal".
- 1 página por serviço, se as ofertas mudarem (`/diagnostico-fiscal-erpnext/`).
- Atualizar `lastmod` no sitemap a cada edição — o Google usa isso.

## Medição (10 minutos por semana)

No Search Console:

1. **Impressões** por página — se não sobe, o problema é conteúdo/intenção.
2. **Posição média** — consultas entre 11 e 20 são as que mais rápido viram top 10 ("striking distance").
3. **Cliques no WhatsApp** — sem analytics, meça por origem: crie `?text=` diferente por página (já feito) e pergunte "de onde você veio?" na primeira mensagem.

Sem analytics instalado, o mínimo é: Cloudflare Web Analytics (sem cookie) ou Plausible.

## Se em 6 semanas não houver impressão

Três causas, em ordem de probabilidade:

1. **Domínio fora do ar ou sem HTTPS** → nada indexa.
2. **Conteúdo não responde à intenção** → o texto fala de você, não do problema de quem busca.
3. **Sem link nenhum** → o Google não tem sinal de confiança para ranquear.

Corrija nessa ordem. Não adianta publicar mais 3 guias se o domínio não responde.
