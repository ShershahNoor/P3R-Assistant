import re
from collections import OrderedDict

INPUT_FILE = "guide.txt"
OUTPUT_FILE = "guidedata.py"

MONTHS = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}

DATE_REGEX = re.compile(
    r"^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\s+"
    r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})"
)

def clean_line(line: str) -> str:
    line = line.strip()
    if not line:
        return ""

    line = line.replace("*", "•")

    line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    return line


def main():
    guide_data = OrderedDict()

    current_key = None
    current_lines = []

    with open(INPUT_FILE, "r", encoding="utf-8", errors="ignore") as f:
        for raw_line in f:
            line = raw_line.strip()

            date_match = DATE_REGEX.match(line)

            if date_match:
                if current_key and current_lines:
                    guide_data[current_key] = "<br>".join(
                        l for l in current_lines if l
                    )

                weekday, month_name, day = date_match.groups()
                month = MONTHS[month_name]
                day = int(day)

                current_key = (month, day)
                current_lines = [
                    f"<b>{month_name} {day} ({weekday})</b>"
                ]
                continue

            if current_key:
                cleaned = clean_line(raw_line)
                if cleaned:
                    current_lines.append(cleaned)

        if current_key and current_lines:
            guide_data[current_key] = "<br>".join(
                l for l in current_lines if l
            )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("from typing import Dict, Tuple\n\n")
        out.write("GUIDE_DATA: Dict[Tuple[int, int], str] = {\n")

        for (month, day), text in guide_data.items():
            out.write(
    f"    ({month}, {day}): '''{text}''',\n"
    )

    print(f"✔ Conversion complete! Output written to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
