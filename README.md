# Prospector

Pipeline automatizado de prospecção de leads locais.

## Setup

```bash
# 1. Clone o repositório
git clone https://github.com/vittorpeli/prospector.git
cd prospector

# 2. Configure as variáveis de ambiente
cp .env.example .env
# Edite .env com suas chaves (veja abaixo)

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute cada etapa
python prompt.md              # Coleta e score de leads via Apify
python enrich.py --limite N   # Enriquecimento de emails (3 camadas)
python emails.py --variante A # Geração de cold emails com Gemini
python upload.py              # Upload para Google Sheets
```

## Variáveis de Ambiente

| Variável | Obrigatória | Descrição |
|---|---|---|
| `GEMINI_API_KEY` | Sim (emails) | Chave da API Gemini para geração de emails |
| `APOLLO_API_KEY` | Opcional | Chave da Apollo.io para enriquecimento (camada 3) |
| `GOOGLE_SHEETS_CREDENTIALS` | Sim (upload) | Caminho para JSON da Service Account do Google Sheets |

## Licença

MIT
