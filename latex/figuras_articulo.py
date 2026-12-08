"""Regenera los gráficos vectoriales con Python 3 y reportlab desde el cubo publicado."""
import json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor, linearlyInterpolatedColor

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

fonts = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
for family, filename in [('TNR', 'times.ttf'), ('TNR-Bold', 'timesbd.ttf')]:
    pdfmetrics.registerFont(TTFont(family, str(fonts / filename)))

ROOT = Path(__file__).resolve().parent
D = json.loads((ROOT.parent / 'dashboard/public/data.json').read_text(encoding='utf8'))
BLUE, SLATE, INK, GREY, LINE = '#203F60', '#456584', '#191919', '#444444', '#CFD9E2'
W = 520


def figure(name, height):
    global c
    c = Canvas(str(ROOT / 'figuras' / (name + '.pdf')), pagesize=(W, height), invariant=1)
    c.setTitle('Movilidad internacional | Universidad de los Andes')
    c.setAuthor('Juan David Torres Albarracín')


def txt(x, y, s, size=10, color=INK, bold=False, align='left'):
    c.setFont('TNR-Bold' if bold else 'TNR', size)
    c.setFillColor(HexColor(color))
    {'left': c.drawString, 'right': c.drawRightString, 'mid': c.drawCentredString}[align](x, y, str(s))


def line(x, y, xx, yy, color=LINE, width=.65):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x, y, xx, yy)


def rect(x, y, w, h, color):
    c.setFillColor(HexColor(color) if isinstance(color, str) else color)
    c.rect(x, y, w, h, stroke=0, fill=1)


def point(x, y, color, r=3):
    c.setFillColor(HexColor(color))
    c.circle(x, y, r, stroke=0, fill=1)


def decimal(n):
    return f'{n:.2f}'.replace('.', ',')


def miles(n):
    return f'{n:,}'.replace(',', '.')


def nombre(s):
    return s.replace(' Y ', ' y ').replace('Esc De Gobierno Alberto Lleras', 'Escuela de Gobierno')


fac = next(t for t in D['comparativo']['categoricas'] if t['var'] == 'FACULTAD')
top = sorted(fac['tabla'], key=lambda t: -t['n_part'])[:9]
figure('participacion_facultades', 220)
for x, s, a in [(0, 'Unidad académica', 'left'), (182, 'Estudiantes', 'right'),
                (202, 'Participantes', 'left'), (375, 'Tasa histórica', 'left')]:
    txt(x, 206, s, 10.5, INK, True, a)
line(0, 198, W, 198)
for i, t in enumerate(top):
    y = 181 - 20*i
    txt(0, y, nombre(t['categoria']))
    txt(182, y, miles(t['n']), align='right')
    for x, v, col, label in [(202, t['n_part']*.072, BLUE, miles(t['n_part'])),
                             (375, t['tasa_pct']*8.05, SLATE, decimal(t['tasa_pct']) + ' %')]:
        rect(x, y-1, v, 9, col)
        txt(x+v+4, y, label, 9.5, col, True)
line(0, 11, W, 11)
c.save()

figure('estrato_facultades', 190)
hm = {(t['facultad'], t['estrato']): t for t in D['heatmap_fac_estrato']}
txt(0, 175, 'Unidad académica', 10, INK, True)
for j in range(6):
    txt(162+65*j, 175, 'Estrato '+str(j+1), 9.5, INK, True, 'mid')
for i, t in enumerate(top[:8]):
    y = 151-21*i
    txt(0, y+1, nombre(t['categoria']))
    for j in range(6):
        v = hm[t['categoria'], str(j+1)]['tasa']
        col = linearlyInterpolatedColor(HexColor('#EDF5F8'), HexColor('#203F60'), 0, 16, min(16,v))
        rect(131+65*j, y-4, 63, 19, col)
        txt(162+65*j, y+2, decimal(v), 10, '#FFFFFF' if v >= 9 else INK, True, 'mid')
c.save()

figure('asociaciones_ajustadas', 130)
def eje(v):
    return 155 + (v-.8)*125
for v in [1, 1.5, 2, 2.5]:
    x = eje(v)
    line(x, 19, x, 112, GREY if v == 1 else LINE, 1 if v == 1 else .6)
    txt(x, 5, str(v).replace('.', ','), 9, GREY, align='mid')
txt(0, 118, 'Variable estandarizada', 10, INK, True)
txt(277, 118, 'Razón de momios', 10, INK, True, 'mid')
txt(517, 118, 'Estimación e IC del 95 %', 10, INK, True, 'right')
labels = {'PGA_ULTIMO':'Último PGA', 'SEMESTRE_AVANCE':'Avance académico',
          'ICFES_PUNTAJE_TOTAL':'Saber 11, puntaje global', 'EDAD':'Edad'}
for i, r in enumerate(sorted(D['comparativo']['logistica']['predictores'], key=lambda x: -x['odds_ratio'])):
    y = 98-i*23
    v, lo, hi = [r[k] for k in ['odds_ratio', 'ic95_low', 'ic95_high']]
    txt(0, y-3, labels[r['predictor']], 10.5)
    line(eje(lo), y, eje(hi), y, BLUE, 1.8)
    for value in [lo, hi]:
        line(eje(value), y-3, eje(value), y+3, BLUE, 1.25)
    point(eje(v), y, BLUE, 3.5)
    txt(517, y-3, f'{decimal(v)}   [{decimal(lo)} - {decimal(hi)}]', 10.5, INK, True, 'right')
c.save()

figure('evolucion_movilidad', 236)
eventos = D['eventos_modalidad_anio']
serie = [sum(r['n'] for r in eventos if r['anio']==year) for year in range(2010, 2027)]
tasas = [r['tasa_pct'] for r in D['historico_tasas']['nivel'] if r['categoria']=='Pregrado']
for off, title, datos, year, color, lim, marks in [
    (120, 'A    Registros de cursos de movilidad en todos los niveles', serie, 2010, BLUE, 650, [0,200,400,600]),
    (0, 'B    Primeros registros de internacionalización por cada 100 estudiantes activos de pregrado', tasas, 2012, SLATE, 3, [0,1,2,3])]:
    txt(0, off+104, title, 11, INK, True)
    dx = 465/(len(datos)-1)
    for mark in marks:
        y = off+19+mark*69/lim
        line(35, y, 508, y)
        txt(28, y-3, mark, 9, GREY, align='right')
    for i, v in enumerate(datos):
        x, y = 39+dx*i, off+19+v*69/lim
        if i:
            line(x-dx, off+19+datos[i-1]*69/lim, x, y, color, 1.7)
        point(x, y, color, 2.6)
        txt(x, y+6, decimal(v) if year==2012 else v, 9, color, True, 'mid')
        txt(x, off+4, year+i, 8.5, GREY, align='mid')
c.save()
