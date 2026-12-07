---
title: Por que o ICMS-ST não cabe no campo de alíquota
slug: icms-st-erpnext
track: fiscal
summary: Substituição tributária não é uma porcentagem a mais — é outra base de cálculo, outro responsável e outro CFOP. Modelar como alíquota é o erro que aparece no fechamento.
original: https://discuss.frappe.io/t/how-to-fit-brazilian-complex-taxes-in-erpnext-taxes/8664/1
date: 2026-12-07
---

Em 2015 eu escrevi no fórum da Frappe que a localização brasileira travava em um único ponto: o imposto. Uma década depois, o ponto continua o mesmo, e ele quase nunca é técnico — é de modelagem.

O ICMS-ST é o exemplo mais claro. A substituição tributária atribui a você a responsabilidade de recolher o imposto devido por outra pessoa na cadeia. Isso significa que o valor não é `base × alíquota` da sua operação: a base é presumida (MVA ou pauta), o responsável é outro, e o CFOP muda.

## O que o modelo precisa carregar

- **Base presumida**: MVA original ou ajustada, por UF de destino e por NCM.
- **Responsável**: quem recolhe (você, o remetente, o destinatário) e em qual operação.
- **Retenção**: o valor retido não é receita sua — ele transita pelo seu caixa.
- **CFOP próprio**: a operação com ST tem código diferente da mesma venda sem ST.

Se o sistema guarda apenas “alíquota”, nada disso tem onde existir. O resultado aparece meses depois: ST recolhido a menor, nota rejeitada ou escrituração divergente.

## Como eu testo antes de aceitar a modelagem

1. Uma venda interna **sem** ST e a mesma venda **com** ST — os dois totais têm de bater com a nota do contador.
2. Uma venda interestadual onde a MVA muda por UF de destino.
3. Uma devolução de compra com ST já retido: o valor tem de voltar pelo mesmo caminho, não virar crédito novo.

Se o ERPNext não passar nesses três, o problema não é a alíquota — é onde o dado vive.

> A pergunta certa não é “qual a alíquota de ICMS-ST”. É “onde no sistema mora a base presumida e quem é o responsável por essa operação”.

Discussão original: [How to fit Brazilian complex taxes in ERPNext taxes](https://discuss.frappe.io/t/how-to-fit-brazilian-complex-taxes-in-erpnext-taxes/8664/1). Guia relacionado: [NF-e no ERPNext](/erpnext-nf-e/).
