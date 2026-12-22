import json, time, math, random, io, sys, os, tracemalloc, statistics
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch
# Trabajar siempre en la carpeta de este script (imports y archivos de salida)
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
from core import *

OUT = "fig"; os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.grid": True, "grid.alpha": .3})
NAVY, GOLD, RED, GREEN, GRAY = "#1F3864", "#C9A227", "#B22222", "#2E7D32", "#777777"
R = {}
LOGS = {1: [], 2: [], 3: [], 4: []}
def P(k, *a): LOGS[k].append(" ".join(str(x) for x in a))
lab = lambda i: chr(65 + i)
ts = lambda t: "-".join(lab(i) for i in t + [t[0]])

def plot_tour(ax, P_, t, title, color=NAVY, D=None):
    xs = [P_[i][0] for i in t + [t[0]]]; ys = [P_[i][1] for i in t + [t[0]]]
    ax.plot(xs, ys, "-", color=color, lw=1.8, zorder=1)
    ax.scatter([p[0] for p in P_], [p[1] for p in P_], s=150, color="white", edgecolor=NAVY, zorder=2, lw=1.5)
    for i, p in enumerate(P_): ax.text(p[0], p[1], lab(i), ha="center", va="center", fontsize=8, fontweight="bold", zorder=3)
    ax.scatter([P_[t[0]][0]], [P_[t[0]][1]], s=260, facecolor="none", edgecolor=RED, lw=2, zorder=4)
    ax.set_title(title, fontsize=10); ax.set_xlim(-8, 108); ax.set_ylim(-8, 108); ax.set_aspect("equal")
    ax.set_xlabel("x (km)"); ax.set_ylabel("y (km)")

def save(name):
    plt.tight_layout(); plt.savefig(f"{OUT}/{name}.png", dpi=200); plt.close()

# ============================================================ TAREA 1
P(1, ">>> python tarea1_mochila_complejidad.py")
v1 = [24, 18, 30, 15, 40, 12]; w1 = [4, 3, 7, 2, 9, 1]; C1 = 15
P(1, "Instancia mochila 0/1: n=6, C=15"); P(1, "valores =", v1); P(1, "pesos   =", w1)
t = time.perf_counter(); bf = knap_brute(v1, w1, C1); tb = time.perf_counter() - t
t = time.perf_counter(); dp = knap_dp(v1, w1, C1); td = time.perf_counter() - t
g = {k: knap_greedy(v1, w1, C1, k) for k in ("valor", "peso", "ratio")}
P(1, f"[Fuerza bruta]  2^6=64 subconjuntos  -> V*={bf[0]}  items={[lab(i) for i in bf[1]]}  t={tb*1e6:.0f} us")
P(1, f"[Prog. dinamica] tabla 7x16          -> V*={dp[0]}  items={[lab(i) for i in dp[1]]}  t={td*1e6:.0f} us")
for k, (V, sel, order) in g.items():
    P(1, f"[Greedy {k:6s}] orden={''.join(lab(i) for i in order)} -> V={V} items={[lab(i) for i in sel]} gap={100*(dp[0]-V)/dp[0]:.1f}%")
R["t1"] = {"v": v1, "w": w1, "C": C1, "bf": bf, "dp": dp[:2], "dpT": dp[2], "greedy": {k: [x[0], x[1], x[2]] for k, x in g.items()}, "tb": tb, "td": td}
# subsets enumeration table (all 64 -> feasible top 8)
subs = []
for mask in range(64):
    s = [i for i in range(6) if mask >> i & 1]; W = sum(w1[i] for i in s); V = sum(v1[i] for i in s)
    subs.append((V, W, s))
