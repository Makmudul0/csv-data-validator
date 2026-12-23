# csv-data-validator

A small script I use to check a csv file before I trust it. Scraped data often has missing values, wrong types and duplicate ids. This checks the file against rules I write in a json file and saves every problem it finds into a report csv.

No extra packages needed. It only uses the Python standard library.

## Usage

```
python3 validate.py sample_data.csv rules.json --report sample_report.csv
```

It prints how many rows were checked and how many problems were found. The exit code is 0 when the file is clean, 1 when problems were found and 2 when a file could not be read. That makes it easy to use in a script or a scheduled job.

## Rules file

The rules file says which columns must exist and what each column should look like.

```json
{
  "required_columns": ["id", "name", "price", "status", "order_date"],
  "columns": {
    "id": {"type": "int", "required": true, "unique": true},
    "name": {"type": "text", "required": true},
    "price": {"type": "float", "min": 0},
    "status": {"allowed": ["paid", "pending", "cancelled"]},
    "order_date": {"type": "date", "format": "%Y-%m-%d"},
    "email": {"type": "email"}
  }
}
```

Supported types are int, float, date, email and text. A column rule can also use required, unique, min, max, allowed and pattern. Empty values are fine unless the column is required. Spaces around values are ignored.

## Sample

`sample_data.csv` has a few bad rows on purpose. Running the command above gives `sample_report.csv` with one line per problem. Each line has the row number, the column name, the bad value and what is wrong with it.

## Notes

Values like nan and inf are treated as bad numbers. Dates must be real dates, so 2026-02-31 fails. The report is a plain csv, so it opens fine in Excel or Google Sheets.
