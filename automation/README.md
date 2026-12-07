# Automação — radar e geração de conteúdo

Duas peças, propositalmente separadas:

## UI local — o painel

```bash
python automation/ui/server.py     # http://127.0.0.1:8787
```

Uma tela só, sem build, sem dependência:

| Aba | O que faz |
|---|---|
| **Radar** | itens ranqueados; manter/descartar; três rascunhos editáveis com checklist ao vivo e botão copiar |
| **Coletados** | os posts crus que vieram do feed, com autor e tamanho |
| **Temas** | edita `themes.json` (palavras-chave, link de destino) e os limiares (`config.json`) |
| **Saídas** | os arquivos de `out/` — digests e rascunhos — com prévia |
| **Construtor** | roda cada etapa ou a cadeia inteira, com log e status por passo |

O construtor executa quatro etapas, na ordem: `collect` → `radar` → `drafts` → `notas`.
A última regenera a biblioteca do site (`/notas/` + sitemap) a partir de `content/notas/*.md`.
“Rodar tudo” faz a cadeia completa; “Só radar + rascunhos” reprocessa sem nova coleta.

O servidor escuta só em `127.0.0.1`. Nada sai da máquina. Estado em `data/state.json`,
saídas em `out/`, ambos fora do git.

---

Duas peças, propositalmente separadas:

```
feed/contatos/grupos ──▶ collect.py ──▶ in/posts.json
                                            │
                                    radar.py (NLTK)
                                            │
                              out/radar-AAAA-MM-DD.{md,json}
                                            │
                                  generator.py (templates)
                                            │
                              out/drafts-AAAA-MM-DD.md
```

**Radar** responde “o que vale virar conteúdo hoje”. **Gerador** responde “com que estrutura
eu escrevo” — ele não escreve por você, ele entrega três esqueletos e um checklist.

## Rodar

```bash
# 1. coletar do feed (navegador já logado, controle em :8899)
python automation/collect.py 6

# 2. ranquear
python automation/radar.py automation/in/posts.json

# 3. rascunhos
python automation/generator.py
```

Sem feed novo, teste com o dataset de exemplo:

```bash
python automation/radar.py automation/in/posts.sample.json
python automation/generator.py
```

## NLTK

O radar usa NLTK quando instalado (stopwords PT/EN e stemmer RSLP) e cai num tokenizador
próprio quando não está — o digest mostra qual backend rodou.

```bash
pip install nltk
python -c "import nltk; nltk.download('stopwords'); nltk.download('rslp')"
```

## Como o score funciona

1. tokeniza, remove stopwords, aplica stemming;
2. calcula IDF sobre o próprio corpus (termo raro pesa mais);
3. soma o peso dos termos de cada tema (`themes.json`);
4. normaliza por `sqrt(nº de tokens)` — post longo não ganha por tamanho;
5. **exige ≥ 2 termos do tema e score ≥ 0.25** (um termo só é quase sempre falso positivo);
6. deduplica por similaridade (Jaccard > 0,55).

Rodei no feed real hoje: 0 itens acima do corte. É o resultado correto — o feed não tinha
nada de fiscal/ERPNext. No dataset de exemplo: 5 itens.

## Ajustar

- `themes.json` — palavras-chave, rótulo e **link de destino no site** (cada tema aponta para
  a nota ou guia que ele alimenta).
- `radar.py` — `top`, o corte de 0,25 e o mínimo de 2 termos.
- `generator.py` — `TEMPLATES` por tema e `BANNED` (expressões que não devem aparecer).

## Limites, e são reais

- **Coleta**: lê a lista de posts renderizados (`[role="listitem"]`). O LinkedIn muda o DOM com
  frequência; quando quebrar, o ajuste é no `EXTRACT_JS`. Rode no máximo 1–2× por dia, com
  scroll lento — é o seu feed, e a conta é o ativo.
- **Nada de interação automática**: sem curtir, comentar, seguir ou mandar mensagem. Só leitura.
- **Gerador é determinístico**: ele preenche estrutura com termos extraídos. Serve para vencer a
  página em branco e manter o formato; a frase final é sua. Um LLM poderia ocupar esse lugar
  depois — a interface é o JSON do radar.

## Agendar (Windows)

```powershell
schtasks /create /tn "radar-linkedin" /sc daily /st 08:30 ^
  /tr "C:\Users\tmxte\AIBizTra\.venv\Scripts\python.exe C:\Users\tmxte\AIBizTra\automation\collect.py 6"
```

(lembre de rodar o radar e o gerador em seguida, ou encadear num `.cmd`).
