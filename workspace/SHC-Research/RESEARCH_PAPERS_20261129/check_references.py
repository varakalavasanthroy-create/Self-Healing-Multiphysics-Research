"""Check local manuscript sources and public DOI metadata without uploading data."""

import csv
import json
import re
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
DOI_LINK = re.compile(r"\]\(https://doi\.org/((?:[^()\s]|\([^()\s]+\))+)\)")
LOCAL_LINK = re.compile(r"\]\((?!https?://|#)([^)]+)\)")


def fetch(request):
    for _ in range(2):
        try:
            with urlopen(request, timeout=18) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code != 429:
                raise
            delay = error.headers.get("Retry-After", "5")
            if not delay.isdecimal() or int(delay) > 20:
                raise
            sleep(max(2, int(delay)))
    with urlopen(request, timeout=18) as response:
        return json.load(response)


def metadata(doi):
    api = f"https://api.crossref.org/works/{quote(doi, safe='')}"
    if doi.startswith("10.48550/"):
        request = Request(f"https://api.datacite.org/dois/{quote(doi, safe='')}", headers={"User-Agent": "SHC-reference-verification/1.0"})
        row = fetch(request)["data"]["attributes"]
        return [doi, "DataCite", row["titles"][0]["title"], row.get("publicationYear"),
                ", ".join(item["name"] for item in row["creators"]), row.get("url", "")]
    request = Request(api, headers={"User-Agent": "SHC-reference-verification/1.0"})
    row = fetch(request)["message"]
    names = ", ".join(f"{item.get('given', '')} {item.get('family', '')}".strip() for item in row.get("author", []))
    return [doi, "Crossref", row["title"][0], row["published"]["date-parts"][0][0], names, row["URL"]]


def main():
    references = set()
    links = []
    for paper in sorted(HERE.glob("*_manuscript.md")):
        source = paper.read_text(encoding="utf-8")
        references.update(DOI_LINK.findall(source))
        for target in LOCAL_LINK.findall(source):
            path = (paper.parent / unquote(target.strip("<>"))).resolve()
            links.append([paper.name, target, "DIRECTORY" if path.is_dir() else "FILE" if path.is_file() else "MISSING"])
    assert all(row[-1] != "MISSING" for row in links), [row for row in links if row[-1] == "MISSING"]
    resolved = [metadata(doi) for doi in sorted(references)]
    for filename, headings, rows in (
        ("REFERENCE_METADATA_CHECK.csv", ["doi", "registration_agency", "registered_title", "year", "authors", "source_url"], resolved),
        ("MANUSCRIPT_SOURCE_LINKS.csv", ["manuscript", "source", "available_as"], links),
    ):
        with (HERE / "supplement" / filename).open("w", encoding="utf-8-sig", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(headings)
            writer.writerows(rows)
    print(f"Verified {len(resolved)} distinct DOI records and {len(links)} local source links")


if __name__ == "__main__":
    main()
