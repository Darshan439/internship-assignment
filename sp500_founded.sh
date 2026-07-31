set -euo pipefail

CSV_URL="https://raw.githubusercontent.com/datasets/s-and-p-500-companies/refs/heads/main/data/constituents.csv"
TMP_FILE=$(mktemp)

curl -s "$CSV_URL" -o "$TMP_FILE"

python3 - "$TMP_FILE" <<'EOF'
import csv
import re
import sys

path = sys.argv[1]
rows = []

with open(path, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        name = row["Security"]
        location = row["Headquarters Location"]
        founded_raw = row["Founded"]

        # "Founded" can look like "2013 (1888)" - take the first year found
        match = re.search(r"\d{4}", founded_raw)
        if not match:
            continue
        year = int(match.group())

        rows.append((year, name, location))

rows.sort(key=lambda r: r[0])

for year, name, location in rows:
    print(f"{name:<35} | {location:<35} | {year}")
EOF

rm -f "$TMP_FILE"
