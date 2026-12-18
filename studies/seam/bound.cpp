#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <bits/stdc++.h>
using namespace std;
using I = long long;

using P = pair<int, int>;
using Z = __int128_t;
I p;
constexpr I q = 10000000000000000LL;

struct Tile {
  int x, b, c, d;
  Z n;
};
using T = vector<Tile>;
I area(int x, int y, int z) { return (2LL * x + 1) * (y + z + 1); }
Z cost(const Tile &t) { return Z(p) * area(t.x, t.b, t.c) - t.n; }
struct Group {
  int l, h;
};
T step(T &a, int k) {
  sort(a.begin(), a.end(), [](const Tile &l, const Tile &r) {
    return tie(l.b, l.c, l.d, l.x) < tie(r.b, r.c, r.d, r.x);
  });
  map<tuple<int, int, int>, Group> g;
  for (int i = 0, j; i < a.size(); i = j) {
    auto p = a[i];
    j = i + 1;
    while (j < a.size() && tie(a[j].b, a[j].c, a[j].d) == tie(p.b, p.c, p.d))
      j++;
    g[{p.b, p.c, p.d}] = {i, j};
  }
  T out;
  int x0 = INT_MAX, x1 = 0;
  for (auto &t : a) {
    x0 = min(x0, t.x);
    x1 = max(x1, t.x);
  }
  int H = x1 - x0 + 1;
  int width = 2 * k + 9;
  vector<Z> fit(H * width, 0);
  vector<int> used;
  vector<pair<tuple<int, int>, pair<Group, Group>>> joins;
  for (auto &[keys, A] : g) {
    auto [b, c, d] = keys;
    int s = b + 1, w = s + c;
    for (auto [shift, diff] : {P(0, 0), {0, 1}, {0, -1}, {1, 0}, {1, -1}}) {
      int t = s - shift;
      auto it = g.find({t, w - t, d - diff});
      if (it == g.end())
        continue;
      int h = max(s + d, t + d - diff) - 1;
      joins.push_back({{w, h}, {A, it->second}});
    }
  }
  sort(joins.begin(), joins.end(),
       [](auto &l, auto &r) { return l.first < r.first; });
  int last = -1, H0 = 0;
  auto flush = [&]() {
    for (int idx : used) {
      int b = idx / width + x0, c = b + idx % width - k - 4;
      Tile t{last, b, c, H0, fit[idx]};
      out.push_back(t);
      fit[idx] = 0;
    }
    used.clear();
  };
  for (auto &[key, which] : joins) {
    auto [w, d] = key;
    auto [A, B] = which;
    if (last != w || d != H0) {
      flush();
      last = w;
      H0 = d;
    }
    for (int i = A.l; i < A.h; i++)
      for (int j = B.l; j < B.h; j++) {
        int x = a[i].x, y = a[j].x;
        int z = y - x + k + 4;
        assert(z >= 0 && z < width);
        int idx = (x - x0) * width + z;
        if (!fit[idx])
          used.push_back(idx);
        fit[idx] = max(fit[idx], a[i].n + a[j].n);
      }
  }
  flush();
  return out;
}

T base;

constexpr Z inf = Z(1) << 114;
// A lower bound on E per surviving height-K subtree, including the entire tail.
Z run(I target, int tile, I charge, int K, int omit = -1) {
  p = target;
  T a;
  for (int j = 0; j < base.size(); j++)
    if (j != omit) {
      auto u = base[j];
      u.n = u.n * q - (j == tile ? charge : 0);
      a.push_back(u);
    }
  Z hidden = inf, best = inf;
  for (int k = 0; k <= K; k++) {
    if (k) {
      a = step(a, k);
      if (hidden < inf)
        hidden += best - Z(p) * (k + 4);
    }
    Z lo = inf;
    for (auto t : a)
      lo = min(lo, cost(t));
    int cut = (K - k) * (k + K + 1 + 12) / 2 + 32;
    int pos = 0;
    for (auto t : a) {
      Z v = cost(t);
      if (v - lo <= Z(p) * cut)
        a[pos++] = t;
      else
        hidden = min(hidden, v);
    }
    a.resize(pos);
    best = min(lo, hidden);
    assert(!a.empty());
  }
  return best - Z(p) * (K + 6);
}
int main() {
  ifstream in("values.txt");
  int x, b, c, h, n;
  while (in >> x >> b >> c >> h >> n) {
    assert(10 <= x && x <= 12 && 15 <= b + c + 1 && b + c + 1 <= 19);
    for (int z : {h - x - b, h - x - c})
      assert(-9 <= z && z <= -5);
    assert(n >= 1 && n <= 96);
    base.push_back({x, b, c, h, n});
  }
  assert(base.size() == 12);
  auto cap = [&](I goal, int k, int omit = -1) {
    Z r = run(goal, -1, 0, k, omit);
    assert(r >= 0);
    cout << "upper " << goal << "/" << q << " height " << k << " omitted ID "
         << omit + 1 << endl;
  };
  cap(2027004629997103LL, 48);
  const int heights[] = {8,8,10,8,8,8,4,8};
  for (int j = 0; j < 8; j++)
    cap(2026950000000000LL, heights[j], j);
  for (int j : {0, 3, 7})
    cap(2026600184708100LL, 48, j);
  assert(base[7].n == 96);
  base[7].n--;
  cout << "Baseline replacement, ";
  cap(2026600184708100LL, 48);
  base[7].n++;

  constexpr I U = 1000000000000000LL;
  for (int i = 0; i < 8; i++) {
    Z r = run(2027000000000000LL, i, U, 24);
    Z den = Z(U) << 24;
    const int bp[] = {316, 678, 35, 402, 964, 654, 2299, 566};
    assert(r * 10000 > bp[i] * den);
    cout << "ID " << i + 1 << " share > " << bp[i]
         << "/10000 at target 2027/10000" << endl;
  }
  cout << "All integer bounds passed." << endl;
}
