"""Report aggregate downloads only. No client-side tracking or user data."""

import json
from urllib.error import HTTPError
from urllib.request import urlopen

URL = "https://pypistats.org/api/packages/surveillanceqc/recent"


def summary(data):
    rows = ["## SurveillanceQC downloads", "", "| Window | PyPI downloads |", "| --- | ---: |"]
    for key in ("last_day", "last_week", "last_month"):
        value = data.get(key)
        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid aggregate for {key}")
        rows.append(f"| {key.replace('_', ' ')} | {value:,} |")
    return "\n".join(rows)


if __name__ == "__main__":
    try:
        with urlopen(URL, timeout=20) as response:
            print(summary(json.load(response)["data"]))
    except HTTPError as exc:
        if exc.code != 404:
            raise
        print("No PyPI Stats report available yet. The download count is unknown.")
    print("\nSource: [PyPI Stats](https://pypistats.org/packages/surveillanceqc).")
    print("Overlapping windows include repeat and automated downloads. They do not count users.")
