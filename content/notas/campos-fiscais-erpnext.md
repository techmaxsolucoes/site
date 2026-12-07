---
title: Os campos fiscais que o ERPNext não traz de fábrica
slug: campos-fiscais-erpnext
track: fiscal
summary: NCM, CEST, origem, CST e unidade tributável não existem no cadastro padrão. Antes de discutir cálculo, é preciso garantir que o dado exista e esteja preenchido.
original: https://discuss.frappe.io/t/regional-brasileira-brazil-compliance-nfe/89121/1
date: 2026-12-07
---

Quando comecei a localização brasileira, em 2022, a primeira fase do projeto não era calcular imposto: era ter onde guardar a informação. O ERPNext é fiscalmente neutro — ele não nasce com NCM, CEST, origem da mercadoria, CST nem unidade tributável.

Sem esses campos, qualquer cálculo posterior é adivinhação.

## O mínimo que precisa existir

| Onde | O que |
|---|---|
| Item | NCM, CEST, origem, unidade tributável, CST padrão, regime |
| Cliente/Fornecedor | CNPJ/CPF válido, inscrição estadual, indicador de contribuinte, UF |
| Empresa | regime tributário, UF, série de NF-e, certificado |
| Documento | CFOP, natureza da operação, modalidade de frete |

## O teste que revela o problema

Não é emitir uma nota de teste. É abrir **dez itens do catálogo real** e conferir item a item se cada campo obrigatório está preenchido e coerente com o regime da empresa.

Na prática, o que aparece: 30% do catálogo sem NCM, itens com NCM de outro produto (copiado), unidade tributável diferente da unidade de estoque, e CEST preenchido onde não se aplica.

## Por que isso vem antes do cálculo

Uma regra de imposto correta aplicada sobre um cadastro errado produz um resultado errado com aparência de correto — o pior tipo de erro fiscal, porque não gera exceção. Ele só aparece na conciliação ou na auditoria.

> Localização fiscal não começa no código. Começa no cadastro.

Discussão original: [Regional Brasileira (Brazil Compliance) NF-e](https://discuss.frappe.io/t/regional-brasileira-brazil-compliance-nfe/89121/1). Guia relacionado: [CBS/IBS no ERPNext](/reforma-tributaria-erpnext/).
