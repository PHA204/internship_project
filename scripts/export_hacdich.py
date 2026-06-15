import ezdxf
import json
from pyproj import Transformer

# ============================================================
# Cấu hình
# ============================================================
DXF_FILE = 'D:/Data/HienTrang.dxf'
OUTPUT   = 'static/data/hacdich_hientrang.geojson'
SKIP_ACI = {7, 252, 30}  # bỏ qua ranh giới/nền

# Chuyển tọa độ VN2000 → WGS84
transformer = Transformer.from_crs(
    '+proj=tmerc +lat_0=0 +lon_0=107.75 +k=0.9999 '
    '+x_0=500000 +y_0=0 +ellps=WGS84 '
    '+towgs84=-191.90441429,-39.30318279,-111.45032835,'
    '0.00928836,-0.01975479,0.00427372,0.252906278 +units=m +no_defs',
    'epsg:4326', always_xy=True
)

mau_dat = {
    11:  {'ten': 'Dat san xuat KD phi NN', 'ma': 'SKC', 'hex': '#FF7F7F'},
    30:  {'ten': 'Dat giao thong',         'ma': 'DGT', 'hex': '#FF7F00'},
    31:  {'ten': 'Cay lau nam',            'ma': 'CLN', 'hex': '#FFBF7F'},
    41:  {'ten': 'Dat trong cay hang nam', 'ma': 'HNK', 'hex': '#FFDF7F'},
    51:  {'ten': 'Dat phi nong nghiep',    'ma': 'BHK', 'hex': '#FFFF7F'},
    61:  {'ten': 'Khac',                   'ma': 'NKH',  'hex': '#FFFF7F'},
    131: {'ten': 'Dat mat nuoc',           'ma': 'MNC', 'hex': '#7FFFFF'},
    211: {'ten': 'Dat o do thi',           'ma': 'ODT', 'hex': '#FF7FFF'},
    213: {'ten': 'Dat o do thi',           'ma': 'ODT', 'hex': '#FF7FFF'},
    254: {'ten': 'Dat trong',              'ma': 'DT',  'hex': '#CCCCCC'},
}

# ============================================================
# Hàm tính diện tích polygon (Shoelace)
# ============================================================
def tinh_dien_tich(coords):
    n = len(coords)
    area = 0
    for i in range(n):
        j = (i + 1) % n
        area += coords[i][0] * coords[j][1]
        area -= coords[j][0] * coords[i][1]
    return abs(area) / 2

# ============================================================
# Đọc file DXF
# ============================================================
print(f'Đang đọc {DXF_FILE}...')
doc = ezdxf.readfile(DXF_FILE)
msp = doc.modelspace()

# Xem màu trong file
mau_trong_file = {}
for entity in msp:
    if hasattr(entity, 'dxf'):
        c = entity.dxf.get('color', 7)
        mau_trong_file[c] = mau_trong_file.get(c, 0) + 1

print('Các màu ACI trong file:')
for k, v in sorted(mau_trong_file.items(), key=lambda x: -x[1]):
    info = mau_dat.get(k, {'ten': 'BỎ QUA' if k in SKIP_ACI else '?', 'ma': '-'})
    skip = ' [BỎ QUA]' if k in SKIP_ACI else ''
    print(f'  ACI {k:3d}: {v:4d} entities -> {info["ma"]} {info["ten"]}{skip}')

# ============================================================
# Xuất features
# ============================================================
features = []

for entity in msp:
    if not hasattr(entity, 'dxf'):
        continue

    color = entity.dxf.get('color', 7)

    # Bỏ qua màu nền/ranh
    if color in SKIP_ACI:
        continue

    info = mau_dat.get(color, {'ten': 'Khac', 'ma': 'KH', 'hex': '#CCCCCC'})

    try:
        if entity.dxftype() == 'HATCH':
            for path in entity.paths:
                pts_vn = []
                if hasattr(path, 'vertices'):
                    pts_vn = [[v[0], v[1]] for v in path.vertices]
                elif hasattr(path, 'edges'):
                    for edge in path.edges:
                        if hasattr(edge, 'start'):
                            pts_vn.append([edge.start[0], edge.start[1]])

                if len(pts_vn) < 3:
                    continue

                # Chuyển tọa độ VN2000 → WGS84
                pts_wgs = []
                for p in pts_vn:
                    lng, lat = transformer.transform(p[0], p[1])
                    pts_wgs.append([lng, lat])
                pts_wgs.append(pts_wgs[0])  # đóng vòng

                features.append({
                    'type': 'Feature',
                    'properties': {
                        'aci':     color,
                        'ma_dat':  info['ma'],
                        'ten_dat': info['ten'],
                        'hex':     info['hex'],
                    },
                    'geometry': {
                        'type': 'Polygon',
                        'coordinates': [pts_wgs]
                    }
                })
    except Exception as e:
        pass

print(f'\nTổng features trước sort: {len(features)}')

# ============================================================
# Debug: xem ACI nào có diện tích lớn nhất
# ============================================================
print('\nDiện tích theo ACI:')
by_aci = {}
for f in features:
    aci = f['properties']['aci']
    area = tinh_dien_tich(f['geometry']['coordinates'][0])
    if aci not in by_aci:
        by_aci[aci] = []
    by_aci[aci].append(area)

for aci, areas in sorted(by_aci.items()):
    ma = mau_dat.get(aci, {}).get('ma', '?')
    print(f'  ACI {aci:3d} ({ma}): {len(areas)} features, '
          f'max={max(areas):.6f}, total={sum(areas):.6f}')

# ============================================================
# Sort: polygon lớn vẽ trước, nhỏ vẽ sau (hiện trên cùng)
# ============================================================
features.sort(
    key=lambda f: tinh_dien_tich(f['geometry']['coordinates'][0]),
    reverse=True  # lớn trước
)

# ============================================================
# Lưu file
# ============================================================
geojson = {'type': 'FeatureCollection', 'features': features}
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(geojson, f, ensure_ascii=False)

print(f'\n✅ Xuất {len(features)} features → {OUTPUT}')