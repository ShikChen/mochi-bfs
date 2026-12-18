"""Exhaustive cross-check for the last-step model. Python 3.9+, no dependencies."""
from collections import deque
from itertools import combinations, product

if not __debug__:
    raise RuntimeError("Assertions must be enabled")


def neighbourhood(height, width):
    board = {(i, j) for i in range(height) for j in range(width)}
    return {p: {(p[0] + a, p[1] + b) for a, b in
                ((1, 0), (-1, 0), (0, 1), (0, -1))} & board for p in sorted(board)}


def bfs(graph, source, cells):
    d = {source: 0}
    q = deque([source])
    while q:
        p = q.popleft()
        for v in graph[p] & cells:
            if v not in d:
                q.append(v)
                d[v] = d[p] + 1
    return d


def subsets(items):
    seq = sorted(items)
    for size in range(len(seq) + 1):
        for take in combinations(seq, size):
            yield set(take)


def setup(g, source, D, h):
    # Positive labels on black sites only, without truncation.
    black = {p for p in g if (sum(p) + sum(source) + D) % 2}
    white = set(g) - black
    centres = set(h)
    r = (D - 1) // 2
    assert D >= 3 and centres <= black and all(1 <= v <= r for v in h.values())
    roots = {p for p in h if h[p] == r}
    if not roots:
        return
    if source in black:
        if roots != {source}:
            return
    elif roots != (g[source] & centres):
        return
    nearby = {f: {h[p] for p in g[f] & centres} for f in white}
    clean = {f for f in white if nearby[f] == {1} and f != source}
    empty = {f for f in white if not nearby[f] and f != source}
    choices = {}
    for p, k in h.items():
        # There is a potential step towards a target in a pruned board.
        downward = clean if k == 1 else {f for f in g[p] if nearby[f] == {k-1, k}}
        if not g[p] & downward:
            return
        if k < r:
            choices[p] = {f for f in g[p] if nearby[f] == {k, k+1}}
            if not choices[p]:
                return
    usable = {v for v in black - centres
              if source not in g[v] and g[v] & clean and g[v] & empty}
    forbidden = set()
    for p, options in choices.items():
        blockers = [sorted(g[f] & usable) for f in sorted(options)]
        assert len(blockers) <= 3 and all(len(b) <= 2 for b in blockers)
        local = {frozenset(take) for take in product(*blockers)}
        minimal = {m for m in local if not any(n < m for n in local)}
        assert all(len(m) <= (3 if h[p] == 1 else 2) for m in minimal)
        forbidden |= minimal
    return clean, empty, choices, usable, forbidden


def irredundant(h, forbidden):
    result = {z for z in forbidden if not any(w < z for w in forbidden)}
    shapes = []
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        shapes.append({(-x - y, -y + x), (-x + y, -y - x), (2 * x, 2 * y)})
    for z in result:
        if len(z) < 3:
            continue
        r, c = sum(x for x, y in z) // 3, sum(y for x, y in z) // 3
        assert h.get((r, c)) == 1
        assert {(x - r, y - c) for x, y in z} in shapes
    return result


def reconstruct(g, source, D, h, model, selected):
    clean, empty, choices, usable, forbidden = model
    assert selected <= usable
    layers = {p: 2 * k + 1 for p, k in h.items()}
    layers[source] = D
    for p in selected:
        layers[p] = 1
    feasible = all(not block <= selected for block in forbidden)
    for p, options in choices.items():
        available = [f for f in options if not g[f] & selected]
        if not available:
            assert not feasible
            return
        layers[min(available)] = 2 * h[p] + 2
    assert feasible
    for p in selected:
        layers[min(g[p] & clean)] = 2
    goals = {f for f in empty if g[f] & selected}
    for f in goals:
        layers[f] = 0
    cells = set(layers)
    assert bfs(g, source, cells) == {v: D - t for v, t in layers.items()}
    return cells, goals


def draw(height, width, source, cells):
    return "\n".join("".join("S" if (i, j) == source else "#" if (i, j) in cells else "."
                           for j in range(width)) for i in range(height))


def triple_shapes():
    # The SW face goes down. Inspect all 3x3 contexts that might look up
    # through each of the other three faces. Outside corners may be absent.
    def face(i, j):
        return {(i + x, j + y) for x, y in product(range(2), repeat=2)}

    arms = [face(-1, 0), face(0, 0), face(0, -1)]
    lower = face(-1, -1)
    positions = sorted(set().union(*arms, lower) - {(0, 0)})
    options = [range(2) if p in lower else range(3) for p in positions]
    cases = count = 0
    shapes = set()
    for digits in product(*options):
        h = dict(zip(positions, digits))
        h[0, 0] = 1
        cases += 1
        if any(max(h[p] for p in f) != 2 for f in arms):
            continue
        # Minimal blocking triples must use a private corner of each arm.
        choices = []
        for f in arms:
            free = []
            for p in f:
                if h[p] or sum(p in a for a in arms) > 1:
                    continue
                i, j = p
                usable = sum(all(h.get(u, 0) <= 1 for u in face(i-x, j-y))
                             for x, y in product(range(2), repeat=2))
                if usable >= 2:
                    free.append(p)
            choices.append(free)
        for triple in product(*choices):
            assert (h[0, 1] == 2) != (h[1, 0] == 2)
            t = set(triple)
            if h[0, 1] != 2:
                t = {(j, i) for i, j in t}
            assert {(1, 1), (0, -1)} <= t
            extra, = t - {(1, 1), (0, -1)}
            assert extra in {(-1, 0), (-1, 1)}
            count += 1
            shapes.add(extra)
    assert cases == 1944 and len(shapes) == 2
    print("local contexts", cases, "potential triples", count,
          "possible third positions", sorted(shapes))


