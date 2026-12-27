#!/usr/bin/env python3
"""Refresh up/trails.json from the Michigan DNR open trail data (snowmobile trails, Upper Peninsula)."""
import json, subprocess, urllib.parse, datetime, sys
B = 'https://gisagoegle.state.mi.us/arcgis/rest/services/DNR/DNRTrailsOPENDATA/FeatureServer/15/query'
feats, off = [], 0
while True:
    q = {'where': "Peninsula='Upper Peninsula'", 'outFields': 'SnowmobileName,OpenClosedStatusSnowmobile,SegmentLengthMiles,County,PublicComments', 'outSR': '4326',
         'maxAllowableOffset': '0.0006', 'geometryPrecision': '4', 'f': 'geojson', 'resultOffset': str(off), 'resultRecordCount': '1000', 'orderByFields': 'OBJECTID'}
    d = json.loads(subprocess.run(['curl', '-s', '-m', '120', B + '?' + urllib.parse.urlencode(q)], capture_output=True, text=True).stdout)
    f = d.get('features', []); feats += f
    if not f or not d.get('exceededTransferLimit'): break
    off += len(f)
if len(feats) < 1000: sys.exit('too few trail segments returned (%d); keeping the old file' % len(feats))
out = []
for f in feats:
    p, g = f['properties'], f['geometry']
    if not g: continue
    lines = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    closed = p['OpenClosedStatusSnowmobile'] != 'Open'
    name = (p['SnowmobileName'] or '').replace('UP ', '').strip()
    out.append({'n': '' if name == '-1' else name, 's': 1 if closed else 0, 'r': p['OpenClosedStatusSnowmobile'] if closed else '', 'm': (p['PublicComments'] or '') if closed else '',
                'c': p['County'] or '', 'l': [[[round(y, 4), round(x, 4)] for x, y in ln] for ln in lines]})
json.dump({'fetched': datetime.date.today().isoformat(), 'miles': round(sum(f['properties']['SegmentLengthMiles'] or 0 for f in feats)), 'trails': out},
          open('up/trails.json', 'w'), separators=(',', ':'))
print(len(out), 'segments')
