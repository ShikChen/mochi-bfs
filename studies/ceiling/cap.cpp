#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include <bits/stdc++.h>
using namespace std;
using I = long long;

using P = pair<int, int>;
using Z = __int128_t;
constexpr I p = 202660018470810LL, q = 1000000000000000LL;
constexpr int KMAX = 48;
struct Tile {
  int x, b, c, d;
  I n;
};
using T = vector<Tile>;
T base = {{10, 7, 8, 11, 68}, {10, 8, 8, 11, 72}, {10, 8, 9, 12, 76},
          {11, 7, 9, 12, 79}, {11, 8, 8, 12, 79}, {11, 8, 9, 12, 84},
          {11, 9, 9, 12, 88}, {12, 8, 9, 13, 91}, {12, 9, 9, 13, 96}};
I area(int x, int y, int z) { return (2LL * x + 1) * (y + z + 1); }
Z cost(const Tile &t) { return Z(p) * area(t.x, t.b, t.c) - Z(q) * t.n; }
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
  int width = 2 * k + 5;
  vector<I> fit(H * width, 0);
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
      int b = idx / width + x0, c = b + idx % width - k - 2;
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
        int z = y - x + k + 2;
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

// Height k+1 uses all compatible pairs of retained shapes of height k.
// Every omitted shape has cost at least p*cut[k], see README.md.
int main() {
  ifstream cin("seeds.txt");
  assert(cin.good());
  for (auto t : base) {
    Tile u;
    cin >> u.x >> u.b >> u.c >> u.d >> u.n;
    assert(cin && tie(t.x, t.b, t.c, t.d, t.n) == tie(u.x, u.b, u.c, u.d, u.n));
  }
  int dummy;
  assert(!(cin >> dummy));
  T a = base;
  for (int k = 0; k <= KMAX; k++) {
    if (k)
      a = step(a, k);
    int cut = KMAX + 4 + (KMAX - k) * (k + KMAX + 1 + 8) / 2;
    Z low = Z(p) * cut;
    size_t pos = 0, orig = a.size();
    for (auto t : a) {
      Z v = cost(t);
      if (v < Z(p) * cut)
        a[pos++] = t;
      low = min(low, v);
    }
    a.resize(pos);
    cout << " level " << k << " tested " << orig << " kept " << pos << " cut "
         << cut << " cost lower numerator " << (I)low << endl;
    assert(low >= -Z(p) * 2);
    if (low >= Z(p) * (k + 4)) {
      cout << "proved " << p << "/" << q << " at " << k << endl;
      return 0;
    }
  }
  return 1;
}