feas = sorted([x for x in subs if x[1] <= C1], key=lambda x: -x[0])
R["t1"]["nfeas"] = len(feas); R["t1"]["top"] = feas[:6]
P(1, f"Subconjuntos factibles: {len(feas)} de 64")
# experimento de escalamiento
P(1, "\nExperimento: tiempo y memoria vs n (instancias aleatorias, C = 0.4*sum(w))")
P(1, f"{'n':>3} {'t_bruta(ms)':>12} {'t_DP(ms)':>10} {'mem_DP(KB)':>11} {'V_bruta':>8} {'V_DP':>6} {'V_ratio':>8}")
rows = []
rnd = random.Random(7)
for n in range(4, 23, 2):
    v = [rnd.randint(10, 100) for _ in range(n)]; w = [rnd.randint(5, 40) for _ in range(n)]; C = int(.4 * sum(w))
    t = time.perf_counter(); b = knap_brute(v, w, C)[0]; tb_ = (time.perf_counter() - t) * 1e3
    tracemalloc.start(); t = time.perf_counter(); d = knap_dp(v, w, C)[0]; td_ = (time.perf_counter() - t) * 1e3
    mem = tracemalloc.get_traced_memory()[1] / 1024; tracemalloc.stop()
    gr = knap_greedy(v, w, C, "ratio")[0]
    rows.append((n, round(tb_, 2), round(td_, 2), round(mem, 1), b, d, gr, C))
    P(1, f"{n:>3} {tb_:>12.2f} {td_:>10.2f} {mem:>11.1f} {b:>8} {d:>6} {gr:>8}")
R["t1"]["scal"] = rows
# figura crecimiento
import numpy as np
n = np.arange(1, 21)
plt.figure(figsize=(7, 4))
for y, l, c in [(n, "n", GREEN), (n * np.log2(n), "n log n", "#4A90D9"), (n ** 2, "n²", GOLD), (n ** 3, "n³", "#E67E22"), (2.0 ** n, "2ⁿ", RED), ([math.factorial(int(k)) for k in n], "n!", "#6A1B9A")]:
    plt.plot(n, y, "-o", ms=3, label=l, color=c)
