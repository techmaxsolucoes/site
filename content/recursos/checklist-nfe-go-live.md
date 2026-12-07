# Checklist fiscal de go-live — ERPNext

**12 testes que revelam, antes da virada, se a nota fiscal vai aguentar a operação.**
Maxwell Morais · Consultor ERPNext V15 · techmaxsolucoes.com.br

---

## Como usar

Cada teste tem um resultado esperado. Não basta "passar": o valor de imposto, o CFOP e o CST precisam bater com a nota de referência do contador.

Marque **P** (passou), **F** (falhou) ou **N** (não testado). Qualquer **N** é risco, não é "depois".

---

## Bloco 1 — Cadastro

### 1. NCM preenchido em 100% do catálogo ativo
Abra dez itens reais (não o item de demonstração) e confira NCM, CEST, origem e unidade tributável.
**Aprovado quando:** os dez estão completos e coerentes com o regime da empresa.

### 2. Unidade tributável igual à unidade de estoque
Divergência aqui gera nota com quantidade errada e estoque fantasma.
**Aprovado quando:** os itens de maior giro têm as duas unidades iguais — ou a conversão declarada.

### 3. Cliente e fornecedor com indicador de contribuinte
É o que decide ICMS e DIFAL na nota.
**Aprovado quando:** nenhum cadastro ativo está sem inscrição estadual ou indicador.

---

## Bloco 2 — Cálculo

### 4. Venda interna para consumidor final
**Aprovado quando:** valor de ICMS, PIS e COFINS batem com a memória de cálculo do contador.

### 5. Venda interna para contribuinte
**Aprovado quando:** CFOP e CST corretos; total da nota igual ao esperado.

### 6. Venda interestadual para contribuinte
**Aprovado quando:** alíquota interestadual aplicada por UF de destino, sem DIFAL.

### 7. Venda interestadual para consumidor final (DIFAL)
O erro mais comum: calcular DIFAL onde não há, ou não calcular onde há.
**Aprovado quando:** o DIFAL aparece separado e com a base correta.

### 8. Produto com substituição tributária
**Aprovado quando:** base presumida (MVA), valor retido e CFOP de ST estão na nota.

---

## Bloco 3 — Operações de exceção

### 9. Devolução de venda
**Aprovado quando:** a nota de devolução referencia a original e estorna os mesmos tributos.

### 10. Bonificação, brinde ou amostra
**Aprovado quando:** sai com CFOP próprio e tributação coerente (não é venda).

### 11. Entrada por XML do fornecedor
Teste com três fornecedores reais, não com um XML de exemplo.
**Aprovado quando:** item, quantidade, frete e crédito batem com a nota de origem.

### 12. Rejeição simulada e reprocessamento
Provoque uma rejeição de propósito (destinatário com dado inválido, por exemplo).
**Aprovado quando:** a mensagem aparece para quem opera, existe reprocessamento e a nota não fica órfã.

---

## Depois da bateria

| Situação | O que fazer |
|---|---|
| 12 de 12 | documente o roteiro e repita a cada mudança de regra |
| 9 a 11 | corrija o que falhou antes da virada; os três restantes são risco alto |
| menos de 9 | a localização não está pronta — não é ajuste, é projeto |

**Regra prática:** um teste que não inclui uma rejeição de propósito não testou a nota fiscal. Testou o caminho feliz.

---

*Este checklist é parte do material de campo de techmaxsolucoes.com.br. Se quiser o roteiro detalhado, com o resultado esperado de cada cenário, o diagnóstico de prontidão fiscal mapeia isso item a item.*
