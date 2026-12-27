# How the daily snow journal is written

1. Run `python3 tools/journal_data.py`. It prints the Marquette forecast discussion, the point forecasts, gridded snowfall, alerts, airport conditions and the observer snow reports.
2. Write one new entry at the top of `entries` in `journal.json`: `date` (YYYY-MM-DD, Eastern), a short `title`, and `body` as 3 or 4 plain paragraphs.
3. Rules: use only numbers that appear in the script output. Never invent a figure, a trail condition or a groomer report. If a source failed to load, say so in the entry instead of guessing. Plain, friendly voice; no sign-off; do not write as, or imitate, any real person.
4. Keep the newest 60 entries. If an entry for today already exists, replace it.
5. Check `python3 -c "import json;json.load(open('journal.json'))"` passes, then commit only `journal.json` and push to `main`.
