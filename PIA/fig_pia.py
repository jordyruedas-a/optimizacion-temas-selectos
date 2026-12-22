# Figuras del PIA de Temas Selectos de Optimización (paleta validada con dataviz).
import math, random, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
os.makedirs(OUT, exist_ok=True)

BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, MUTED, GRID, SURF = "#1f1f1e", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 11,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "figure.facecolor": SURF, "axes.facecolor": SURF,
    "savefig.facecolor": SURF, "lines.linewidth": 2,
})

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)

# ------------------------------------------------------------------ 1. crecimiento
n = np.arange(1, 21)
series = [("n²", n ** 2.0, BLUE), ("n³", n ** 3.0, AQUA), ("2ⁿ", 2.0 ** n, YELLOW),
          ("n!", np.array([math.factorial(int(k)) for k in n], float), ORANGE)]
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for lab, y, c in series:
    ax.plot(n, y, color=c)
    ax.text(20.4, y[-1], lab, color=INK, va="center", fontsize=11, fontweight="bold")
    ax.plot(n[-1], y[-1], "o", color=c, ms=5, mec=SURF, mew=1.5)
ax.set_yscale("log")
ax.set_xlim(1, 22.2)
ax.set_xticks([1, 5, 10, 15, 20])
ax.set_xlabel("Tamaño del problema n (por ejemplo, número de clientes)")
ax.set_ylabel("Operaciones (escala logarítmica)")
ax.annotate("20! ≈ 2.4 × 10¹⁸ órdenes posibles", xy=(20, math.factorial(20)), xytext=(8.2, 1e16),
            fontsize=10, color=INK2, arrowprops=dict(arrowstyle="->", color=MUTED, lw=1))
ax.grid(axis="x", visible=False)
save(fig, "f1_crecimiento.png")

# ------------------------------------------------------------------ datos de puntos (reparto)
rng = random.Random(7)
depot = (5.0, 5.0)
pts = [(1.2, 8.1), (2.6, 9.0), (4.1, 8.4), (7.5, 8.8), (8.9, 7.2), (9.1, 4.6),
       (8.0, 2.1), (6.2, 1.2), (3.9, 2.0), (1.6, 3.1), (2.4, 5.6), (6.6, 6.2)]

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def vecino_mas_cercano(dep, P):
    ruta, actual, libres = [dep], dep, P[:]
    while libres:
        sig = min(libres, key=lambda q: dist(actual, q))
        ruta.append(sig); libres.remove(sig); actual = sig
    ruta.append(dep)
    return ruta

def largo(r):
    return sum(dist(r[i], r[i + 1]) for i in range(len(r) - 1))

def draw_points(ax, P, dep, labels=True):
    ax.scatter([p[0] for p in P], [p[1] for p in P], s=70, color=BLUE, edgecolor=SURF, linewidth=1.5, zorder=3)
    ax.scatter([dep[0]], [dep[1]], s=170, marker="s", color=ORANGE, edgecolor=SURF, linewidth=1.5, zorder=4)
    if labels:
        for i, p in enumerate(P, 1):
            ax.text(p[0] + 0.22, p[1] + 0.22, f"C{i}", fontsize=9, color=INK2)
        ax.text(dep[0] + 0.25, dep[1] - 0.55, "Almacén", fontsize=9.5, color=INK, fontweight="bold")
    ax.set_xlim(0, 10.3); ax.set_ylim(0, 10.2); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(GRID)

def draw_route(ax, r, color=BLUE, arrows=True, lw=1.8, ls="-"):
    for i in range(len(r) - 1):
        a, b = r[i], r[i + 1]
        if arrows:
            ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, color=color, lw=lw,
                                         shrinkA=6, shrinkB=6, linestyle=ls, zorder=2))
        else:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=2)

# ------------------------------------------------------------------ 2. problema práctico (solo datos)
fig, ax = plt.subplots(figsize=(4.6, 4.4))
draw_points(ax, pts, depot)
save(fig, "f5_escenario.png")

# ------------------------------------------------------------------ 3. vecino más cercano
r_nn = vecino_mas_cercano(depot, pts)
fig, ax = plt.subplots(figsize=(4.6, 4.4))
draw_points(ax, pts, depot, labels=False)
draw_route(ax, r_nn)
for k, p in enumerate(r_nn[1:-1], 1):
    ax.text(p[0] + 0.2, p[1] + 0.22, str(k), fontsize=9.5, color=INK, fontweight="bold")
