import csv
import os
import time
import argparse

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

VARIANT_PROOFS = {
    "A": "ajudamos uma imobiliária que passou a receber 3x mais contatos pelo WhatsApp depois que estruturamos a presença digital dela",
    "B": "ajudamos uma corretora que fechou vários clientes organicamente pelo Google com a página certa",
    "C": "ajudamos um negócio local que dobrou o número de contatos em 30 dias depois de organizar a presença online",
}


def validate_email_format(email_text: str) -> bool:
    if not email_text or not email_text.strip():
        return False

    lines = email_text.strip().split("\n", 1)
    subject = lines[0].strip()
    if not subject:
        return False

    if len(lines) < 2:
        return False

    body = lines[1].strip()
    if not body:
        return False

    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    return len(paragraphs) <= 3


def build_prompt(nome: str, variante: str) -> str:
    proof = VARIANT_PROOFS.get(variante, VARIANT_PROOFS["A"])
    return (
        f"Generate a cold email in Portuguese (Brazilian) for the lead \"{nome}\" "
        f"following this exact format:\n\n"
        f"Subject line: \"Uma dúvida sobre sua empresa, {nome}.\"\n\n"
        f"Then a blank line, then the body with exactly 3 paragraphs:\n\n"
        f"Paragraph 1: Observation that the business doesn't have a website "
        f"or has a very basic online presence.\n\n"
        f"Paragraph 2: Social proof: {proof}\n\n"
        f"Paragraph 3: A low-friction CTA like "
        f"\"Posso te mandar uma proposta rápida? Me responde aqui ou me chama no WhatsApp.\"\n\n"
        f"Important: Use plain text only. No markdown. No preamble. "
        f"Output only the email itself."
    )


def call_gemini(prompt: str) -> str:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()


def generate_emails(caminho_csv: str, variante: str = "A"):
    if not GEMINI_API_KEY:
        print("GEMINI_API_KEY nao configurada. Defina no .env")
        return

    with open(caminho_csv, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        leads = list(reader)

    to_process = [
        l for l in leads
        if l.get("Email", "").strip() and not l.get("Mensagem", "").strip()
    ]
    skipped = len(leads) - len(to_process)

    print(f"Processando {len(to_process)} leads com email ({skipped} pulados)...")

    for lead in to_process:
        nome = lead.get("Nome", "")
        prompt = build_prompt(nome, variante)
        email_text = call_gemini(prompt)

        lead["Mensagem"] = email_text
        lead["Status"] = f"Mensagem gerada - {variante}"

        print(f"{nome}: email gerado")
        time.sleep(1)

    output_path = os.path.join(os.path.dirname(caminho_csv) or ".", "leads_final.csv")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        if leads:
            writer = csv.DictWriter(f, fieldnames=leads[0].keys())
            writer.writeheader()
            writer.writerows(leads)

    print(f"Pronto. {len(to_process)} emails gerados. Salvo em {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Geracao de cold emails com Gemini")
    parser.add_argument("--variante", choices=["A", "B", "C"], default="A")
    args = parser.parse_args()
    generate_emails("data/leads_enriched.csv", variante=args.variante)