plt.yscale("log"); plt.xlabel("Tamaño de la entrada n"); plt.ylabel("Número de operaciones (escala log)")
plt.title("Crecimiento de funciones de complejidad"); plt.legend(ncol=3); save("t1_crecimiento")
# figura P NP
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.add_patch(Ellipse((0.42, 0.45), 0.72, 0.62, fc="#DCE6F2", ec=NAVY, lw=2))
ax.add_patch(Ellipse((0.30, 0.42), 0.32, 0.30, fc="#C8E6C9", ec=GREEN, lw=2))
ax.add_patch(Ellipse((0.74, 0.55), 0.46, 0.80, fc=(0.85, 0.2, 0.2, 0.18), ec=RED, lw=2))
ax.text(0.30, 0.42, "P\n(ordenamiento,\nruta más corta,\nMST)", ha="center", va="center", fontsize=9)
ax.text(0.18, 0.70, "NP", fontsize=14, fontweight="bold", color=NAVY)
ax.text(0.66, 0.42, "NP-\ncompleto\n(SAT, mochila\ndecisión, TSP\ndecisión)", ha="center", va="center", fontsize=8.5)
ax.text(0.86, 0.80, "NP-duro\n(TSP optim.,\nmochila optim.,\nparo)", ha="center", va="center", fontsize=8.5, color=RED)
ax.set_xlim(0, 1.05); ax.set_ylim(0, 1); ax.axis("off")
ax.set_title("Relación entre las clases P, NP, NP-completo y NP-duro (suponiendo P ≠ NP)", fontsize=10)
save("t1_clases")
# escalamiento
ns = [r[0] for r in rows]
plt.figure(figsize=(7, 3.8))
plt.plot(ns, [r[1] for r in rows], "-o", color=RED, label="Fuerza bruta O(2ⁿ·n)")
plt.plot(ns, [r[2] for r in rows], "-s", color=NAVY, label="Programación dinámica O(n·C)")
plt.yscale("log"); plt.xlabel("Número de objetos n"); plt.ylabel("Tiempo (ms, escala log)")
plt.title("Tiempo de ejecución medido (Python 3, mochila 0/1)"); plt.legend(); save("t1_tiempos")
# metodos clasificacion
fig, ax = plt.subplots(figsize=(7.5, 3.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5)
def box(x, y, txt, fc, w=2.2, h=.8):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.05", fc=fc, ec=NAVY))
    ax.text(x, y, txt, ha="center", va="center", fontsize=8.5)
box(5, 4.4, "Métodos de solución\nde problemas combinatorios", "#DCE6F2", 3.2)
box(2.2, 2.9, "Exactos\n(garantizan el óptimo)", "#C8E6C9", 2.6); box(7.8, 2.9, "Aproximados\n(buena solución rápida)", "#FFF3CD", 2.6)
for x, t_ in [(0.9, "Enumeración\nexhaustiva"), (2.2, "Ramificación\ny acotamiento"), (3.5, "Programación\ndinámica")]: box(x, 1.2, t_, "#E8F5E9", 1.25, .9)
for x, t_ in [(6.5, "Heurísticas\nconstructivas"), (7.8, "Búsqueda\nlocal"), (9.1, "Meta-\nheurísticas")]: box(x, 1.2, t_, "#FFF8E1", 1.25, .9)
for a, b in [((5, 4.0), (2.2, 3.3)), ((5, 4.0), (7.8, 3.3))] + [((2.2, 2.5), (x, 1.65)) for x in (0.9, 2.2, 3.5)] + [((7.8, 2.5), (x, 1.65)) for x in (6.5, 7.8, 9.1)]:
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=NAVY))
save("t1_metodos")
# TSP growth table
R["t1"]["tspgrowth"] = [(k, math.factorial(k - 1) // 2) for k in (5, 10, 15, 20, 25, 30)]

# ============================================================ TAREA 2
P(2, ">>> python tarea2_heuristicas_constructivas.py")
v2 = [56, 11, 18, 43, 26, 39, 57, 50]; w2 = [15, 16, 10, 7, 9, 3, 20, 8]; C2 = 40
P(2, "MOCHILA 0/1  n=8  C=40"); P(2, "v =", v2); P(2, "w =", w2)
K2 = {}
for k in ("valor", "peso", "ratio"):
    lg = []; V, sel, order = knap_greedy(v2, w2, C2, k, lg); K2[k] = {"V": V, "sel": sel, "order": order, "log": lg, "W": sum(w2[i] for i in sel)}
    P(2, f"  Inserción por {k:5s}: orden {' '.join(lab(i) for i in order)} -> seleccion {{{','.join(lab(i) for i in sel)}}}  V={V}  W={K2[k]['W']}")
opt2 = knap_dp(v2, w2, C2); P(2, f"  Óptimo (prog. dinámica): {{{','.join(lab(i) for i in opt2[1])}}}  V*={opt2[0]}  W={sum(w2[i] for i in opt2[1])}")
R["t2k"] = {"v": v2, "w": w2, "C": C2, "H": K2, "opt": opt2[:2]}
P2 = [(79, 32), (94, 45), (88, 94), (83, 67), (3, 59), (99, 31), (83, 6), (20, 14)]; D2 = dist_matrix(P2)
P(2, "\nTSP simétrico n=8 (distancia euclidiana, km)")
T2 = {}
lg = []; t_ = nearest_neighbor(D2, 0, lg); T2["nn"] = {"t": t_, "L": tour_len(t_, D2), "log": lg}
lg = []; t_ = insertion(D2, "nearest", 0, lg); T2["ni"] = {"t": t_, "L": tour_len(t_, D2), "log": lg}
lg = []; t_ = insertion(D2, "farthest", 0, lg); T2["fi"] = {"t": t_, "L": tour_len(t_, D2), "log": lg}
t = time.perf_counter(); o = brute_force_tsp(D2); tbf = time.perf_counter() - t
T2["opt"] = {"t": o[1], "L": o[0], "time": tbf}
for k, nm in [("nn", "Vecino más cercano"), ("ni", "Inserción cercana"), ("fi", "Inserción lejana"), ("opt", "Óptimo (fuerza bruta, 2520 rutas)")]:
    P(2, f"  {nm:34s} {ts(T2[k]['t'])}  L={T2[k]['L']:.1f}" + ("" if k == "opt" else f"  gap={100*(T2[k]['L']-o[0])/o[0]:.2f}%"))
for k in ("nn", "ni", "fi"):
    P(2, f"  -- traza {k} --")
    for row in T2[k]["log"]:
        if k == "nn": P(2, f"     {lab(row[0])} -> {lab(row[1])}   d={row[2]:5.1f}")
        elif row[0] == "init": P(2, f"     ciclo inicial {lab(row[1][0])}-{lab(row[1][1])}-{lab(row[1][0])}   L={row[4]:.1f}")
        else: P(2, f"     elige {lab(row[0])} (dist. al ciclo={row[1]:5.1f}) entre {lab(row[2][0])}-{lab(row[2][1])}  incremento={row[3]:5.1f}  L={row[4]:.1f}")
R["t2t"] = {"P": P2, "D": D2, "T": T2}
fig, axs = plt.subplots(2, 2, figsize=(8, 8))
for ax, k, nm, c in zip(axs.flat, ("nn", "ni", "fi", "opt"), ("Vecino más cercano", "Inserción cercana", "Inserción lejana", "Óptimo (fuerza bruta)"), (RED, "#E67E22", GREEN, NAVY)):
    plot_tour(ax, P2, T2[k]["t"], f"{nm}: L = {T2[k]['L']:.1f} km", c)
save("t2_tours")
# knapsack bar
plt.figure(figsize=(6.5, 3.4))
names = ["Por valor", "Por peso", "Por cociente v/w", "Óptimo (PD)"]; vals = [K2["valor"]["V"], K2["peso"]["V"], K2["ratio"]["V"], opt2[0]]
b = plt.bar(names, vals, color=[RED, "#E67E22", GREEN, NAVY])
for r_, x in zip(b, vals): plt.text(r_.get_x() + r_.get_width() / 2, x + 2, str(x), ha="center", fontweight="bold")
plt.ylim(0, 210); plt.ylabel("Valor total"); plt.title("Mochila 0/1 (C = 40): valor obtenido por cada heurística"); save("t2_mochila")
# insertion steps figure for farthest insertion
lg = T2["fi"]["log"]; tour = []
fig, axs = plt.subplots(2, 4, figsize=(11, 5.6))
cur = []
steps = []
for row in lg:
    if row[0] == "init": cur = row[1][:]
    else:
        k, dm, (a, bb), inc, L = row; i = cur.index(a); cur.insert(i + 1, k)
    steps.append(cur[:])
for ax, s, row in zip(axs.flat, steps, lg):
    ax.scatter([p[0] for p in P2], [p[1] for p in P2], s=90, color="white", edgecolor=GRAY, zorder=2)
    for i, p in enumerate(P2): ax.text(p[0], p[1], lab(i), ha="center", va="center", fontsize=7, zorder=3)
    xs = [P2[i][0] for i in s + [s[0]]]; ys = [P2[i][1] for i in s + [s[0]]]
    ax.plot(xs, ys, "-", color=GREEN, lw=1.6, zorder=1)
    if row[0] != "init": ax.scatter([P2[row[0]][0]], [P2[row[0]][1]], s=160, facecolor="none", edgecolor=RED, lw=2, zorder=4)
    ax.set_title(("Ciclo inicial" if row[0] == "init" else f"Inserta {lab(row[0])}") + f"  L={tour_len(s, D2):.1f}", fontsize=8.5)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(-5, 105); ax.set_ylim(-5, 105); ax.set_aspect("equal")
save("t2_pasos_lejana")
plt.figure(figsize=(6.5, 3.4))
names = ["Vecino más\ncercano", "Inserción\ncercana", "Inserción\nlejana", "Óptimo"]; vals = [T2[k]["L"] for k in ("nn", "ni", "fi", "opt")]
b = plt.bar(names, vals, color=[RED, "#E67E22", GREEN, NAVY])
for r_, x in zip(b, vals): plt.text(r_.get_x() + r_.get_width() / 2, x + 4, f"{x:.1f}", ha="center", fontweight="bold")
plt.ylim(0, 400); plt.ylabel("Longitud del recorrido (km)"); plt.title("TSP (n = 8): longitud obtenida por cada heurística"); save("t2_tsp_bar")

# ============================================================ TAREA 3
P(3, ">>> python tarea3_busqueda_local_tsp.py")
P3 = [(5, 79), (74, 72), (12, 3), (3, 34), (25, 52), (29, 38), (86, 85), (39, 48), (7, 40), (37, 68)]; D3 = dist_matrix(P3)
t0 = nearest_neighbor(D3); L0 = tour_len(t0, D3)
P(3, f"Solución inicial (vecino más cercano desde A): {ts(t0)}  L0={L0}")
S = {}
lg = []; t = time.perf_counter(); s_, Ls = swap_ls(t0, D3, lg); S["swap"] = {"t": s_, "L": Ls, "log": lg, "time": time.perf_counter() - t}
lg = []; t = time.perf_counter(); s_, L2 = two_opt(t0, D3, lg); S["2opt"] = {"t": s_, "L": L2, "log": lg, "time": time.perf_counter() - t}
lg = []; t = time.perf_counter(); s_, L3 = or_opt(S["2opt"]["t"], D3, lg); S["oropt"] = {"t": s_, "L": L3, "log": lg, "time": time.perf_counter() - t}
lg = []; s_, Lx = two_opt(S["swap"]["t"], D3, lg); S["swap2opt"] = {"t": s_, "L": Lx}
t = time.perf_counter(); hk = held_karp(D3); S["opt"] = {"t": hk[1], "L": hk[0], "time": time.perf_counter() - t}
for k, nm in [("swap", "Intercambio (swap), mejor mejora"), ("2opt", "2-opt, mejor mejora"), ("oropt", "2-opt + Or-opt (3-opt restringido)"), ("opt", "Óptimo (Held-Karp)")]:
    P(3, f"  {nm:38s} L={S[k]['L']:.1f}  iter={len(S[k].get('log', []))}  t={S[k]['time']*1e3:.2f} ms  {ts(normalize(S[k]['t']))}")
for k in ("swap", "2opt", "oropt"):
    P(3, f"  -- traza {k} --")
    for row in S[k]["log"]:
        if k == "swap": P(3, f"     it {row[0]}: intercambia {lab(int(row[1].split('<->')[0]))}<->{lab(int(row[1].split('<->')[1]))}  delta={row[2]:6.1f}  L={row[3]:.1f}")
        elif k == "2opt": P(3, f"     it {row[0]}: quita {lab(row[1][0])}{lab(row[1][1])} y {lab(row[2][0])}{lab(row[2][1])}, agrega {lab(row[1][0])}{lab(row[2][0])} y {lab(row[1][1])}{lab(row[2][1])}  delta={row[3]:6.1f}  L={row[4]:.1f}")
        else: P(3, f"     it {row[0]}: reubica segmento {''.join(lab(x) for x in row[1])}  delta={row[2]:6.1f}  L={row[3]:.1f}")
# neighborhood sizes
n3 = len(P3); P(3, f"Tamaño de vecindarios n={n3}: swap={(n3-1)*(n3-2)//2}  2-opt={n3*(n3-3)//2}")
R["t3"] = {"P": P3, "D": D3, "t0": t0, "L0": L0, "S": S}
fig, axs = plt.subplots(2, 2, figsize=(8, 8))
for ax, (t_, nm, c) in zip(axs.flat, [(t0, f"Inicial (vecino más cercano): L = {L0:.1f}", RED), (S["swap"]["t"], f"Búsqueda local swap: L = {Ls:.1f}", "#E67E22"), (S["2opt"]["t"], f"Búsqueda local 2-opt: L = {L2:.1f}", GREEN), (S["oropt"]["t"], f"2-opt + Or-opt (= óptimo): L = {L3:.1f}", NAVY)]):
    plot_tour(ax, P3, t_, nm, c)
save("t3_tours")
plt.figure(figsize=(6.8, 3.6))
for k, nm, c, m in [("swap", "Intercambio", "#E67E22", "o"), ("2opt", "2-opt", GREEN, "s")]:
    ys = [L0] + [r[3] if k == "swap" else r[4] for r in S[k]["log"]]
    plt.plot(range(len(ys)), ys, "-" + m, color=c, label=nm)
plt.axhline(S["opt"]["L"], ls="--", color=NAVY, label=f"Óptimo = {S['opt']['L']:.1f}")
plt.xlabel("Iteración (movimiento aplicado)"); plt.ylabel("Longitud del recorrido (km)"); plt.title("Convergencia de la búsqueda local desde la misma solución inicial"); plt.legend(); save("t3_convergencia")
# 2-opt schematic
fig, axs = plt.subplots(1, 2, figsize=(8, 3.2))
pts = {"a": (0, 1), "b": (2, 1), "c": (0, 0), "d": (2, 0)}
for ax, edges, ttl in [(axs[0], [("a", "b", RED), ("c", "d", RED)], "Antes: aristas (a,b) y (c,d)"), (axs[1], [("a", "c", GREEN), ("b", "d", GREEN)], "Después: aristas (a,c) y (b,d)")]:
    for u, v, c in edges: ax.plot([pts[u][0], pts[v][0]], [pts[u][1], pts[v][1]], color=c, lw=2.5)
    ax.plot([-0.8, 0], [1.4, 1], "--", color=GRAY); ax.plot([-0.8, 0], [-0.4, 0], "--", color=GRAY)
    ax.plot([2, 2.8], [1, 1.4], "--", color=GRAY); ax.plot([2, 2.8], [0, -0.4], "--", color=GRAY)
    for k_, p in pts.items():
        ax.scatter(*p, s=300, color="white", edgecolor=NAVY, zorder=3); ax.text(p[0], p[1], k_, ha="center", va="center", zorder=4, fontweight="bold")
    ax.set_title(ttl, fontsize=10); ax.axis("off"); ax.set_xlim(-1, 3); ax.set_ylim(-.6, 1.6)
save("t3_2opt_esquema")
# 2-opt step panels
lg = S["2opt"]["log"]; fig, axs = plt.subplots(1, len(lg) + 1, figsize=(3 * (len(lg) + 1), 3.3))
cur = t0
for idx, ax in enumerate(axs):
    tt = t0 if idx == 0 else lg[idx - 1][5]
    xs = [P3[i][0] for i in tt + [tt[0]]]; ys = [P3[i][1] for i in tt + [tt[0]]]
    ax.plot(xs, ys, "-", color=GREEN if idx else RED, lw=1.5)
    ax.scatter([p[0] for p in P3], [p[1] for p in P3], s=90, color="white", edgecolor=NAVY, zorder=2)
    for i, p in enumerate(P3): ax.text(p[0], p[1], lab(i), ha="center", va="center", fontsize=7, zorder=3)
    if idx:
        e1, e2 = lg[idx - 1][1], lg[idx - 1][2]
        for (u, v) in (e1, e2): ax.plot([P3[u][0], P3[v][0]], [P3[u][1], P3[v][1]], ":", color=RED, lw=2)
        ax.set_title(f"Iter. {idx}: quita {lab(e1[0])}{lab(e1[1])}, {lab(e2[0])}{lab(e2[1])}\nL = {lg[idx-1][4]:.1f}", fontsize=8.5)
    else: ax.set_title(f"Inicial\nL = {L0:.1f}", fontsize=8.5)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
save("t3_pasos_2opt")

# ============================================================ TAREA 4
P(4, ">>> python tarea4_busqueda_tabu_tsp.py")
P4 = [(18, 58), (58, 98), (22, 90), (50, 93), (44, 55), (64, 14), (68, 15), (10, 94), (58, 33), (6, 84), (82, 26), (42, 29), (39, 98), (26, 22), (18, 24)]
D4 = dist_matrix(P4); t0 = nearest_neighbor(D4); L0 = tour_len(t0, D4)
P(4, f"TSP n=15  |  Solución inicial (vecino más cercano): {ts(t0)}  L0={L0}")
t = time.perf_counter(); lsT, lsL = two_opt(t0, D4); tls = time.perf_counter() - t
P(4, f"Búsqueda local 2-opt (sin memoria) se estanca en óptimo local: L={lsL}")
lg = []; t = time.perf_counter(); bt, bL, hist = tabu_search(t0, D4, iters=60, tenure=7, log=lg); ttabu = time.perf_counter() - t
P(4, f"Búsqueda Tabú (vecindario 2-opt, tenencia=7, 60 iter.): L*={bL}  t={ttabu*1e3:.1f} ms")
P(4, f"   Mejor ruta: {ts(normalize(bt))}")
P(4, " it | arista quitada 1 | arista quitada 2 | L actual | L mejor | nota")
for it, e1, e2, Lc, Lb_, nt in lg[:25]:
    P(4, f" {it:>2} | {lab(e1[0])}-{lab(e1[1]):<14} | {lab(e2[0])}-{lab(e2[1]):<14} | {Lc:>8.1f} | {Lb_:>7.1f} | {nt}")
t = time.perf_counter(); hk = held_karp(D4); thk = time.perf_counter() - t
P(4, f"Óptimo exacto (Held-Karp O(n²2ⁿ)): L={hk[0]}  t={thk:.2f} s  -> gap tabú = {100*(bL-hk[0])/hk[0]:.2f}%")
# comparacion 10 corridas
P(4, "\nComparación (10 corridas con semillas distintas):")
comp = {}
def timed(f):
    t = time.perf_counter(); r = f(); return r, time.perf_counter() - t
for nm, fn in [("Multiarranque + 2-opt", lambda s: multistart(D4, 30, s)[0]),
               ("GRASP (α=0.3) + 2-opt", lambda s: grasp(D4, 30, .3, s)[0][0]),
               ("Búsqueda Tabú", lambda s: tabu_search(normalize([0] + random.Random(s).sample(range(1, 15), 14)), D4, 60, 7)[1]),
               ("Colonia de hormigas (ACO)", lambda s: aco(D4, 15, 60, seed=s)[0][0])]:
    res = []; tms = []
    for s in range(10):
        r_, dt = timed(lambda: fn(s)); res.append(r_); tms.append(dt)
    comp[nm] = {"vals": res, "best": min(res), "mean": round(statistics.mean(res), 1), "worst": max(res), "sd": round(statistics.pstdev(res), 2),
                "t": round(statistics.mean(tms) * 1e3, 1), "hits": sum(abs(x - hk[0]) < .05 for x in res)}
    P(4, f"  {nm:28s} mejor={min(res):6.1f}  prom={comp[nm]['mean']:6.1f}  peor={max(res):6.1f}  aciertos óptimo={comp[nm]['hits']}/10  t̄={comp[nm]['t']} ms")

# ---- comparacion en instancia mayor n=40
r40 = random.Random(2026); P40 = [(r40.randint(0, 100), r40.randint(0, 100)) for _ in range(40)]; D40 = dist_matrix(P40)
nn40 = nearest_neighbor(D40); Lnn40 = tour_len(nn40, D40)
P(4, ""); P(4, f"Instancia mayor n=40 (sin óptimo exacto: Held-Karp requeriría ~40²·2⁴⁰ operaciones). Vecino más cercano: L={Lnn40}")
comp40 = {}
for nm, fn in [("Multiarranque + 2-opt", lambda s: multistart(D40, 20, s)[0]),
               ("GRASP (α=0.3) + 2-opt", lambda s: grasp(D40, 20, .3, s)[0][0]),
               ("Búsqueda Tabú", lambda s: tabu_search(normalize([0] + random.Random(s).sample(range(1, 40), 39)), D40, 150, 10)[1]),
               ("Colonia de hormigas (ACO)", lambda s: aco(D40, 20, 80, seed=s)[0][0])]:
    res = []; tms = []
    for s in range(10):
        r_, dt = timed(lambda: fn(s)); res.append(r_); tms.append(dt)
    comp40[nm] = {"vals": res, "best": min(res), "mean": round(statistics.mean(res), 1), "worst": max(res), "sd": round(statistics.pstdev(res), 2), "t": round(statistics.mean(tms) * 1e3, 1)}
bk = min(c["best"] for c in comp40.values())
for nm, c in comp40.items():
    c["gap"] = round(100 * (c["mean"] - bk) / bk, 2)
    P(4, f"  {nm:28s} mejor={c['best']:6.1f}  prom={c['mean']:6.1f}  peor={c['worst']:6.1f}  desv={c['sd']:5.2f}  gap prom vs mejor conocida={c['gap']}%  t̄={c['t']} ms")
gr, ghist = grasp(D4, 30, .3, 1); ab, ahist = aco(D4, 15, 60, seed=3)
R["t4"] = {"P": P4, "D": D4, "t0": t0, "L0": L0, "ls": [lsT, lsL, tls], "tabu": [bt, bL, ttabu], "log": [(a, list(b), list(c), d, e, f) for a, b, c, d, e, f in lg], "hist": hist,
           "opt": [hk[0], hk[1], thk], "comp": comp, "comp40": comp40, "bk40": bk, "Lnn40": Lnn40, "ghist": ghist, "ahist": ahist}
plt.figure(figsize=(7, 3.8))
plt.plot([h[0] for h in hist], [h[1] for h in hist], "-", color="#E67E22", lw=1.4, label="Solución actual (puede empeorar)")
plt.plot([h[0] for h in hist], [h[2] for h in hist], "-", color=NAVY, lw=2.2, label="Mejor solución encontrada")
plt.axhline(lsL, ls=":", color=RED, label=f"Óptimo local 2-opt = {lsL:.1f}")
plt.axhline(hk[0], ls="--", color=GREEN, label=f"Óptimo global = {hk[0]:.1f}")
plt.xlabel("Iteración"); plt.ylabel("Longitud (km)"); plt.title("Evolución de la Búsqueda Tabú (TSP, n = 15)"); plt.legend(fontsize=8); save("t4_tabu_conv")
fig, axs = plt.subplots(1, 3, figsize=(12, 4.3))
plot_tour(axs[0], P4, t0, f"Inicial (vecino más cercano)\nL = {L0:.1f}", RED)
plot_tour(axs[1], P4, lsT, f"Óptimo local 2-opt\nL = {lsL:.1f}", "#E67E22")
plot_tour(axs[2], P4, bt, f"Búsqueda Tabú (= óptimo)\nL = {bL:.1f}", NAVY)
save("t4_tours")
plt.figure(figsize=(7, 3.8))
names = list(comp)
plt.boxplot([comp40[k]["vals"] for k in names], tick_labels=[k.replace(" + ", "\n+ ").replace(" (", "\n(") for k in names], patch_artist=True,
            boxprops=dict(facecolor="#DCE6F2", color=NAVY), medianprops=dict(color=RED, lw=2))
plt.axhline(bk, ls="--", color=GREEN, label=f"Mejor conocida = {bk:.1f}")
plt.ylabel("Longitud (km)"); plt.title("TSP n = 40: distribución de resultados en 10 corridas por método"); plt.legend(); plt.xticks(fontsize=8); save("t4_boxplot")
plt.figure(figsize=(7, 3.6))
plt.plot([h[0] for h in ahist], [h[1] for h in ahist], color="#E67E22", lw=1.2, label="Mejor hormiga de la iteración")
plt.plot([h[0] for h in ahist], [h[2] for h in ahist], color=NAVY, lw=2.2, label="Mejor global")
plt.axhline(hk[0], ls="--", color=GREEN, label=f"Óptimo = {hk[0]:.1f}")
plt.xlabel("Iteración"); plt.ylabel("Longitud (km)"); plt.title("Convergencia de ACO (15 hormigas, ρ = 0.3, β = 3)"); plt.legend(fontsize=8); save("t4_aco")

json.dump(R, open("results.json", "w", encoding="utf8"), ensure_ascii=False, default=lambda o: list(o) if isinstance(o, (set, frozenset, tuple)) else str(o), indent=1)
for k, L in LOGS.items(): open(f"log{k}.txt", "w", encoding="utf8").write("\n".join(L))
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # consola Windows (cp1252) no soporta todos los simbolos
except AttributeError: pass
for k, L in LOGS.items(): print("\n".join(L) + "\n")
print(f"ok -> logs, results.json y figuras en: {os.getcwd()}")