ax.text(0.3, 0.35, f"Longitud total = {largo(r_nn):.1f} km", fontsize=10, color=INK2)
save(fig, "f2_vecino.png")

# ------------------------------------------------------------------ 4. 2-opt antes / después
def two_opt(r):
    r = r[:]
    mejoro = True
    while mejoro:
        mejoro = False
        for i in range(1, len(r) - 2):
            for j in range(i + 1, len(r) - 1):
                d = dist(r[i - 1], r[j]) + dist(r[i], r[j + 1]) - dist(r[i - 1], r[i]) - dist(r[j], r[j + 1])
                if d < -1e-9:
                    r[i:j + 1] = reversed(r[i:j + 1]); mejoro = True
    return r

def cruces(r):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])
    out = []
    E = [(r[i], r[i + 1]) for i in range(len(r) - 1)]
    for i in range(len(E)):
        for j in range(i + 2, len(E)):
            if i == 0 and j == len(E) - 1:
                continue
            a, b = E[i]; c, d = E[j]
            if ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d):
                out.append((i, j))
    return out

pedidos = pts[:]
random.Random(3).shuffle(pedidos)
r_ped = [depot] + pedidos + [depot]          # orden en que llegaron los pedidos
r_opt = two_opt(r_ped)
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.9))
for ax, r, tit in [(axs[0], r_ped, "Antes: orden en que llegaron los pedidos"), (axs[1], r_opt, "Después: ruta mejorada con 2-opt")]:
    draw_points(ax, pts, depot, labels=False)
    draw_route(ax, r, arrows=False)
    bad = {k for c in cruces(r) for k in c}
    for k in bad:
        a, b = r[k], r[k + 1]
        ax.plot([a[0], b[0]], [a[1], b[1]], color=ORANGE, lw=3, zorder=2.5)
    ax.set_title(tit, fontsize=11, color=INK)
    ax.text(0.3, 0.35, f"Longitud = {largo(r):.1f} km", fontsize=10, color=INK2)
axs[0].text(0.3, 9.5, "Tramos que se cruzan", color=ORANGE, fontsize=9.5, fontweight="bold")
save(fig, "f3_2opt.png")

# ------------------------------------------------------------------ 5. óptimos locales
x = np.linspace(0, 10, 600)
f = 3 + 1.2 * np.sin(1.6 * x) + 0.9 * np.sin(0.55 * x + 1) + 0.04 * (x - 6) ** 2
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.plot(x, f, color=MUTED, lw=2)
i_loc = np.argmin(np.where(x < 3.6, f, 99)); i_glob = np.argmin(f)
ax.plot(x[i_loc], f[i_loc], "o", color=BLUE, ms=9, mec=SURF, mew=1.5, zorder=3)
ax.plot(x[i_glob], f[i_glob], "o", color=ORANGE, ms=9, mec=SURF, mew=1.5, zorder=3)
ax.text(x[i_loc], f[i_loc] - 0.45, "óptimo local\n(la búsqueda local se detiene)", ha="center", va="top", fontsize=9.5, color=INK)
ax.text(x[i_glob], f[i_glob] - 0.45, "óptimo global", ha="center", va="top", fontsize=9.5, color=INK)
xs = 0.35; i_s = np.argmin(abs(x - xs))
ax.annotate("", xy=(x[i_loc] - 0.15, f[i_loc] + 0.12), xytext=(x[i_s], f[i_s]),
            arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.8, connectionstyle="arc3,rad=0.25"))
ax.text(x[i_s] - 0.3, f[i_s] + 0.35, "inicio", fontsize=9.5, color=INK2)
ax.annotate("", xy=(x[i_glob] - 0.1, f[i_glob] + 0.35), xytext=(x[i_loc] + 0.15, f[i_loc] + 0.25),
            arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8, ls="--", connectionstyle="arc3,rad=-0.45"))
ax.text((x[i_loc] + x[i_glob]) / 2, f.max() + 0.25, "una metaheurística acepta empeorar\npor momentos y logra salir", ha="center",
        fontsize=9.5, color=INK2)
