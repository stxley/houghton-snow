#!/usr/bin/env python3
"""Print the raw facts for today's snow journal entry (NWS Marquette + ACIS observers)."""
import json, re, html, subprocess, datetime
UA = 'stxley-snow-sites (github.com/stxley)'
def get(u, data=None):
    a = ['curl', '-s', '-m', '40', '-A', UA, u]
    if data: a += ['-H', 'Content-Type: application/json', '-d', data]
    return subprocess.run(a, capture_output=True, text=True).stdout
def J(u, data=None):
    try: return json.loads(get(u, data))
    except Exception as e: print('!! could not load', u, e); return None
today = datetime.date.today()
print('=== NWS Marquette area forecast discussion ===')
t = get('https://forecast.weather.gov/product.php?site=MQT&issuedby=MQT&product=AFD&format=txt&version=1&glossary=0')
m = re.search(r'<pre[^>]*>(.*?)</pre>', t, re.S); print(html.unescape(m.group(1))[:7000] if m else '!! no discussion text')
for name, ll in (('South Range', '47.0702,-88.6432'), ('Houghton', '47.1211,-88.5694'), ('Twin Lakes', '46.8908,-88.8593'), ('Calumet', '47.2466,-88.454')):
    p = J('https://api.weather.gov/points/' + ll)
    if not p: continue
    p = p['properties']; fc = J(p['forecast']); g = J(p['forecastGridData'])
    print('\n=== Forecast,', name, '===')
    if fc and name == 'South Range':
        for q in fc['properties']['periods'][:10]: print(q['name'], '|', q['detailedForecast'])
    if g:
        v = g['properties']['snowfallAmount']['values']
        print('Gridded snowfall, inches by 6-hour block (UTC start):', [(x['validTime'][5:13], round(x['value'] / 25.4, 1)) for x in v if x['value']] or 'none in the grid')
a = J('https://api.weather.gov/alerts/active?point=47.0702,-88.6432')
print('\n=== Active alerts, South Range ===');  print([f['properties']['headline'] for f in a['features']] if a else '!!')
o = J('https://api.weather.gov/stations/KCMX/observations/latest')
if o: o = o['properties']; print('\n=== Houghton County Airport ===', o['timestamp'], 'temp C', o['temperature']['value'], o['textDescription'], 'wind km/h', o['windSpeed']['value'], 'gust', o['windGust']['value'])
sy = today.year if today.month >= 7 else today.year - 1
print('\n=== Observer reports (date, new snow in, depth in; M = not reported, T = trace) ===')
for sid in ('US1MIHG0021', 'US1MIHG0001', '206780', '204668'):
    d = J('https://data.rcc-acis.org/StnData', json.dumps({'sid': sid, 'sdate': f'{sy}-10-01', 'edate': str(today), 'elems': [{'name': 'snow'}, {'name': 'snwd'}]}))
    if not d: continue
    rows = d['data']; n = lambda v: 0.0 if v == 'T' else (float(v) if v != 'M' else None)
    print(d['meta']['name'], '| season total', round(sum(n(r[1]) or 0 for r in rows), 1), '| days not reported', sum(r[1] == 'M' for r in rows), 'of', len(rows), '| last 7:', rows[-7:])
