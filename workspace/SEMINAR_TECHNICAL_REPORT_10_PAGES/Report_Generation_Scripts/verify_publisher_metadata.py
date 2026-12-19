"""Check public bibliography metadata without transmitting project files or prose."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import html
import json
from pathlib import Path
from time import sleep
import unicodedata
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


BASE = Path(__file__).resolve().parent


def comparison_key(text):
    text = unicodedata.normalize("NFKD", html.unescape(str(text)))
    return "".join(ch for ch in text.casefold() if ch.isalnum())


def get_record(request):
    for delay in (2, 5, None):
        try:
            with urlopen(request, timeout=12) as source:
                return json.load(source)["message"]
        except HTTPError as error:
            if delay is None or error.code != 429:
                raise
            sleep(delay)


def verify(row):
    address = "https://api.crossref.org/works/" + quote(row["doi"], safe="/")
    request = Request(address, headers={"User-Agent": "SeminarReferences/1.0"})
    receipt = {"key": row["key"], "doi": row["doi"], "registry_url": address}
    try:
        item = get_record(request)
    except (OSError, ValueError, KeyError) as error:
        return {**receipt, "status": "registry request unavailable", "note": str(error)}
    title = item["title"][0]
    authors = [entry.get("family", "") for entry in item.get("author", [])]
    years = {
        candidate["date-parts"][0][0]
        for name in ("published-print", "published-online", "published", "issued")
        if (candidate := item.get(name)) and candidate.get("date-parts")
        and candidate["date-parts"][0]
    }
    checks = {
        "doi": item["DOI"].casefold() == row["doi"].casefold(),
        "title": comparison_key(title).removeprefix("a") == comparison_key(row["title"]).removeprefix("a"),
        "year": row["year"] in years,
        "volume": str(item.get("volume")) == row["volume"],
        "issue": comparison_key(item.get("issue", "")) == comparison_key(row["issue"]),
        "pages": comparison_key(item.get("page", "")) == comparison_key(row["pages"]),
        "surname_order": [comparison_key(a) for a in authors] == [comparison_key(a.split()[-1]) for a in row["authors"]],
    }
    return {**receipt, "status": "matched" if all(checks.values()) else "review registry differences",
            "checks": checks, "publisher": item.get("publisher"), "registry_title": title,
            "registry_authors": authors, "registry_years": sorted(years), "registry_volume": item.get("volume"),
            "registry_issue": item.get("issue"), "registry_pages": item.get("page"), "registry_type": item.get("type")}


def main():
    literature = json.loads((BASE / "literature_verified.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=2) as workers:
        records = list(workers.map(verify, literature))
    payload = {"checked_utc": datetime.now(timezone.utc).isoformat(), "records": records}
    (BASE / "publisher_metadata_receipt.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for entry in records:
        print(entry["key"], entry["status"], ", ".join(name for name, value in entry.get("checks", {}).items() if not value))


if __name__ == "__main__":
    main()
