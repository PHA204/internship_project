import json
import numpy as np
from scipy.spatial import KDTree
from pyproj import Transformer

INPUT  = 'D:/solieu.geojson'  # ← đổi đường dẫn
OUTPUT = 'static/data/hacdich_solieu.geojson'

transformer = Transformer.from_crs(
    '+proj=tmerc +lat_0=0 +lon_0=107.75 +k=0.9999 '
    '+x_0=500000 +y_0=0 +ellps=WGS84 '
    '+towgs84=-191.90441429,-39.30318279,-111.45032835,'
    '0.00928836,-0.01975479,0.00427372,0.252906278 +units=m +no_defs',
    'epsg:4326', always_xy=True
)

with open(INPUT, encoding='utf-8') as f:
    data = json.load(f)

loai_dat  = []
dien_tich = []
so_thua   = []
so_to     = []

for feat in data['features']:
    layer  = feat['properties'].get('Layer', '')
    coords = feat['geometry']['coordinates']
    text   = (feat['properties'].get('Text', '') or '').strip()
    x, y   = coords[0], coords[1]
    item   = {'text': text, 'x': x, 'y': y}

    if   layer == 'Level 33': loai_dat.append(item)
    elif layer == 'Level 54': dien_tich.append(item)
    elif layer == 'Level 62': so_thua.append(item)
    elif layer == 'Level 61': so_to.append(item)

print(f'Loai dat: {len(loai_dat)}, Dien tich: {len(dien_tich)}')
print(f'So thua:  {len(so_thua)},  So to:     {len(so_to)}')

# Build KDTree cho loại đất và diện tích
tree_loai = KDTree([[x['x'], x['y']] for x in loai_dat])
tree_dt   = KDTree([[x['x'], x['y']] for x in dien_tich])

MAX_DIST = 200  # tăng từ 50 lên 200m

features_out = []
skipped = 0

for thua, to in zip(so_thua, so_to):
    if thua['text'] in ('0', '') or to['text'] in ('0', ''):
        skipped += 1
        continue

    # Chuyển tọa độ
    lng, lat = transformer.transform(thua['x'], thua['y'])

    # Tìm loại đất gần nhất
    dist_l, idx_l = tree_loai.query([thua['x'], thua['y']])
    loai_text = loai_dat[idx_l]['text'] if dist_l < MAX_DIST else ''

    # Tìm diện tích gần nhất
    dist_d, idx_d = tree_dt.query([thua['x'], thua['y']])
    dt_text = dien_tich[idx_d]['text'] if dist_d < MAX_DIST else ''

    features_out.append({
        'type': 'Feature',
        'properties': {
            'so_to':     to['text'],
            'so_thua':   thua['text'],
            'loai_dat':  loai_text,
            'dien_tich': dt_text,
        },
        'geometry': {
            'type': 'Point',
            'coordinates': [lng, lat]
        }
    })

geojson = {'type': 'FeatureCollection', 'features': features_out}
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(geojson, f, ensure_ascii=False)

print(f'\n✅ Xuất {len(features_out)} thửa (bỏ qua {skipped})')
for feat in features_out[:5]:
    print(feat['properties'])