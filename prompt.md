# Prospector — Coleta de Leads para Venda de Websites

## Parâmetros configuráveis

```text
NICHO="clínicas estéticas"
CIDADE="São Paulo"
MAX_LEADS=100
```

## Objetivo

Encontrar empresas locais com potencial para contratar um novo website ou melhorar sua presença digital.

Executar a coleta via Google Maps usando Apify e gerar o arquivo `data/leads.csv`.

---

## 1. Coleta via Apify

Execute o Actor:

```text
compass/crawler-google-places
```

Parâmetros:

```json
{
  "searchStringsArray": [NICHO],
  "locationQuery": CIDADE,
  "maxCrawledPlacesPerSearch": MAX_LEADS,
  "language": "pt-BR"
}
```

Aguarde a execução finalizar e obtenha os resultados do dataset.

Campos utilizados:

* title
* city
* phone
* phoneUnformatted
* website
* totalScore
* reviewsCount
* url

---

## 2. Filtragem

Mantenha apenas empresas que demonstrem operação ativa.

Descartar:

* reviewsCount < 10

Manter:

### Prioridade Alta

Empresas que:

* não possuem website

OU

* website vazio ou nulo

### Prioridade Média

Empresas que:

* possuem website
* reviewsCount >= 20

---

## 3. Cálculo do Score

Começar com score = 0.

Adicionar:

### Website

* sem website: +5

### Avaliações

* reviewsCount >= 20: +2
* reviewsCount >= 50: +3
* reviewsCount >= 100: +4

### Nota Google

* totalScore >= 4.0: +1
* totalScore >= 4.5: +2

---

## 4. Ordenação

Ordenar do maior score para o menor score.

---

## 5. Geração do CSV

Gerar `data/leads.csv`.

Colunas:

| Coluna           | Valor                     |
| ---------------- | ------------------------- |
| Nome             | title                     |
| Cidade           | city ou CIDADE            |
| Telefone         | phoneUnformatted ou phone |
| Website Atual    | website                   |
| Avaliação Google | totalScore                |
| Nº Avaliações    | reviewsCount              |
| Score            | calculado                 |
| Prioridade       | Alta ou Média             |
| Observações      | vazio                     |
| Email            | vazio                     |
| Mensagem         | vazio                     |
| Status           | Novo                      |
| Link Google Maps | url                       |

---

## 6. Regras

* Delimitador: vírgula (,)
* Encoding: UTF-8
* Line terminator: CRLF (\r\n)
* Cabeçalho obrigatório
* Adicionar linha em branco ao final do arquivo

---

## 7. Validação

Antes de finalizar:

1. O arquivo `data/leads.csv` existe.
2. O arquivo possui pelo menos 1 lead.
3. Todas as colunas estão presentes.
4. Todos os leads possuem Status = Novo.
5. Todos os leads possuem Email vazio.
6. Os leads estão ordenados por Score decrescente.

```
```