// The shared labels restrict the possible first centers, pair codes and
// four-center codes.
namespace refinefee {
int oldest(int w, int r, int l, int p) {
  if (w & p)
    return w & p;
  if (w & l)
    return w & l;
  if (w & r)
    return w & r;
  return w;
}
I taxbonus(int z, int r, int l, int p) {
  int rest = z;
  I saving = 0;
  auto gain = [&](int subset, bool inner) {
    I a = -INF, b = -INF;
    int top = oldest(subset, r, l, p);
    for (int w = subset; w; w &= w - 1) {
      int i = __builtin_ctz(w);
      I v = (inner ? alpha : rootfee)[15 - i][mask_at(z, i / 4, i % 4)];
      a = max(a, v);
      if (top >> i & 1)
        b = max(b, v);
    }
    return a - b;
  };
  if (z & 0x660)
    saving = gain(z & 0x660, true);
  while (rest) {
    int start = rest & -rest, seen = 0;
    while (start) {
      int i = __builtin_ctz(start);
      start &= start - 1;
      seen |= 1 << i;
      for (int j = 0; j < 16; j++)
        if (((rest & ~seen) >> j & 1) &&
            max(abs(i / 4 - j / 4), abs(i % 4 - j % 4)) == 1)
          start |= 1 << j;
    }
    saving += gain(seen & 0xf99f, false);
    rest &= ~seen;
  }
  return saving;
}
I pairbonus(int z, int r, int l, int p) {
  using namespace matchcost;
  I ans = 0;
  for (int t = 0; t < 8; t++) {
    int w = frame[t][z], rr = frame[t][r], ll = frame[t][l], pp = frame[t][p];
    for (int d = 0; d < 2; d++)
      for (int j = 1; j <= 2 - d; j++) {
        int a = at(1, j), b = at(2, j + d);
        if (!(w & a) || !(w & b))
          continue;
        int u = mask_at(w, 1, j), v = mask_at(w, 2, j + d);
        I hi = cap2[d][u][v];
        if (!hi)
          continue;
        int s = 1 + bool(a & rr) + bool(a & ll);
        int code0 =
            code(d, 0, u, mask_at(rr, 1, j), mask_at(ll, 1, j), 0, s, 0, 0);
        I best = 0;
        for (int k = 0; k < (d ? 6 : 18); k++) {
          int prev = k & 1;
          int aa = s + bool(a & pp),
              bb = 1 + bool(b & rr) + bool(b & ll) + bool(b & pp);
          if (prev ? aa > bb : aa < bb)
            continue;
          int key = code0 + k;
          best =
              max(best, get(charge[d][0][u], key) + get(charge[d][1][v], key));
        }
        assert(best <= hi);
        ans += (d ? 4 : 2) * (hi - best);
      }
  }
  return ans;
}
I quadbonus(int z, int r, int l, int p) {
  using namespace quad;
  I old = cost(z);
  if (!old)
    return 0;
  vector<int> order;
  int m[4] = {}, w = 0, rank[4] = {};
  for (int i = 0; i < 4; i++) {
    int a = at(1 + i / 2, 1 + i % 2);
    if (!(z & a))
      continue;
    order.push_back(i);
    m[i] = mask_at(z, 1 + i / 2, 1 + i % 2);
    int t = 1 + bool(a & r) + bool(a & l);
    rank[i] = t + bool(a & p);
    w |= t << (2 * i);
  }
  I hi = 0;
  auto before = [&](int i, int j) { return rank[i] > rank[j]; };
  do {
    if (!is_sorted(order.begin(), order.end(), before))
      continue;
    for (int f = 0; f < 3; f++) {
      if (f == 1 && !(rank[order.front()] == 2 && rank[order.back()] == 1))
        continue;
      if (f == 2 && !(rank[order.front()] == 3 && rank[order.back()] == 2))
        continue;
      I sum = 0;
      int seen = 0;
      for (int i : order) {
        int k = normal(m[i], w, seen, f, i);
        if (!admissible.count(k)) {
          sum = 0;
          break;
        }
        sum += matchcost::get(table, k);
        seen |= 1 << i;
      }
      hi = max(hi, sum);
    }
  } while (next_permutation(order.begin(), order.end()));
  assert(hi <= old);
  return old - hi;
}
I bonus(int z, int r, int l, int p) {
  return 4 * taxbonus(z, r, l, p) + pairbonus(z, r, l, p) +
         4 * quadbonus(z, r, l, p);
}
} // namespace refinefee
