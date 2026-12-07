"""Gera rascunhos de post a partir dos itens do radar.

Determinístico: templates + termos extraídos. Não chama LLM.
Saída: automation/out/drafts-YYYY-MM-DD.md com 3 variações por item + checklist.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES = json.loads((HERE / "themes.json").read_text(encoding="utf-8"))

BANNED = [
    "acredito que", "espero contribuir", "apaixonado", "venho por meio",
    "gostaria de compartilhar", "é com grande satisfação",
]

TEMPLATES = {
    "fiscal": [
        (
            "história",
            "Semana passada vi mais um caso de {t1} quebrando no fechamento.\n\n"
            "O erro não estava no cálculo. Estava no cadastro — {t2} preenchido errado meses antes, "
            "por alguém que já saiu da empresa.\n\n"
            "Implantação fiscal não falha na regra. Falha no dado que ninguém confere.\n\n"
            "O teste que revela: abrir dez itens do catálogo real, não o item de demonstração.\n\n"
            "{link}",
        ),
        (
            "lista",
            "{n} coisas que a maioria das implantações de ERPNext erra em {theme}:\n\n"
            "• {t1}\n• {t2}\n• {t3}\n\n"
            "Nenhuma delas aparece como erro no sistema. Todas aparecem no fechamento.\n\n"
            "O que você revisaria antes do próximo go-live?\n\n"
            "{link}",
        ),
        (
            "opinião",
            "{t1} não é uma alíquota a mais.\n\n"
            "É outra base de cálculo, outro responsável e outro CFOP. Modelar como porcentagem "
            "funciona na demonstração e quebra na segunda operação interestadual.\n\n"
            "A pergunta certa não é \"qual a alíquota\". É onde no sistema mora a base.\n\n"
            "{link}",
        ),
    ],
    "upgrade": [
        (
            "história",
            "Upgrade parado há dois ciclos não é dívida técnica. É dívida financeira.\n\n"
            "Cada versão que passa aumenta o custo da próxima — {t1} muda, {t2} muda, e o time "
            "que sabia o que estava customizado não está mais lá.\n\n"
            "O que eu faço antes de tocar em qualquer coisa: inventário de customizações e teste "
            "de regressão com dados reais.\n\n"
            "{link}",
        ),
        (
            "lista",
            "O que quebra num upgrade de ERPNext além do código:\n\n"
            "• {t1}\n• {t2}\n• {t3}\n\n"
            "Nenhum desses aparece no changelog.\n\n"
            "{link}",
        ),
        (
            "opinião",
            "Não existe upgrade \"sem parada\" quando ninguém testou {t1}.\n\n"
            "Janela de manutenção não é sobre tempo de deploy. É sobre quanto tempo você aguenta "
            "ficar sem faturar se algo der errado.\n\n"
            "{link}",
        ),
    ],
    "performance": [
        (
            "lista",
            "As três causas de ERPNext lento que eu vejo com mais frequência:\n\n"
            "• {t1}\n• {t2}\n• {t3}\n\n"
            "Nenhuma se resolve com mais memória. Todas se resolvem com menos consulta.\n\n"
            "{link}",
        ),
        (
            "história",
            "Cliente com tela travando há semanas. A causa não era o servidor: era {t1}.\n\n"
            "O sintoma que denuncia é sempre o mesmo — a tela demora exatamente no mesmo ponto, "
            "para o mesmo perfil de usuário.\n\n"
            "Antes de trocar máquina, meça a consulta.\n\n"
            "{link}",
        ),
    ],
    "integracao": [
        (
            "história",
            "Integração que funciona no teste e falha em produção quase sempre tem o mesmo vício: "
            "{t1}.\n\n"
            "Em {theme}, o problema raramente é o código. É o que acontece quando {t2} chega fora "
            "do formato, atrasado ou duas vezes.\n\n"
            "Toda integração precisa de idempotência e de um lugar para onde olhar quando falha.\n\n"
            "{link}",
        ),
        (
            "lista",
            "Três perguntas antes de ligar qualquer automação no ERP:\n\n"
            "• {t1}\n• {t2}\n• {t3}\n\n"
            "Se a resposta for \"depois a gente vê\", a automação vira chamado.\n\n"
            "{link}",
        ),
    ],
    "frappe-dev": [
        (
            "dica",
            "O erro que aparece há dez anos no fórum, sempre igual: {t1}.\n\n"
            "Quase nunca é o código. É o argumento — o nome do campo na tabela pai, não o do DocType.\n\n"
            "Antes de culpar o framework, confira o fieldname no Customize Form.\n\n"
            "{link}",
        ),
        (
            "lista",
            "Coisas que o Frappe já resolve e quase todo mundo reimplementa:\n\n"
            "• {t1}\n• {t2}\n• {t3}\n\n"
            "A melhor linha de código é a que o framework já testou por você.\n\n"
            "{link}",
        ),
    ],
}


def first_sentence(text: str) -> str:
    m = re.split(r"(?<=[.!?])\s", text.strip())
    return (m[0] if m else text).strip()


def terms_of(hit: dict, n: int = 3) -> list[str]:
    # prefere expressões ("reforma tributária", "nota fiscal") a siglas soltas ("cbs")
    matched = [t for t in hit.get("matched", []) if len(t) > 3]
    matched.sort(key=lambda t: (0 if " " in t else 1, -len(t)))
    extra = {
        "fiscal": ["o cadastro fiscal", "a regra de imposto", "a base de cálculo", "o SPED"],
        "upgrade": ["a customização", "o banco de dados", "os relatórios", "as permissões"],
        "performance": ["a consulta", "o índice", "a list view", "o relatório"],
        "integracao": ["a idempotência", "o retry", "o monitoramento", "o formato do payload"],
        "frappe-dev": ["o fieldname", "o hook", "a child table", "o Jinja"],
    }.get(hit["theme"], ["o processo", "a regra", "o dado"])
    out = matched[:n]
    while len(out) < n:
        out.append(extra[len(out) % len(extra)])
    return out


def validate(text: str) -> list[str]:
    issues = []
    if len(text) > 1600:
        issues.append(f"longo demais ({len(text)} chars)")
    if len(text) < 250:
        issues.append(f"curto demais ({len(text)} chars)")
    hook = text.split("\n")[0]
    if len(hook) > 150:
        issues.append("primeira linha longa demais para o feed")
    for b in BANNED:
        if b in text.lower():
            issues.append(f"expressão banida: '{b}'")
    if "?" not in text and "http" not in text:
        issues.append("sem pergunta ou link")
    return issues


def build(hits: list[dict]) -> str:
    today = date.today().isoformat()
    lines = [f"# Rascunhos — {today}", ""]
    for hit in hits:
        theme = hit["theme"]
        label = THEMES[theme]["label"]
        t = terms_of(hit)
        lines += [
            f"## {label} · score {hit['score']}",
            f"Fonte: {hit['url']}",
            f"Trecho: {first_sentence(hit['text'])[:180]}",
            "",
        ]
        for name, tpl in TEMPLATES.get(theme, TEMPLATES["fiscal"]):
            text = (
                tpl.replace("{t1}", t[0])
                .replace("{t2}", t[1])
                .replace("{t3}", t[2])
                .replace("{theme}", label.lower())
                .replace("{n}", "Três")
                .replace("{link}", f"Nota completa: {hit['link']}")
            )
            issues = validate(text)
            lines += [
                f"### Variação: {name} ({len(text)} chars)",
                "",
                "```",
                text,
                "```",
                "",
                "Checklist: " + ("ok" if not issues else "; ".join(issues)),
                "",
            ]
    return "\n".join(lines)


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((HERE / "out").glob("radar-*.json"))[-1]
    hits = json.loads(Path(src).read_text(encoding="utf-8"))
    out = HERE / "out" / f"drafts-{date.today().isoformat()}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(hits), encoding="utf-8")
    print(f"{len(hits)} itens -> {out}")


if __name__ == "__main__":
    main()