ax.set_xlabel("Soluciones posibles (ordenadas por vecindad)")
ax.set_ylabel("Costo (menor es mejor)")
ax.set_xticks([]); ax.set_ylim(f.min() - 1.4, f.max() + 1.2)
ax.grid(False)
save(fig, "f4_optimos.png")

# ------------------------------------------------------------------ 6. diagrama de flujo del recocido simulado aplicado al reparto
fig, ax = plt.subplots(figsize=(6.4, 7.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 13); ax.axis("off")

def caja(xc, yc, txt, w=6.4, h=1.0, fc="#eaf2fc", ec=BLUE, rombo=False):
    if rombo:
        ax.add_patch(plt.Polygon([(xc, yc + h / 2 + 0.25), (xc + w / 2, yc), (xc, yc - h / 2 - 0.25), (xc - w / 2, yc)],
                                 fc="#fdf0e9", ec=ORANGE, lw=1.4))
    else:
        ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.18",
                                    fc=fc, ec=ec, lw=1.4))
    ax.text(xc, yc, txt, ha="center", va="center", fontsize=10, color=INK)

def flecha(a, b, txt=None, side="right"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, color=INK2, lw=1.2))
    if txt:
        ax.text((a[0] + b[0]) / 2 + (0.15 if side == "right" else -0.15), (a[1] + b[1]) / 2, txt, fontsize=9.5,
                color=INK2, ha="left" if side == "right" else "right", va="center")

caja(5, 12.3, "Ruta inicial (vecino más cercano)\ny temperatura inicial T")
caja(5, 10.7, "Generar una ruta vecina: intercambiar\no invertir el orden de dos clientes")
caja(5, 9.1, "Calcular Δ = km(ruta vecina) − km(ruta actual)")
caja(5, 7.3, "¿Δ < 0, o se acepta\ncon probabilidad e^(−Δ/T)?", w=5.6, h=1.3, rombo=True)
caja(5, 5.4, "La ruta vecina pasa a ser la actual;\nguardar la mejor encontrada")
caja(5, 3.8, "Enfriar: T ← α·T  (por ejemplo, α = 0.95)")
caja(5, 2.2, "¿T muy baja o sin mejora\nen muchas iteraciones?", w=5.6, h=1.3, rombo=True)
caja(5, 0.5, "Entregar la mejor ruta al repartidor", fc="#e6f6ef", ec=AQUA)
flecha((5, 11.8), (5, 11.2)); flecha((5, 10.2), (5, 9.6)); flecha((5, 8.6), (5, 8.2))
flecha((5, 6.4), (5, 5.9), "sí"); flecha((5, 4.9), (5, 4.3)); flecha((5, 3.3), (5, 3.1))
flecha((5, 1.3), (5, 1.0), "sí")
# no (rechazo) -> enfriar
ax.add_patch(FancyArrowPatch((7.8, 7.3), (8.6, 7.3), arrowstyle="-", color=INK2, lw=1.2))
ax.add_patch(FancyArrowPatch((8.6, 7.3), (8.6, 3.8), arrowstyle="-", color=INK2, lw=1.2))
ax.add_patch(FancyArrowPatch((8.6, 3.8), (8.2, 3.8), arrowstyle="-|>", mutation_scale=12, color=INK2, lw=1.2))
ax.text(8.0, 7.55, "no", fontsize=9.5, color=INK2)
# no (seguir) -> generar vecino
ax.add_patch(FancyArrowPatch((2.2, 2.2), (1.2, 2.2), arrowstyle="-", color=INK2, lw=1.2))
ax.add_patch(FancyArrowPatch((1.2, 2.2), (1.2, 10.7), arrowstyle="-", color=INK2, lw=1.2))
ax.add_patch(FancyArrowPatch((1.2, 10.7), (1.8, 10.7), arrowstyle="-|>", mutation_scale=12, color=INK2, lw=1.2))
ax.text(1.75, 2.45, "no", fontsize=9.5, color=INK2)
save(fig, "f6_flujo_rs.png")

print("NN", round(largo(r_nn), 2), "ped", round(largo(r_ped),2), "2opt", round(largo(r_opt), 2), "cruces", len(cruces(r_ped)), len(cruces(r_opt)))
