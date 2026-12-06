"""Panel de estadísticas de GitHub del perfil (SVG), a partir del gráfico público de contribuciones.

Uso: python estadisticas.py <usuario> <salida.svg>
Cuenta también las contribuciones privadas, porque el perfil las muestra de forma anónima.
"""
import re, sys, urllib.request
from collections import defaultdict
from datetime import date, timedelta

USUARIO, SALIDA = sys.argv[1], sys.argv[2]
F = "'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
DIAS = ["L", "M", "X", "J", "V", "S", "D"]
# Lenguajes de mis proyectos (privados, por eso van a mano): aprox. por tamaño del código sin archivos de datos.
LENGUAJES = [("JavaScript", 84, "#f7df1e"), ("CSS", 10, "#a78bfa"), ("HTML", 3, "#f06529"), ("Java", 2, "#06b6d4"), ("Otros", 1, "#64748b")]

pet = urllib.request.Request(f"https://github.com/users/{USUARIO}/contributions", headers={"User-Agent": "estadisticas-perfil"})
html = urllib.request.urlopen(pet, timeout=30).read().decode("utf-8")
fechas = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})" id="([^"]+)"', html))
fechas = {v: k for k, v in fechas.items()}  # id -> fecha
dias = {}
for ide, texto in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
    if ide in fechas:
        m = re.match(r"(\d+) contribution", texto)
        dias[date.fromisoformat(fechas[ide])] = int(m.group(1)) if m else 0
if not dias:
    sys.exit("No se pudo leer el gráfico de contribuciones")

hoy = max(dias)
orden = sorted(dias)
total = sum(dias.values())
activos = sum(1 for d in orden if dias[d])
mejor_dia = max(orden, key=lambda d: dias[d])
este_mes = sum(v for d, v in dias.items() if d.year == hoy.year and d.month == hoy.month)

larga = actual = 0
racha = 0
for d in orden:
    racha = racha + 1 if dias[d] else 0
    larga = max(larga, racha)
d = hoy if dias[hoy] else hoy - timedelta(days=1)  # hoy aún puede estar en curso
while d in dias and dias[d]:
    actual += 1
    d -= timedelta(days=1)

por_mes = []
for i in range(11, -1, -1):
    a, m = hoy.year, hoy.month - i
    while m <= 0:
        a, m = a - 1, m + 12
    por_mes.append((MESES[m - 1], sum(v for x, v in dias.items() if x.year == a and x.month == m)))
por_dia = defaultdict(int)
for x, v in dias.items():
    por_dia[x.weekday()] += v

def fecha_es(x):
    return f"{x.day} {MESES[x.month - 1]} {x.year}"

W = 880
p = []
p.append(f'<rect class="tarjeta" x="6" y="6" width="{W-12}" height="__ALTO__" rx="20"/>')
p.append(f'<text class="titulo" x="40" y="48">📊 MIS ESTADÍSTICAS EN GITHUB</text>')
p.append(f'<text class="sub" x="{W-40}" y="48" text-anchor="end">Último año, con repos privados  |  {fecha_es(hoy)}</text>')

fichas = [
    ("🟣", f"{total}", "contribuciones en 12 meses"),
    ("🗓️", f"{activos}", "días con actividad"),
    ("📅", f"{este_mes}", f"contribuciones en {MESES[hoy.month-1]}"),
    ("🔥", f"{actual} {'día' if actual == 1 else 'días'}", "racha actual"),
    ("🏅", f"{larga} {'día' if larga == 1 else 'días'}", "racha más larga"),
    ("⚡", f"{dias[mejor_dia]}", f"mejor día ({mejor_dia.day} {MESES[mejor_dia.month-1]})"),
]
ancho_f, alto_f, hueco = (W - 80 - 2 * 16) / 3, 88, 16
for i, (e, n, t) in enumerate(fichas):
    x = 40 + (i % 3) * (ancho_f + hueco)
    y = 74 + (i // 3) * (alto_f + 14)
    p.append(f'<rect class="ficha" x="{x:.1f}" y="{y}" width="{ancho_f:.1f}" height="{alto_f}" rx="14"/>')
    p.append(f'<text x="{x+22:.1f}" y="{y+54}" style="font-size:26px">{e}</text>')
    p.append(f'<text class="num" x="{x+66:.1f}" y="{y+44}">{n}</text>')
    p.append(f'<text class="etq" x="{x+66:.1f}" y="{y+68}">{t}</text>')

# Barras por mes
y0 = 74 + 2 * alto_f + 14 + 30
p.append(f'<text class="seccion" x="40" y="{y0+16}">CONTRIBUCIONES POR MES</text>')
cx0, cw, ch = 40, 520, 150
base = y0 + 40 + ch
tope = max(v for _, v in por_mes) or 1
bw = cw / 12
for i, (m, v) in enumerate(por_mes):
    h = max(3, v / tope * ch) if v else 3
    x = cx0 + i * bw + 8
    p.append(f'<rect x="{x:.1f}" y="{base-h:.1f}" width="{bw-16:.1f}" height="{h:.1f}" rx="6" fill="url(#barra)" opacity="{1 if v else .25}" class="crece" style="animation-delay:{i*0.07:.2f}s"/>')
    if v:
        p.append(f'<text class="valor aparece" x="{x+(bw-16)/2:.1f}" y="{base-h-8:.1f}" text-anchor="middle" style="animation-delay:{0.6 + i*0.07:.2f}s">{v}</text>')
    p.append(f'<text class="eje" x="{x+(bw-16)/2:.1f}" y="{base+20}" text-anchor="middle">{m}</text>')
p.append(f'<line x1="{cx0}" y1="{base+.5}" x2="{cx0+cw}" y2="{base+.5}" stroke="#2e2850"/>')

# Barras por día de la semana
dx0 = 600
p.append(f'<text class="seccion" x="{dx0}" y="{y0+16}">POR DÍA DE LA SEMANA</text>')
tope_d = max(por_dia.values()) or 1
dw = (W - 40 - dx0) / 7
for i in range(7):
    v = por_dia[i]
    h = max(3, v / tope_d * ch) if v else 3
    x = dx0 + i * dw + 6
    p.append(f'<rect x="{x:.1f}" y="{base-h:.1f}" width="{dw-12:.1f}" height="{h:.1f}" rx="6" fill="url(#barra2)" opacity="{1 if v else .25}" class="crece" style="animation-delay:{0.4 + i*0.07:.2f}s"/>')
    p.append(f'<text class="eje" x="{x+(dw-12)/2:.1f}" y="{base+20}" text-anchor="middle">{DIAS[i]}</text>')
p.append(f'<line x1="{dx0}" y1="{base+.5}" x2="{W-40}" y2="{base+.5}" stroke="#2e2850"/>')

# Lenguajes
yl = base + 56
p.append(f'<text class="seccion" x="40" y="{yl}">LENGUAJES EN MIS PROYECTOS</text>')
p.append(f'<text class="sub" x="{W-40}" y="{yl}" text-anchor="end">KeepSong y EktoPlackXD951, aproximado</text>')
x = 40.0
lw = W - 80
p.append(f'<clipPath id="redondo"><rect x="40" y="{yl+14}" width="{lw}" height="14" rx="7"/></clipPath><g clip-path="url(#redondo)"><g class="lengua">')
for nombre, pct, color in LENGUAJES:
    p.append(f'<rect x="{x:.1f}" y="{yl+14}" width="{lw*pct/100:.1f}" height="14" fill="{color}"/>')
    x += lw * pct / 100
p.append("</g></g>")
x = 40.0
for nombre, pct, color in LENGUAJES:
    p.append(f'<circle cx="{x+6:.1f}" cy="{yl+50}" r="6" fill="{color}"/>')
    p.append(f'<text class="leyenda" x="{x+18:.1f}" y="{yl+55}">{nombre} <tspan fill="#8b86a8">{pct}%</tspan></text>')
    x += 40 + len(nombre) * 8.6 + 40
alto = yl + 80

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{alto}" viewBox="0 0 {W} {alto}" role="img" aria-label="Estadísticas de GitHub de {USUARIO}: {total} contribuciones en el último año, racha más larga de {larga} días">
  <defs>
    <linearGradient id="borde" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset=".5" stop-color="#4f46e5"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>
    <linearGradient id="fondo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1530"/><stop offset="1" stop-color="#0f0d1d"/></linearGradient>
    <linearGradient id="barra" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>
    <linearGradient id="barra2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0891b2"/><stop offset="1" stop-color="#67e8f9"/></linearGradient>
    <style>
      text {{ font-family: {F}; }}
      .tarjeta {{ fill: url(#fondo); stroke: url(#borde); stroke-width: 1.5; }}
      .ficha {{ fill: #ffffff; fill-opacity: .045; stroke: #a78bfa; stroke-opacity: .25; }}
      .titulo {{ font-size: 14px; font-weight: 800; letter-spacing: 2px; fill: #c4b5fd; }}
      .sub {{ font-size: 12.5px; fill: #8b86a8; }}
      .num {{ font-size: 27px; font-weight: 800; fill: #f5f3ff; }}
      .etq {{ font-size: 13.5px; fill: #a9a4cb; }}
      .seccion {{ font-size: 12.5px; font-weight: 800; letter-spacing: 1.8px; fill: #9d8cd6; }}
      .valor {{ font-size: 12.5px; font-weight: 700; fill: #e9e5ff; }}
      .eje {{ font-size: 12.5px; fill: #8b86a8; }}
      .leyenda {{ font-size: 14px; font-weight: 600; fill: #e9e5ff; }}
      .crece {{ transform-box: fill-box; transform-origin: bottom; animation: crecer 1.1s cubic-bezier(.2,.8,.2,1) both; }}
      .aparece {{ animation: aparecer .6s ease-out both; }}
      .lengua {{ transform-box: fill-box; transform-origin: left; animation: llenar 1.4s cubic-bezier(.2,.8,.2,1) .3s both; }}
      @keyframes crecer {{ from {{ transform: scaleY(0); }} }}
      @keyframes aparecer {{ from {{ opacity: 0; }} }}
      @keyframes llenar {{ from {{ transform: scaleX(0); }} }}
    </style>
  </defs>
  {chr(10).join('  ' + x for x in p).replace('__ALTO__', str(alto - 12))}
</svg>
"""
with open(SALIDA, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"{total} contribuciones, {activos} días activos, racha {actual}/{larga}")
