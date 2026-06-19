import csv
import os
import re
import time
from typing import Optional

from urllib.parse import urljoin
from bs4 import BeautifulSoup

import requests
from dotenv import load_dotenv

load_dotenv()

APOLLO_API_KEY = os.getenv("APOLLO_API_KEY")

COMMON_PATHS = [
    "",
    "/contato",
    "/contact",
    "/fale-conosco",
    "/sobre",
    "/about",
    "/empresa",
    "/politica-de-privacidade",
    "/privacy-policy",
]

GENERIC_LOCAL_PARTS = {
    "noreply", "no-reply", "no_reply", "donotreply", "do-not-reply",
    "wordpress", "noreply@wordpress",
}

GENERIC_DOMAIN_KEYWORDS = {
    "noreply", "no-reply", "wordpress", "google", "gmail",
    "facebook", "twitter", "instagram", "linkedin",
    "youtube", "tiktok", "whatsapp",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

def get_candidate_urls(base_url: str, session: requests.Session) -> list[str]:
    urls = set()

    if not base_url.startswith(("http://", "https://")):
        base_url = "https://" + base_url
    
    urls.add(base_url.rstrip("/"))

    for path in COMMON_PATHS:
        urls.add(urljoin(base_url, path))
    
    try:
        resp = session.get(base_url, timeout=8, headers=HEADERS)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        keywords = {
            "contato",
            "contact",
            "fale",
            "about",
            "sobre",
            "empresa",
            "privacy",
            "privacidade",
        }

        for link in soup.find_all("a", href=True):
            href = link["href"]

            if any(keyword in href.lower() for keyword in keywords):
                urls.add(urljoin(base_url, href))
    except requests.RequestException:
        pass

    return list(urls)

def scrape_website_for_emails(url: str, session: requests.Session) -> list[str]:
    found_emails = set()

    for candidate_url in get_candidate_urls(url, session):
        try:
            resp = session.get(
                candidate_url,
                timeout=8,
                headers=HEADERS
            )

            if resp.status_code >= 400:
                continue

            soup = BeautifulSoup(resp.text, "html.parser")
            for link in soup.find_all("a", href=True):
                href = link["href"]

                if href.startswith("mailto:"):
                    email = href.replace("mailto:", "").strip()
                    found_emails.add(email.lower())

            emails = extract_emails_from_html(resp.text)

            for email in emails:
                found_emails.add(email)

        except requests.RequestException:
            continue
    
    return sorted(found_emails)


def extract_instagram(html: str) -> Optional[str]:
    INSTAGRAM_REGEX = r"(https?:\/\/)?(www\.)?instagram\.com\/[A-Za-z0-9_.]+"
    
    match = re.search(INSTAGRAM_REGEX, html, re.IGNORECASE)

    if match:
        return match.group(0)
    
    return None

def extract_emails_from_html(html: str) -> list[str]:
    if not html:
        return []

    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    found = re.findall(pattern, html)

    seen = set()
    result = []
    for email in found:
        lower = email.lower()
        if lower in seen:
            continue
        seen.add(lower)

        local = lower.split("@")[0]
        domain = lower.split("@")[1]

        if local in GENERIC_LOCAL_PARTS:
            continue

        if any(kw in domain for kw in GENERIC_DOMAIN_KEYWORDS):
            continue

        result.append(lower)

    return result

def buscar_email_apollo(nome_empresa: str, cidade: str, session: requests.Session) -> Optional[str]:
    if not APOLLO_API_KEY:
        return None

    url = "https://api.apollo.io/api/v1/people/search"
    headers = {
        "Content-Type": "application/json",
        "Api-Key": APOLLO_API_KEY,
    }
    payload = {
        "organization_name": nome_empresa,
        "person_locations": [cidade],
        "per_page": 5,
    }

    try:
        resp = session.post(url, json=payload, headers=headers, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        people = data.get("people", [])
        for person in people:
            email = person.get("email")
            if email:
                return email
        return None
    except requests.RequestException:
        return None


def enrich_leads(caminho_csv: str, limite: Optional[int] = None):
    session = requests.Session()

    with open(caminho_csv, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        leads = list(reader)

    if limite:
        leads = leads[:limite]

    for lead in leads:
        nome = lead.get("Nome", "")
        website = lead.get("Website Atual", "")
        cidade = lead.get("Cidade", "")
        email = None

        if website and website.strip():
            found = scrape_website_for_emails(website, session)
            if found:
                email = found[0]
            time.sleep(0.5)

        if not email:
            email = buscar_email_apollo(nome, cidade, session)
            time.sleep(1)

        lead["Email"] = email or ""
        if email:
            lead["Status"] = "Enriquecido"
            print(f"✅ {nome}: {email}")
        else:
            lead["Status"] = "manual-linkedin"
            print(f"❌ {nome}: não encontrado")

    output_path = os.path.join(os.path.dirname(caminho_csv) or ".", "leads_enriched.csv")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        if leads:
            writer = csv.DictWriter(f, fieldnames=leads[0].keys())
            writer.writeheader()
            writer.writerows(leads)

    total = len(leads)
    found = sum(1 for l in leads if l["Email"])
    
    if found == 0: return None
    if found == total: print(f"\nPronto. Todos os {total} emails encontrados. Salvo em {output_path}")
    print(f"\nPronto. {found}/{total} emails encontrados. Salvo em {output_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Enriquecimento de emails de leads")
    parser.add_argument("--limite", type=int, default=None, help="Limitar número de leads a processar")
    args = parser.parse_args()

    enrich_leads("data/leads.csv", limite=args.limite)
