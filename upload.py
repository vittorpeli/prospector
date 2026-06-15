import csv
import os

import gspread
from dotenv import load_dotenv

load_dotenv()


def ler_csv(caminho: str) -> list[dict]:
    with open(caminho, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def obter_planilha(client: gspread.Client) -> gspread.Spreadsheet:
    try:
        planilha = client.open("Leads Prospector")
        planilha.sheet1.clear()
    except gspread.SpreadsheetNotFound:
        planilha = client.create("Leads Prospector")
    return planilha


def escrever_dados(worksheet: gspread.Worksheet, leads: list[dict]):
    headers = list(leads[0].keys()) if leads else []
    if not headers:
        worksheet.resize(rows=1, cols=1)
        return

    dados = [headers]
    for lead in leads:
        dados.append([lead.get(h, "") for h in headers])

    worksheet.update(range_name="A1", values=dados)
    ultima_coluna = chr(64 + len(headers))
    worksheet.format(f"A1:{ultima_coluna}1", {"textFormat": {"bold": True}})

    for i, lead in enumerate(leads):
        row = i + 2
        prioridade = lead.get("Prioridade", "")
        if prioridade == "Alta":
            worksheet.format(f"A{row}:{ultima_coluna}{row}", {
                "backgroundColor": {"red": 0.8, "green": 0.9, "blue": 0.7}
            })
        elif prioridade in ("Média", "Media") :
            worksheet.format(f"A{row}:{ultima_coluna}{row}", {
                "backgroundColor": {"red": 1.0, "green": 1.0, "blue": 0.6}
            })


def upload_para_sheets(caminho_csv: str):
    creds_path = os.getenv("GOOGLE_SHEETS_CREDENTIALS")
    if not creds_path:
        print("GOOGLE_SHEETS_CREDENTIALS nao configurada. Defina no .env")
        return

    leads = ler_csv(caminho_csv)
    print(f"Lidos {len(leads)} leads de {caminho_csv}")

    client = gspread.service_account(filename=creds_path)
    planilha = obter_planilha(client)
    worksheet = planilha.sheet1
    escrever_dados(worksheet, leads)

    print(f"Planilha atualizada: {planilha.url}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Upload de leads para Google Sheets")
    parser.add_argument("--csv", default="data/leads_final.csv", help="Caminho do CSV")
    args = parser.parse_args()
    upload_para_sheets(args.csv)
