"""Выгружает публичные поля календаря для статического сайта."""

import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://api.airtable.com/v0/app2Ho3VmHJhOW63x"
FIELDS = {
    "Disciplines": ["Discipline Name"],
    "Locations": ["City", "Location Name"],
    "Races": ["Race Name", "Date", "Discipline", "Location", "Registration Link"],
}


def load_table(table, fields):
    headers = {"Authorization": "Bearer " + os.environ["AIRTABLE_TOKEN_READ"]}
    records = []
    params = {}
    while True:
        request = Request(f"{BASE}/{table}?{urlencode(params)}", headers=headers)
        with urlopen(request, timeout=30) as response:
            page = json.load(response)
        for row in page["records"]:
            public = {k: row["fields"][k] for k in fields if k in row["fields"]}
            records.append({"id": row["id"], "fields": public})
        if not page.get("offset"):
            return records
        params["offset"] = page["offset"]


if __name__ == "__main__":
    calendar = {name: load_table(name, fields) for name, fields in FIELDS.items()}
    Path("calendar.json").write_text(json.dumps(calendar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
