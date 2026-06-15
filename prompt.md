# Prospector — Coleta e Score de Leads via Apify

## Parâmetros configuráveis

```
NICHO="restaurante japonês"
CIDADE="São Paulo"
MAX_LEADS=50
```

## Tarefa

Executar o pipeline completo de prospecção: buscar leads no Google Maps via Apify, filtrar, calcular score e salvar `data/leads.csv`.

---

### 1. Coleta via Apify

1. Chame o Actor `compass/crawler-google-places` com os parâmetros:
   - `searchStringsArray`: `[NICHO]`
   - `locationQuery`: `CIDADE`
   - `maxCrawledPlacesPerSearch`: `MAX_LEADS`
   - `language`: `"pt-BR"`
2. Aguarde a execução terminar e obtenha os resultados do dataset.
3. Cada item retornado contém os campos: `title`, `city`, `phone`/`phoneUnformatted`, `website`, `totalScore` (rating 0–5), `reviewsCount`, `url` (link do Google Maps), `searchString`.

---

### 2. Filtragem

Aplique as regras abaixo em cada lead:

| Condição | Prioridade | Ação |
|---|---|---|
| `website` vazio ou `null` (sem site) | **Alta** | Mantido |
| `website` preenchido **e** `totalScore < 3.5` | **Média** | Mantido |
| Demais casos | — | **Descartado** |

---

### 3. Cálculo do Score

Para cada lead mantido, calcule o score somando os pontos:

| Condição | Pontos |
|---|---|
| Sem website (`website` vazio ou `null`) | +3 |
| `reviewsCount ≥ 20` | +2 |
| `reviewsCount ≥ 5` | +1 |
| `totalScore ≥ 4.5` | +2 |
| `totalScore ≥ 4.0` | +1 |

As condições são cumulativas (um lead pode acumular múltiplos bônus).

---

### 4. Geração do CSV

Gere o arquivo `data/leads.csv` com as seguintes colunas:

| Coluna | Origem |
|---|---|
| Nome | `title` |
| Cidade | `city` ou `CIDADE` se vazio |
| Telefone | `phoneUnformatted` ou `phone` |
| Website Atual | `website` |
| Avaliação Google | `totalScore` |
| Nº Avaliações | `reviewsCount` |
| Score | calculado no passo 3 |
| Prioridade | "Alta" ou "Média" (passo 2) |
| Observações | vazio |
| Email | vazio (será preenchido pelo enrich.py) |
| Mensagem | vazio |
| Status | `Novo` |
| Link Google Maps | `url` |

Regras:
- Cabeçalho com os nomes das colunas exatamente como acima.
- Delimitador: vírgula (`,`).
- Valores que contenham vírgula devem estar entre aspas duplas.
- Usar `\r\n` como line terminator.
- Linha em branco no final do arquivo.

---

### 5. Validação

Após gerar o arquivo, verifique:
1. O arquivo `data/leads.csv` existe e não está vazio.
2. O número de linhas (excluindo cabeçalho) é ≥ 1.
3. As colunas correspondem exatamente às especificadas.
4. A coluna `Status` contém apenas `Novo`.
5. A coluna `Email` está vazia em todas as linhas.
