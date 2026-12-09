# Plano de conteúdo — SPEDIR

## O que existe hoje

| Ativo | Volume | Onde |
|---|---|---|
| Wiki SPEDIR | 6 capítulos, ~62 mil caracteres | GitHub wiki `SPEDIR-DOCS` |
| Diagramas | 10 (mermaid) | wiki |
| Telas do produto | 18 imagens | wiki (GitHub attachments) |
| Motor tributário | 17 tipos de tributo, regras DMN, auditoria, testes | `motor_tributario_py` |
| Proposta assinada | 19 páginas | PDF |

Nada disso está no site. Hoje o site tem 3 guias de ~900 palavras e 5 notas curtas.

## Por que isso importa mais que mais 10 notas

As notas respondem "como resolvo um problema". O SPEDIR responde **"por que eu construí a solução"** — e essa é a pergunta que separa consultor de implementador. É o ativo que sustenta preço: quem viu a arquitetura entende por que o diagnóstico custa R$ 8.000.

## Publicação proposta (ordem de valor)

| # | Página | Fonte | Intenção / palavra-chave |
|---|---|---|---|
| 1 | `/spedir/` | 000 — O Projeto | marca, visão; "localização ERPNext" |
| 2 | `/spedir/xml-nfe/` | 050 — Complexidade do XML | técnica; "xml nfe", "namespace nfe" |
| 3 | `/spedir/motor-tributario/` | 040 + repo | decisão; "calcular icms python", "motor tributário" |
| 4 | `/spedir/entidades/` | 010 | técnica; "emitente destinatário nfe" |
| 5 | `/spedir/produtos/` | 020 | técnica; "cst csosn produto" |
| 6 | `/spedir/nota-fiscal/` | 030 | técnica; "estrutura nfe" |

Cada página: 900–1.500 palavras reescritas (não copiadas), um diagrama, links para o wiki e para o motor, e CTA de diagnóstico.

## Regras editoriais

- **Reescrever, não colar.** O wiki é rascunho técnico; o site é publicação. Copiar 20 mil caracteres cria duplicata entre suas duas propriedades.
- **Canonical no site**, link recíproco no wiki ("versão resumida em …").
- **Um diagrama por página**, redesenhado em HTML/CSS (sem dependência de mermaid no cliente).
- **Telas com alt text descritivo** e largura máxima de 900 px — 18 imagens soltas pesariam mais que o conteúdo.

## Por que o XML é a página mais forte

É onde o comprador sente o problema na pele: o XML que a SEFAZ aceita não é o mesmo que o ERP gera, o CST muda o conjunto de campos, e cada UF tem regra própria. É também a consulta mais específica e menos disputada — "namespace nfe xml" tem muito menos concorrência que "consultor erpnext".

## Ligação com o funil

```
LinkedIn (arquitetura) → /spedir/ → /spedir/xml-nfe/ → checklist (aberto)
   → diagnóstico pago
```

O SPEDIR é o que dá autoridade para o checklist; o checklist é o que captura o lead; o diagnóstico é o que monetiza.

## O que falta decidir

- Abrir o motor como **biblioteca pública** com README bom (já tem) e uma página `/spedir/motor-tributario/` explicando a API — isso atrai desenvolvedores e vira backlink.
- Publicar as 18 telas? Recomendo 3, escolhidas (emitente, produto, nota), o resto fica no wiki.
