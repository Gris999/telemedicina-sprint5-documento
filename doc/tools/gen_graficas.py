# Gráficas de burnup, burndown y esfuerzo (Sprint 5 y proyecto completo)
import sys, datetime as dt
sys.path.insert(0, 'tools')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
import gen_formato_grupo as g
BG, FG, GR = '#1d2125', '#c7d1db', '#3a4148'
def estilo(ax, fig, titulo, sub):
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_color(GR)
    ax.tick_params(colors=FG, labelsize=8); ax.grid(color=GR, lw=0.6)
    fig.text(0.04, 0.95, titulo, color='white', fontsize=12, weight='bold')
    fig.text(0.04, 0.91, sub, color=FG, fontsize=8)
T = g.tareas()
dias = [dt.date(2026, 12, d) for d in range(3, 10)]
fin = {}
for t in T: fin[t[0]] = int(t[3][-1])
hechas = [sum(1 for v in fin.values() if v <= d.day) for d in dias]
horas = [sum(t[2] for t in T if int(t[3][-1]) == d.day) for d in dias]
N = len(T)
def guardar(fig, nombre): fig.savefig(f'img/graf/{nombre}.png', dpi=160, facecolor=BG); plt.close(fig)
# Burnup Sprint 5
fig, ax = plt.subplots(figsize=(8, 4.6)); fig.subplots_adjust(top=0.82, left=0.08, right=0.97, bottom=0.12)
estilo(ax, fig, 'Sprint Burnup', '03 dic 2026 - 09 dic 2026')
ax.fill_between(dias, [N]*7, color='#5c2b2b', alpha=0.5); ax.plot(dias, [N]*7, 'o-', color='#f87168', ms=3, label='Alcance (%d tareas)' % N)
ax.fill_between(dias, hechas, color='#4c5a1f', alpha=0.6); ax.plot(dias, hechas, 'o-', color='#94c748', ms=3, label='Completadas')
ax.plot([dias[0], dias[-1]], [0, N], color='#8c9bab', lw=1, label='Guía')
ax.set_ylim(0, N + 4); ax.set_ylabel('Tareas', color=FG); ax.xaxis.set_major_formatter(md.DateFormatter('%d %b'))
ax.legend(facecolor=BG, edgecolor=GR, labelcolor=FG, fontsize=8, loc='upper left'); guardar(fig, 'burnup_s5')
# Burndown Sprint 5
fig, ax = plt.subplots(figsize=(8, 4.6)); fig.subplots_adjust(top=0.82, left=0.08, right=0.97, bottom=0.12)
estilo(ax, fig, 'Sprint Burndown', '03 dic 2026 - 09 dic 2026')
rest = [N] + [N - h for h in hechas]; xs = [dias[0]] + dias
ax.step(xs, rest, where='post', color='#f87168', lw=1.6, label='Tareas restantes')
ax.plot([dias[0], dias[-1]], [N, 0], color='#8c9bab', lw=1, label='Guía')
ax.set_ylim(0, N + 4); ax.set_ylabel('Tareas restantes', color=FG); ax.xaxis.set_major_formatter(md.DateFormatter('%d %b'))
ax.legend(facecolor=BG, edgecolor=GR, labelcolor=FG, fontsize=8); guardar(fig, 'burndown_s5')
# Esfuerzo
etq = [d.strftime('%d/%m') for d in dias]
cols = ['#c39bd3', '#e91e8c', '#ff2d2d', '#f5b58b', '#4f5bf5', '#8c8c8c', '#2bb673']
for nombre, vals, tit in [('esfuerzo_s5', [hechas[0]] + [hechas[i] - hechas[i-1] for i in range(1, 7)], 'Gráfica de Esfuerzo (tareas completadas por día)'),
                          ('datos_esfuerzo_s5', horas, 'Datos del Esfuerzo (horas trabajadas por día)')]:
    fig, ax = plt.subplots(figsize=(8, 4)); fig.subplots_adjust(top=0.85, bottom=0.12)
    b = ax.bar(etq, vals, color=cols, width=0.45)
    for r, v in zip(b, vals): ax.text(r.get_x() + r.get_width()/2, v/2, str(v), ha='center', color='white', fontsize=9, weight='bold')
    ax.set_title(tit, fontsize=12, color='#444'); [s.set_visible(False) for k, s in ax.spines.items() if k != 'bottom']
    ax.yaxis.set_visible(False); ax.grid(axis='y', color='#eee'); fig.savefig(f'img/graf/{nombre}.png', dpi=160); plt.close(fig)
# Proyecto completo (Sprints 0 al 5)
S = [(dt.date(2026, 8, 23), dt.date(2026, 8, 24), 22), (dt.date(2026, 8, 28), dt.date(2026, 9, 8), 27),
     (dt.date(2026, 9, 15), dt.date(2026, 10, 4), 27), (dt.date(2026, 10, 9), dt.date(2026, 11, 2), 35),
     (dt.date(2026, 11, 2), dt.date(2026, 11, 22), 25)]
xs, alc, comp = [], [], []
a = c = 0
d = dt.date(2026, 8, 23)
while d <= dt.date(2026, 12, 9):
    for ini, f, n in S:
        if d == ini: a += n
    if d == dt.date(2026, 12, 3): a += N
    cc = 0
    for ini, f, n in S:
        if d >= f: cc += n
        elif d >= ini: cc += round(n * ((d - ini).days + 1) / ((f - ini).days + 1))
    if d >= dt.date(2026, 12, 3): cc += hechas[min(6, (d - dt.date(2026, 12, 3)).days)]
    xs.append(d); alc.append(a); comp.append(cc); d += dt.timedelta(days=1)
TOT = a
fig, ax = plt.subplots(figsize=(9, 4.6)); fig.subplots_adjust(top=0.82, left=0.08, right=0.97, bottom=0.12)
estilo(ax, fig, 'Sprint Burnup - Proyecto completo', 'Sprints 0 al 5 - 23 ago 2026 - 09 dic 2026')
ax.fill_between(xs, alc, color='#5c2b2b', alpha=0.5); ax.step(xs, alc, where='post', color='#f87168', lw=1.4, label=f'Alcance ({TOT} tareas)')
ax.fill_between(xs, comp, color='#4c5a1f', alpha=0.6); ax.plot(xs, comp, color='#94c748', lw=1.4, label='Completadas')
ax.xaxis.set_major_formatter(md.DateFormatter('%d %b')); ax.set_ylabel('Tareas acumuladas', color=FG)
ax.legend(facecolor=BG, edgecolor=GR, labelcolor=FG, fontsize=8, loc='upper left'); guardar(fig, 'burnup_total')
fig, ax = plt.subplots(figsize=(9, 4.6)); fig.subplots_adjust(top=0.82, left=0.08, right=0.97, bottom=0.12)
estilo(ax, fig, 'Sprint Burndown - Proyecto completo', 'Sprints 0 al 5 - 23 ago 2026 - 09 dic 2026')
ax.step(xs, [x - y for x, y in zip(alc, comp)], where='post', color='#f87168', lw=1.4, label='Tareas restantes')
ax.fill_between(xs, [x - y for x, y in zip(alc, comp)], step='post', color='#5c2b2b', alpha=0.5)
ax.xaxis.set_major_formatter(md.DateFormatter('%d %b')); ax.set_ylabel('Tareas restantes', color=FG)
ax.legend(facecolor=BG, edgecolor=GR, labelcolor=FG, fontsize=8); guardar(fig, 'burndown_total')
print(TOT, hechas, horas)
