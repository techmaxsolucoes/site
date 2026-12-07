---
title: Datas no Frappe: os helpers que evitam código frágil
slug: frappe-datetime
track: tecnico
summary: Somar dias, achar fim de mês e calcular diferença entre datas sem reinventar aritmética. As funções que já existem no framework e quase ninguém usa.
original: https://discuss.frappe.io/t/how-to-get-today-date/4554/11
date: 2026-12-07
---

Metade dos scripts que eu vejo com bug de data tem o mesmo problema: alguém reimplementou aritmética de calendário. O Frappe já resolve isso — e resolve considerando mês de 28, 30 e 31 dias.

## O que existe pronto

```python
frappe.datetime.add_days(date, days)      # soma n dias
frappe.datetime.add_months(date, months)  # soma n meses
frappe.datetime.month_end(date)           # último dia do mês
frappe.datetime.month_start(date)         # primeiro dia do mês
frappe.datetime.get_day_diff(begin, end)  # diferença em dias
```

Do lado do cliente, o mesmo namespace está disponível em `frappe.datetime` no navegador — útil em Client Script para travar campos e calcular prazos.

## Onde o código frágil aparece

- `date + timedelta(days=30)` para “daqui a um mês” — errado em fevereiro.
- `day=31` fixo em vencimento — quebra em abril.
- Comparar datas como string `"2026-3-7" > "2026-03-07"` — a comparação lexicográfica mente.
- `days_between` calculado como diferença de segundos dividida por 86400 — erra em horário de verão histórico.

## Regra prática

Se o código tem `import datetime` dentro de um DocType, vale parar e perguntar: isso é aritmética de calendário ou de negócio? Se for calendário, o helper do framework já resolve — com teste de borda que você não vai escrever.

> A melhor linha de código é a que o framework já escreveu e testou por você.

Discussão original: [How to get today date](https://discuss.frappe.io/t/how-to-get-today-date/4554/11).
