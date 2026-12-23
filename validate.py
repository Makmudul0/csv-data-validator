#!/usr/bin/env python3
"""Check a csv file against simple rules from a json file."""

import argparse
import csv
import json
import math
import re
import sys
from datetime import datetime

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def check_value(value, rule):
    """Return a problem message or None when the value is fine."""
    kind = rule.get("type", "text")

    if value == "":
        if rule.get("required"):
            return "value is missing"
        return None

    if kind == "int":
        try:
            number = int(value)
        except ValueError:
            return "not a whole number"
    elif kind == "float":
        try:
            number = float(value)
        except ValueError:
            return "not a number"
        if not math.isfinite(number):
            return "not a number"
    elif kind == "date":
        fmt = rule.get("format", "%Y-%m-%d")
        try:
            datetime.strptime(value, fmt)
        except ValueError:
            return "date does not match " + fmt
        number = None
    elif kind == "email":
        if not EMAIL_RE.match(value):
            return "not a valid email"
        number = None
    else:
        number = None

    if number is not None:
        if "min" in rule and number < rule["min"]:
            return "below minimum " + str(rule["min"])
        if "max" in rule and number > rule["max"]:
            return "above maximum " + str(rule["max"])

    allowed = rule.get("allowed")
    if allowed and value not in allowed:
        return "not in allowed values"

    pattern = rule.get("pattern")
    if pattern and not re.match(pattern, value):
        return "does not match pattern"

    return None


def main():
    parser = argparse.ArgumentParser(description="Validate a csv file with json rules")
    parser.add_argument("csv_file")
    parser.add_argument("rules_file")
    parser.add_argument("--report", default="report.csv", help="where to save problems")
    args = parser.parse_args()

    try:
        with open(args.rules_file, encoding="utf-8") as f:
            rules = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print("could not read rules:", e)
        return 2

    columns = rules.get("columns", {})
    required_columns = rules.get("required_columns", list(columns))
    problems = []
    seen = {name: set() for name, rule in columns.items() if rule.get("unique")}
    rows = 0

    try:
        f = open(args.csv_file, newline="", encoding="utf-8-sig")
    except OSError as e:
        print("could not open csv:", e)
        return 2

    with f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            print("csv has no header row")
            return 2

        for name in required_columns:
            if name not in reader.fieldnames:
                problems.append((0, name, "", "column is missing"))

        for line, row in enumerate(reader, start=2):
            rows += 1
            for name, rule in columns.items():
                if name not in reader.fieldnames:
                    continue
                value = (row.get(name) or "").strip()
                problem = check_value(value, rule)
                if problem:
                    problems.append((line, name, value, problem))
                if name in seen and value != "":
                    if value in seen[name]:
                        problems.append((line, name, value, "duplicate value"))
                    seen[name].add(value)

    with open(args.report, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["row", "column", "value", "problem"])
        writer.writerows(problems)

    print(f"checked {rows} rows")
    word = "problem" if len(problems) == 1 else "problems"
    print(f"found {len(problems)} {word}")
    print("report saved to", args.report)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
