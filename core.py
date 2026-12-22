# Algoritmos de optimizacion combinatoria usados en las Tareas 1-4
# Autor: Jordan Emanuel Ruedas Vazquez (2103677) - Temas Selectos de Optimizacion, FIME-UANL
import math, itertools, random, time

# ---------------------------------------------------------------- utilidades TSP
def dist_matrix(coords):
    n = len(coords)
    return [[round(math.dist(coords[i], coords[j]), 1) for j in range(n)] for i in range(n)]

def tour_len(t, D):
    return round(sum(D[t[i]][t[(i + 1) % len(t)]] for i in range(len(t))), 1)

def brute_force_tsp(D):
    n = len(D); best = None
    for p in itertools.permutations(range(1, n)):
        if p[0] > p[-1]:      # cada ciclo se cuenta una sola vez (simetrico)
            continue
        t = (0,) + p; L = tour_len(t, D)
        if best is None or L < best[0]:
            best = (L, list(t))
    return best

def held_karp(D):
    n = len(D); C = {}
    for k in range(1, n):
        C[(1 << k, k)] = (D[0][k], 0)
    for size in range(2, n):
        for sub in itertools.combinations(range(1, n), size):
            bits = 0
            for b in sub: bits |= 1 << b
            for k in sub:
                prev = bits & ~(1 << k)
                C[(bits, k)] = min((C[(prev, m)][0] + D[m][k], m) for m in sub if m != k)
    bits = (1 << n) - 2
    L, last = min((C[(bits, k)][0] + D[k][0], k) for k in range(1, n))
    path = []; cur = last
    for _ in range(n - 1):
        path.append(cur); nb = bits & ~(1 << cur); _, cur = C[(bits, cur)]; bits = nb
    path.append(0)
    t = list(reversed(path))
    return round(L, 1), t

def normalize(t):
    i = t.index(0); t = t[i:] + t[:i]
    if len(t) > 2 and t[1] > t[-1]:
        t = [t[0]] + t[1:][::-1]
    return t

# ---------------------------------------------------------------- heuristicas constructivas TSP
def nearest_neighbor(D, start=0, log=None):
    n = len(D); t = [start]; left = set(range(n)) - {start}
    while left:
        c = t[-1]; nx = min(left, key=lambda j: (D[c][j], j))
        if log is not None: log.append((c, nx, D[c][nx], sorted(left)))
        t.append(nx); left.remove(nx)
    if log is not None: log.append((t[-1], start, D[t[-1]][start], []))
    return t

def _best_position(t, k, D):
    best = None
    for i in range(len(t)):
        a, b = t[i], t[(i + 1) % len(t)]
        inc = D[a][k] + D[k][b] - D[a][b]
        if best is None or inc < best[0] - 1e-9:
            best = (round(inc, 1), i + 1, a, b)
    return best

def insertion(D, mode="nearest", start=0, log=None):
    n = len(D)
    # ciclo inicial: start y la ciudad mas cercana (o mas lejana)
    others = [j for j in range(n) if j != start]
    f = min if mode == "nearest" else max
    j0 = f(others, key=lambda j: (D[start][j], -j if mode != "nearest" else j))
    t = [start, j0]
    if log is not None: log.append(("init", [start, j0], None, None, tour_len(t, D)))
    while len(t) < n:
        cand = [k for k in range(n) if k not in t]
        dmin = {k: min(D[k][x] for x in t) for k in cand}
        if mode == "nearest":
            k = min(cand, key=lambda c: (dmin[c], c))
        else:
            k = max(cand, key=lambda c: (dmin[c], -c))
        inc, pos, a, b = _best_position(t, k, D)
        t.insert(pos, k)
        if log is not None: log.append((k, dmin[k], (a, b), inc, tour_len(t, D)))
    return t

