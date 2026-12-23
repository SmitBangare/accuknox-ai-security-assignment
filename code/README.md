# Assignment 1 code

Smit Bangare

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python books_api_sqlite.py
python student_scores_chart.py
python student_scores_chart.py --sample
python csv_to_sqlite.py users.csv
```

All three scripts are safe to run again. Duplicates are skipped and
counted. Bad rows are skipped and counted. Nothing is overwritten.

Scores API format I assumed: a JSON list of `{"name": ..., "score": ...}`.
`student` / `test_score` key names also work. Scores are out of 100.
