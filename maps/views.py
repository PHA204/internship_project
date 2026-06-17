from django.shortcuts import render
from django.http import JsonResponse
import json
import os
from django.conf import settings
import psycopg2

DB_CONFIG = {
    'host': '127.0.0.1',
    'database': 'diaChinh',
    'user': 'postgres',
    'password': '123456',
    'port': 5432,
}

def api_hientrang(request):
    geojson_path = os.path.join(settings.BASE_DIR, 'static', 'data', 'hacdich_hientrang.geojson')
    with open(geojson_path, encoding='utf-8') as f:
        data = json.load(f)
    return JsonResponse(data)

def map_view(request):
    return render(request, 'maps/index.html')


def api_tim_thua(request):
    so_to = request.GET.get('to', '').strip()
    so_thua = request.GET.get('thua', '').strip()

    if not so_to:
        return JsonResponse({'error': 'Vui lòng nhập số tờ'}, status=400)

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    if so_thua:
        cur.execute("""
            SELECT so_to, so_thua, dien_tich, loai_dat, mdsd,
                   chu_su_dung, dia_chi, tam_lng, tam_lat
            FROM thua_dat WHERE so_to=%s AND so_thua=%s
        """, (so_to, so_thua))
    else:
        cur.execute("""
            SELECT so_to, so_thua, dien_tich, loai_dat, mdsd,
                   chu_su_dung, dia_chi, tam_lng, tam_lat
            FROM thua_dat WHERE so_to=%s
            ORDER BY CAST(so_thua AS INTEGER)
        """, (so_to,))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return JsonResponse({'error': 'Không tìm thấy thửa đất'}, status=404)

    results = []
    for r in rows:
        results.append({
            'so_to': r[0], 'so_thua': r[1],
            'dien_tich': r[2], 'loai_dat': r[3], 'mdsd': r[4],
            'chu_su_dung': r[5], 'dia_chi': r[6],
            'lng': r[7], 'lat': r[8],
        })

    return JsonResponse({'results': results})

def api_solieu(request):
    geojson_path = os.path.join(settings.BASE_DIR, 'static', 'data', 'hacdich_solieu.geojson')
    with open(geojson_path, encoding='utf-8') as f:
        data = json.load(f)
    return JsonResponse(data)

def api_merged(request):
    geojson_path = os.path.join(settings.BASE_DIR, 'static', 'data', 'merged_wgs84.geojson')
    with open(geojson_path, encoding='utf-8') as f:
        data = json.load(f)
    return JsonResponse(data)

def merged_view(request):
    return render(request, 'maps/merged.html')