# ---------------------------------------------------------------- busqueda local TSP
def swap_ls(t, D, log=None, best_improvement=True):
    t = t[:]; L = tour_len(t, D); it = 0
    while True:
        best = None
        for i in range(1, len(t) - 1):
            for j in range(i + 1, len(t)):
                s = t[:]; s[i], s[j] = s[j], s[i]
                Ls = tour_len(s, D)
                if Ls < L - 1e-9 and (best is None or Ls < best[0]):
                    best = (Ls, s, t[i], t[j])
                    if not best_improvement: break
            if best and not best_improvement: break
        if not best: break
        it += 1
        if log is not None: log.append((it, f"{best[2]}<->{best[3]}", round(best[0] - L, 1), best[0], best[1][:]))
        L, t = best[0], best[1]
    return t, L

def two_opt(t, D, log=None):
    t = t[:]; L = tour_len(t, D); n = len(t); it = 0
    while True:
        best = None
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1: continue
                a, b, c, d = t[i], t[i + 1], t[j], t[(j + 1) % n]
                delta = round(D[a][c] + D[b][d] - D[a][b] - D[c][d], 1)
                if delta < -1e-9 and (best is None or delta < best[0]):
                    best = (delta, i, j, (a, b), (c, d))
        if not best: break
        delta, i, j, e1, e2 = best
        t[i + 1:j + 1] = reversed(t[i + 1:j + 1]); L = tour_len(t, D); it += 1
        if log is not None: log.append((it, e1, e2, delta, L, t[:]))
    return t, L

def or_opt(t, D, log=None):
    """3-opt restringido (Or-opt): mover segmentos de 1-3 ciudades."""
    t = t[:]; L = tour_len(t, D); n = len(t); it = 0
    improved = True
    while improved:
        improved = False; best = None
        for seg in (1, 2, 3):
            for i in range(1, n - seg + 1):
                s = t[i:i + seg]; rest = t[:i] + t[i + seg:]
                for p in range(1, len(rest) + 1):
                    for sg in (s, s[::-1]):
                        cand = rest[:p] + sg + rest[p:]
                        Lc = tour_len(cand, D)
                        if Lc < L - 1e-9 and (best is None or Lc < best[0]):
                            best = (Lc, cand, s)
        if best:
            it += 1
            if log is not None: log.append((it, best[2], round(best[0] - L, 1), best[0], best[1][:]))
            L, t = best[0], best[1]; improved = True
    return t, L

# ---------------------------------------------------------------- metaheuristicas
def tabu_search(t0, D, iters=60, tenure=7, log=None, seed=0):
    """Busqueda Tabu con vecindario 2-opt, lista tabu de aristas y criterio de aspiracion."""
    n = len(t0); cur = t0[:]; Lc = tour_len(cur, D); best, Lb = cur[:], Lc
    tabu = {}; hist = [(0, Lc, Lb)]
    for it in range(1, iters + 1):
        cand = None
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1: continue
                a, b, c, d = cur[i], cur[i + 1], cur[j], cur[(j + 1) % n]
                delta = D[a][c] + D[b][d] - D[a][b] - D[c][d]
                newL = round(Lc + delta, 1)
                mv = (frozenset((a, c)), frozenset((b, d)))
                is_tabu = any(tabu.get(e, 0) >= it for e in mv)
                if is_tabu and not newL < Lb - 1e-9:   # aspiracion
                    continue
                if cand is None or newL < cand[0] - 1e-9:
                    cand = (newL, i, j, (a, b), (c, d), is_tabu)
        if cand is None: break
        newL, i, j, e1, e2, asp = cand
        cur[i + 1:j + 1] = reversed(cur[i + 1:j + 1]); Lc = tour_len(cur, D)
        tabu[frozenset(e1)] = it + tenure; tabu[frozenset(e2)] = it + tenure
        if Lc < Lb - 1e-9: best, Lb = cur[:], Lc
        hist.append((it, Lc, Lb))
        if log is not None: log.append((it, e1, e2, Lc, Lb, "asp." if asp else ""))
    return best, Lb, hist