def shortcut():
    g = neighbourhood(3, 4)
    source = (0, 0)
    h = {source: 3, (1, 1): 2, (0, 2): 1}
    model = setup(g, source, 7, h)
    assert model[3] == {(1, 3)}
    assert {f for f in model[1] if g[f] & model[3]} == {(2, 3)}
    assert reconstruct(g, source, 7, h, model, model[3]) is None
    assert not reconstruct(g, source, 7, h, model, set())[1]
    board = ["0.45", "1236", "...7"]
    cells = {(i, j) for i, j in g if board[i][j] != "."}
    d = bfs(g, source, cells)
    assert d[(2, 3)] == 5 and d[(0, 2)] == 4 and d[(1, 1)] == 2
    print("shortcut: expected 7, actual", d[(2, 3)])
    return True


def triple():
    # Map black (i,j) to original row and column with a fixed translation.
    def point(i, j):
        return i + j + 4, i - j + 4

    g = neighbourhood(12, 11)
    h = {point(*p): k for k, row in enumerate([
        [(0, 0), (1, 0)], [(0, 1), (1, -1)], [(0, 2), (2, -2)],
        [(1, 3), (3, -1)], [(2, 3), (3, 0)], [(3, 3), (3, 1)], [(3, 2)]], 1) for p in row}
    source = point(3, 2)
    model = setup(g, source, 15, h)
    sites = [point(-1, 0), point(0, -1), point(1, 1)]
    assert frozenset(sites) in model[-1]
    assert frozenset(sites) in irredundant(h, model[-1])
    print("triple", source, sites)
    for selected in subsets(sites):
        result = reconstruct(g, source, 15, h, model, selected)
        assert (result is not None) == (len(selected) < 3)
        print("selected", sorted(selected), "targets", len(result[1]) if result else "infeasible")
        if len(selected) == 2:
            assert len(result[1]) == (3 if sites[0] in selected else 2)
            print(draw(12, 11, source, result[0]))
    return True


def second_shape():
    def point(i, j):
        return i + j + 5, i - j + 10

    g = neighbourhood(18, 20)
    rows = [[(0, 0), (1, 0), (-2, 0)], [(0, 1), (1, -1), (-3, 1)],
            [(0, 2), (2, -2), (-3, 2)], [(1, 3), (3, -1), (-3, 3)],
            [(2, 3), (4, 0), (-3, 4)], [(3, 3), (4, 1), (-2, 5)],
            [(4, 2), (-1, 6)], [(5, 3), (0, 6)], [(5, 4), (1, 6)],
            [(4, 5), (2, 6)], [(3, 6)]]
    h = {point(*p): k for k, row in enumerate(rows, 1) for p in row}
    source = point(3, 6)
    model = setup(g, source, 23, h)
    sites = [point(-1, 1), point(0, -1), point(1, 1)]
    assert frozenset(sites) in model[-1]
    pair = frozenset((sites[0], sites[2]))
    assert pair in model[-1]
    assert frozenset(sites) not in irredundant(h, model[-1])
    print("redundant triple", source, sites, "smaller conflict", sorted(pair))
    for selected in subsets(sites):
        result = reconstruct(g, source, 23, h, model, selected)
        assert (result is not None) == (not pair <= selected)
        print("selected", sorted(selected), "targets", len(result[1]) if result else "infeasible")

    return True


def compare(H, W, maximum):
    g = neighbourhood(H, W)
    seen = diagrams = checks = losses = 0
    for source in g:
        direct = [0] * (maximum + 1)
        for cells in subsets(set(g) - {source}):
            seen += 1
            cnt = [0] * (maximum + 1)
            for d in bfs(g, source, cells | {source}).values():
                if d <= maximum:
                    cnt[d] += 1
            direct = [max(x, y) for x, y in zip(direct, cnt)]
        for D in range(3, maximum + 1):
            black = [p for p in g if (sum(p) + sum(source) + D) % 2]
            r = (D - 1) // 2
            options = []
            for p in black:
                if p == source:
                    options.append([r])
                elif source in g[p]:
                    options.append([0, r])
                else:
                    options.append(range(r))
            value = 0
            for digits in product(*options):
                h = {p: k for p, k in zip(black, digits) if k}
                model = setup(g, source, D, h)
                if model is None:
                    continue
                irredundant(h, model[-1])
                diagrams += 1
                candidates = model[3]
                virtual = {f for f in model[1] if g[f] & candidates}
                best = 0
                for selected in subsets(candidates):
                    result = reconstruct(g, source, D, h, model, selected)
                    if result:
                        best = max(best, len(result[1]))
                if best < len(virtual):
                    losses += 1
                    if losses == 1:
                        print("loss", H, W, source, D, sorted(h.items()),
                              sorted(candidates), sorted(virtual), best)
                value = max(value, best)
            assert value == direct[D], (H, W, D, source, value, direct[D])
            checks += 1
    print("size", H, W, "rooted boards", seen, "centre sets", diagrams,
          "comparisons", checks, "losses", losses)


if __name__ == "__main__":
    triple_shapes()
    assert shortcut()
    assert triple()
    assert second_shape()
    for height, width in [(2, 3), (2, 4), (3, 3), (3, 4)]:
        compare(height, width, height * width - 1)
    print("All exact comparisons and reconstructions passed.")
