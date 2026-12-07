---
title: Child table por script: o erro que é quase sempre o mesmo
slug: child-table-script
track: tecnico
summary: frm.add_child recebe o fieldname do campo na tabela pai, não o nome do DocType. Confundir os dois é a causa número um de linha que não aparece.
original: https://discuss.frappe.io/t/add-row-to-table-dynamically/19015/4
date: 2026-12-07
---

A pergunta chega igual há dez anos: “adicionei a linha por script e ela não aparece”. Em quase todo caso, o código está certo — o argumento é que está errado.

```javascript
frm.add_child("timesheet_details", { activity_type: "Desenvolvimento" });
frm.refresh_field("timesheet_details");
```

`add_child` recebe o **fieldname do campo na tabela pai**, não o nome do DocType. `Timesheet` é o DocType; `timesheet_details` é o campo que aponta para ele.

## Como descobrir o fieldname certo

1. Abra o formulário e vá em **Customize Form**.
2. Localize a tabela; o campo “Field Name” é o que você precisa.
3. Ou abra o JSON do DocType e procure o `fieldname` cujo `fieldtype` é `Table`.

Convenção do framework: minúsculo, com underscore. Um nome com espaço ou maiúscula é sinal de que você está olhando o DocType, não o campo.

## Duas armadilhas seguintes

- **Não chamar `refresh_field`**: o dado entra no modelo, mas a grade não redesenha. O usuário jura que não funcionou.
- **Repetir a chamada no evento errado**: `add_child` dentro de `onload` cria linha a cada abertura; use `onload` só para condicionais, e `refresh` para o que depende de estado.

Se a linha não aparece nem depois do refresh, o problema não é o script: é o `fieldname`.

Discussão original: [Add row to table dynamically](https://discuss.frappe.io/t/add-row-to-table-dynamically/19015/4).
