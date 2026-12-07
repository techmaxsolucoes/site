---
title: Página web em ERPNext com Jinja — sem plugin, sem build
slug: website-erpnext-jinja
track: tecnico
summary: O módulo Website permite HTML com Jinja e um bloco de script Python no servidor. É o suficiente para páginas que puxam dados do ERP sem montar um front separado.
original: https://discuss.frappe.io/t/access-webpage-content-using-rest-api/34768
date: 2026-12-07
---

O site da Techmax é feito assim: uma página do módulo Website, HTML com Jinja, e um bloco de script no servidor que busca os dados. Sem Next.js, sem build, sem mais um serviço para manter.

## O que o módulo entrega

- **HTML com Jinja**: `{{ doc.title }}`, `{% for item in items %}`, condicionais.
- **Bloco de Script**: Python executado no servidor, com acesso a `frappe.db` e aos DocTypes.
- **Contexto**: o script devolve um dicionário que vira variável no template.

```python
# bloco de script da página
items = frappe.get_all("Item Group", filters={"show_in_website": 1}, fields=["name"])
context.items = items
```

```html
{% for group in items %}
  <h2>{{ group.name }}</h2>
{% endfor %}
```

## Onde isso não serve

Página com interação pesada, estado no cliente ou muitas chamadas em sequência. Jinja renderiza no servidor; para isso existe REST API (`/api/resource/...` ou `/api/method/...`) consumida por JavaScript.

## O cuidado que quase ninguém toma

O script roda a cada requisição. `frappe.get_all` dentro de um loop, ou consulta sem filtro, transforma a página em gargalo silencioso — e ninguém percebe até o cache encher.

Duas regras: toda consulta tem filtro, e resultado que não muda vai para cache com invalidação no `on_update` do DocType.

> Site institucional dentro do ERP funciona. Desde que a página não vire um relatório sem paginação.

Discussão original: [Access webpage content using REST API](https://discuss.frappe.io/t/access-webpage-content-using-rest-api/34768).
