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

## Disparo de Emails (Google Apps Script)

Após o upload dos leads para o Google Sheets, é possível disparar os cold emails
diretamente da planilha usando Google Apps Script.

### Instalação

1. Abra a planilha **Leads Prospector** no Google Sheets.
2. Vá em **Extensões → Apps Script**.
3. No editor do Apps Script, cole o conteúdo de `appscript/disparo.gs`.
4. Salve (Ctrl+S) e feche o editor.
5. Autorize o script quando solicitado (permissões: Gmail, Sheets, UI).
6. Recarregue a planilha.

### Uso

No menu **🚀 Prospecção**, clique em **📨 Enviar emails pendentes**.
O script processará todas as linhas com Status começando por `Mensagem gerada`,
enviará os emails via Gmail e atualizará o Status para `Enviado` (ou `Erro: ...` em caso de falha).

## Licença

MIT
