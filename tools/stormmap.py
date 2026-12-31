#!/usr/bin/env python3
"""Record when the NWS Marquette expected-snowfall map was last redrawn, so the pages show it only while it is current."""
import subprocess, json, email.utils, datetime
U = 'https://www.weather.gov/images/mqt/winter/StormTotalSnow.jpg'
h = subprocess.run(['curl', '-sI', '-m', '30', '-A', 'Mozilla/5.0', U], capture_output=True, text=True).stdout
lm = next((l.split(':', 1)[1].strip() for l in h.splitlines() if l.lower().startswith('last-modified:')), None)
if not lm: raise SystemExit('no Last-Modified header; keeping the old file')
json.dump({'modified': email.utils.parsedate_to_datetime(lm).astimezone(datetime.timezone.utc).isoformat(), 'url': U}, open('stormmap.json', 'w'))
print(lm)