def grasp(D, iters=30, alpha=0.3, seed=1):
    rnd = random.Random(seed); n = len(D); best = None; hist = []
    for k in range(iters):
        t = [0]; left = set(range(1, n))
        while left:
            c = t[-1]; ds = {j: D[c][j] for j in left}
            lo, hi = min(ds.values()), max(ds.values())
            rcl = [j for j in left if ds[j] <= lo + alpha * (hi - lo)]
            nx = rnd.choice(sorted(rcl)); t.append(nx); left.remove(nx)
        L0 = tour_len(t, D); t, L = two_opt(t, D)
        hist.append((k + 1, L0, L))
        if best is None or L < best[0]: best = (L, t)
    return best, hist

def multistart(D, iters=30, seed=2):
    rnd = random.Random(seed); n = len(D); best = None
    for _ in range(iters):
        t = [0] + rnd.sample(range(1, n), n - 1); t, L = two_opt(t, D)
        if best is None or L < best[0]: best = (L, t)
    return best

def aco(D, ants=15, iters=60, alpha=1.0, beta=3.0, rho=0.3, Q=100.0, seed=3):
    rnd = random.Random(seed); n = len(D)
    tau = [[1.0] * n for _ in range(n)]; best = None; hist = []
    for it in range(iters):
        tours = []
        for a in range(ants):
            t = [rnd.randrange(n)]; left = set(range(n)) - {t[0]}
            while left:
                c = t[-1]; w = [(j, (tau[c][j] ** alpha) * ((1.0 / D[c][j]) ** beta)) for j in left]
                s = sum(x for _, x in w); r = rnd.random() * s; acc = 0
                for j, x in w:
                    acc += x
                    if acc >= r: break
                t.append(j); left.remove(j)
            tours.append((tour_len(t, D), t))
        for i in range(n):
            for j in range(n): tau[i][j] *= (1 - rho)
        for L, t in tours:
            for k in range(n):
                a, b = t[k], t[(k + 1) % n]; tau[a][b] += Q / L; tau[b][a] += Q / L
        itb = min(tours)
        if best is None or itb[0] < best[0]: best = (itb[0], normalize(itb[1]))
        hist.append((it + 1, itb[0], best[0]))
    return best, hist

# ---------------------------------------------------------------- mochila 0/1
def knap_dp(v, w, C):
    n = len(v); T = [[0] * (C + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for c in range(C + 1):
            T[i][c] = T[i - 1][c]
            if w[i - 1] <= c: T[i][c] = max(T[i][c], T[i - 1][c - w[i - 1]] + v[i - 1])
    sel = []; c = C
    for i in range(n, 0, -1):
        if T[i][c] != T[i - 1][c]: sel.append(i - 1); c -= w[i - 1]
    return T[n][C], sorted(sel), T

def knap_brute(v, w, C):
    n = len(v); best = (0, [])
    for mask in range(1 << n):
        W = V = 0
        for i in range(n):
            if mask >> i & 1: W += w[i]; V += v[i]
        if W <= C and V > best[0]: best = (V, [i for i in range(n) if mask >> i & 1])
    return best

def knap_greedy(v, w, C, key, log=None):
    n = len(v)
    if key == "valor": order = sorted(range(n), key=lambda i: (-v[i], w[i]))
    elif key == "peso": order = sorted(range(n), key=lambda i: (w[i], -v[i]))
    else: order = sorted(range(n), key=lambda i: (-v[i] / w[i], w[i]))
    cap = C; sel = []; V = 0
    for i in order:
        ok = w[i] <= cap
        if ok: sel.append(i); cap -= w[i]; V += v[i]
        if log is not None: log.append((i, v[i], w[i], round(v[i] / w[i], 2), "Sí" if ok else "No", cap, V))
    return V, sorted(sel), order


# ---------------------------------------------------------------- ejecucion directa
# Permite correr "python core.py" desde cualquier carpeta (p. ej. la terminal de VS Code):
# ejecuta run_all.py, que usa estas funciones para generar logs, results.json y figuras.
if __name__ == "__main__":
    import os, runpy, sys
    aqui = os.path.dirname(os.path.abspath(__file__))
    os.chdir(aqui)
    sys.path.insert(0, aqui)
    runpy.run_path(os.path.join(aqui, "run_all.py"), run_name="__main__")
