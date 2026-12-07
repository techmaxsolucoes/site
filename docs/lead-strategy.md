# Estratégia de captura — recursos para quem já decidiu comprar

## O erro que quase todo site comete

Lead magnet para "quem está começando" é ebook de 40 páginas. Quem já decidiu comprar não quer ler: quer **reduzir o risco de escolher errado**. O que converte nesse estágio é ferramenta — checklist de aceite, calculadora, template de escopo, mapa de impacto.

A diferença é de intenção: ebook informa; ferramenta **decide**. E quem usa a ferramenta já está no processo de compra.

## A escada (4 recursos, 3 portões)

| # | Recurso | Formato | Serve para | Portão |
|---|---|---|---|---|
| 1 | **Checklist fiscal de go-live** (12 testes) | PDF, 3 páginas | avaliar se a implantação aguenta | **aberto** |
| 2 | **Auto-diagnóstico fiscal** (0–100) | planilha | quantificar o problema | e-mail |
| 3 | **Mapa CBS/IBS por operação** | planilha | prazo e impacto da reforma | e-mail |
| 4 | **Modelo de proposta e critérios de aceite** | DOCX | comparar fornecedores | e-mail + empresa |

**Regra do portão:** não se fecha o que gera link e tráfego; fecha-se o que é usado *na decisão*. O checklist fica aberto de propósito — é o que vai ser citado no fórum e no LinkedIn. As planilhas, que exigem dado da empresa, ficam atrás do e-mail.

## O funil

```
post no LinkedIn / resposta no fórum
        ↓
guia (aberto, SEO)
        ↓
checklist (aberto, linkável)
        ↓
auto-diagnóstico (portão: e-mail)
        ↓
e-mail 1 → e-mail 2 → e-mail 3 (oferta)
        ↓
WhatsApp → diagnóstico pago
```

O portão não é o fim do funil: é onde você passa a ter o endereço de alguém que já demonstrou intenção.

## Captura

Campos: **nome, e-mail corporativo, empresa, UF** e, opcional, "o que está travando hoje".

- **Não pedir telefone.** Telefone no formulário derruba conversão e o WhatsApp já é o CTA de quem quer falar.
- **Consentimento explícito** (LGPD): "uso seu e-mail para enviar este material e conteúdo sobre ERPNext fiscal; cancelo quando quiser".
- **Entrega imediata** na própria página + cópia por e-mail. Ninguém espera 10 minutos por um PDF.
- **Transparência do que vem depois**: "você recebe 3 e-mails em 10 dias". Aumenta a taxa e reduz descadastro.

## Sequência de e-mails

| Quando | Assunto | Conteúdo |
|---|---|---|
| agora | "Seu checklist + a primeira coisa a testar" | entrega, um uso concreto |
| +2 dias | "O que aparece quando rodam o checklist" | um caso, sem nome de cliente |
| +6 dias | "Se o teste 7 falhar, o problema não é o cálculo" | oferta do diagnóstico, link do WhatsApp |
| mensal | nota nova do site | manter viva a lista |

## Página de recurso (o que ela precisa ter)

1. Título com o problema, não com o formato ("Seu ERPNext aguenta a virada?" em vez de "Baixe o checklist").
2. **Prévia real**: mostre 3 dos 12 testes. Quem vê o conteúdo confia no restante.
3. Formulário curto, ao lado da prévia.
4. Prova: quem escreveu, 13 anos, moderador do fórum, certificação V15.
5. O que acontece depois do envio.

## Métricas

| Métrica | Meta inicial |
|---|---|
| visita → envio do formulário | 8–15% |
| envio → clique no WhatsApp em 7 dias | 20% |
| lead → conversa qualificada | 10% |
| custo por lead | R$ 0 (tempo próprio) |

Rode 30 dias com portão e 30 sem, na mesma página: o número decide, não a opinião.

## Implementação — dois caminhos

**A. Sem backend (hoje):** formulário → Formspree ou Basin → e-mail com o arquivo + CSV dos envios. Trinta minutos, nada para manter, dados em terceiro.

**B. Próprio (recomendado acima de ~50 leads/mês):** app `leads` no CapRover — Python stdlib + SQLite, formulário público, painel de leads, exportação CSV. Duas a três horas, dados seus, sem dependência externa.

Enquanto o volume for baixo, A resolve. Se a lista virar ativo comercial, migra para B sem perder nada (o formulário é o mesmo; muda o endpoint).

## O que não fazer

- Não gatear os guias — eles são o SEO e o motivo de você ser encontrado.
- Não chamar de "ebook". Nomeie a ferramenta: checklist, planilha, modelo.
- Não pedir telefone nem cargo.
- Não prometer no anúncio o que o PDF não entrega — a primeira página precisa resolver algo sozinha.
