"""Ficha «Ahora mismo» (SVG animado): textos de ahora.json y actividad reciente del gráfico público de contribuciones.

Uso: python ahora.py <usuario> <ahora.json> <salida.svg>
"""
import json, re, sys, textwrap, urllib.request
from datetime import date, timedelta
from html import escape

USUARIO, DATOS, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
F = "'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
datos = json.load(open(DATOS, encoding="utf-8"))

pet = urllib.request.Request(f"https://github.com/users/{USUARIO}/contributions", headers={"User-Agent": "ahora-perfil"})
html = urllib.request.urlopen(pet, timeout=30).read().decode("utf-8")
fechas = {v: k for k, v in re.findall(r'data-date="(\d{4}-\d{2}-\d{2})" id="([^"]+)"', html)}
dias = {}
for ide, texto in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
    if ide in fechas:
        m = re.match(r"(\d+) contribution", texto)
        dias[date.fromisoformat(fechas[ide])] = int(m.group(1)) if m else 0
hoy = max(dias)
semana = sum(v for d, v in dias.items() if d > hoy - timedelta(days=7))
activos = [d for d, v in dias.items() if v]
if activos:
    n = (hoy - max(activos)).days
    ultima = "hoy" if n == 0 else "ayer" if n == 1 else f"hace {n} días"
else:
    ultima = "sin actividad reciente"

W, H = 880, 236
items = [("📚", "#a78bfa", "APRENDIENDO", datos["aprendiendo"]), ("🛠️", "#22d3ee", "PROYECTO", datos["proyecto"]),
         ("🎯", "#34d399", "OBJETIVO", datos["objetivo"])]
p = []
col = (W - 80 - 2 * 16) / 3
for i, (e, c, etq, txt) in enumerate(items):
    x, y = 40 + i * (col + 16), 74
    p.append(f'<g class="entra" style="animation-delay:{.15 + i * .15:.2f}s">')
    p.append(f'<rect x="{x:.1f}" y="{y}" width="{col:.1f}" height="96" rx="14" class="ficha" style="stroke:{c}"/>')
    p.append(f'<rect x="{x+16:.1f}" y="{y+16}" width="40" height="40" rx="11" fill="{c}" fill-opacity=".18"/>')
    p.append(f'<text x="{x+36:.1f}" y="{y+43}" text-anchor="middle" style="font-size:20px">{e}</text>')
    p.append(f'<text x="{x+70:.1f}" y="{y+30}" class="etq" style="fill:{c}">{etq}</text>')
    for j, linea in enumerate(textwrap.wrap(txt, 26)[:2]):
        p.append(f'<text x="{x+70:.1f}" y="{y+52+j*20}" class="val">{escape(linea)}</text>')
    p.append("</g>")
pie = f"⚡ Esta semana: {semana} {'contribución' if semana == 1 else 'contribuciones'}  |  🕒 Última actividad en GitHub: {ultima}"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ahora mismo. Aprendiendo: {escape(datos['aprendiendo'])}. Proyecto: {escape(datos['proyecto'])}. Objetivo: {escape(datos['objetivo'])}. Esta semana: {semana} contribuciones; última actividad: {ultima}.">
  <defs>
    <linearGradient id="borde" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset=".5" stop-color="#4f46e5"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>
    <linearGradient id="fondo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1530"/><stop offset="1" stop-color="#0f0d1d"/></linearGradient>
    <linearGradient id="barrido" gradientUnits="userSpaceOnUse" x1="-300" y1="0" x2="0" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0 0;0 0;1200 0" keyTimes="0;.6;1" dur="7s" repeatCount="indefinite"/></linearGradient>
    <style>
      text {{ font-family: {F}; }}
      .titulo {{ font-size: 14px; font-weight: 800; letter-spacing: 2px; fill: #c4b5fd; }}
      .sub {{ font-size: 12.5px; fill: #8b86a8; }}
      .ficha {{ fill: #fff; fill-opacity: .045; stroke-opacity: .35; }}
      .etq {{ font-size: 11.5px; font-weight: 800; letter-spacing: 1.6px; }}
      .val {{ font-size: 15px; font-weight: 700; fill: #f5f3ff; }}
      .pie {{ font-size: 13.5px; fill: #c3bfe0; font-weight: 600; }}
      .entra {{ animation: entrar .7s cubic-bezier(.2,.8,.2,1) both; }}
      @keyframes entrar {{ from {{ opacity: 0; transform: translateY(10px); }} }}
    </style>
  </defs>
  <rect x="6" y="6" width="{W-12}" height="{H-12}" rx="20" fill="url(#fondo)" stroke="url(#borde)" stroke-width="1.5"/>
  <rect x="6" y="6" width="{W-12}" height="{H-12}" rx="20" fill="url(#barrido)"/>
  <circle cx="46" cy="42" r="5" fill="#f43f5e"/>
  <circle cx="46" cy="42" r="5" fill="none" stroke="#f43f5e" stroke-width="2">
    <animate attributeName="r" values="5;13" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="1.6s" repeatCount="indefinite"/></circle>
  <text class="titulo" x="62" y="47">AHORA MISMO</text>
  <text class="sub" x="{W-40}" y="47" text-anchor="end">Actualizado el {hoy.day} {MESES[hoy.month-1]} {hoy.year}</text>
  {chr(10).join('  ' + x for x in p)}
  <line x1="40" y1="190" x2="{W-40}" y2="190" stroke="#2e2850"/>
  <text class="pie entra" style="animation-delay:.6s" x="{W/2}" y="214" text-anchor="middle">{pie}</text>
</svg>
'''
with open(SALIDA, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"semana {semana}, última {ultima}")
