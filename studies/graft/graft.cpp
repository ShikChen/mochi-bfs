// Demonstration for the 895 by 1151 input only.
// ./graft [rounds] [random seed] < before.txt > demo.txt
// Labels a and b store remaining steps (target distance minus BFS distance).
// Value -1 denotes an empty cell. pa and pb point to BFS parents.
// Each round reads donors from a snapshot and changes the recipient in place.
#include <bits/stdc++.h>
using namespace std;
using U = uint64_t;
U rng = 21985;
inline U Rand() {
  rng ^= rng << 7;
  rng ^= rng >> 9;
  return rng;
}
int rnd(int n) { return (unsigned(Rand()) * 1ULL * n) >> 32; }
const int MAX = 1200000, K = 170000, INF = 10000000;
int h, w, W, H, D, N, s, steps[4], dr[8][4];
int a[MAX], pa[MAX], b[MAX], pb[MAX], ia[MAX], ib[MAX], live[MAX];
bool can[MAX];

// Refill the last three layers, choose one BFS parent per cell,
// and retain the union of witness paths to the desired layer.
int norm(int *d, int *par) {
  vector<int> q{s};
  fill_n(live, N, -1);
  live[s] = D;
  for (unsigned i = 0; i < q.size(); i++) {
    int p = q[i], k = live[p] - 1;
    if (k < 0)
      break;
    for (int z : steps) {
      int t = p + z;
      if (live[t] != -1 || !can[t] || (k >= 3 && d[t] < 0))
        continue;
      if (k < 3) {
        bool ok = 1;
        for (int j : steps)
          if (live[t + j] > k + 1)
            ok = 0;
        if (!ok)
          continue;
      }
      live[t] = k;
      q.push_back(t);
    }
  }
  fill_n(d, N, -1);
  int T = 0;
  for (int i = int(q.size()) - 1; i >= 0; i--) {
    int p = q[i], k = live[p];
    if (!k)
      d[p] = k, T++;
    if (d[p] < 0 || p == s)
      continue;
    int opt[4], l = 0;
    for (int z : steps)
      if (live[p + z] == k + 1)
        opt[l++] = p + z;
    assert(l > 0);
    int u = opt[rnd(l)];
    par[p] = u;
    d[u] = k + 1;
  }
  return T;
}
void dump() {
  ostream &o = cout;
  o << h << " " << w << "\n";
  for (int y = 1; y <= h; y++) {
    for (int x = 1; x <= w; x++) {
      int p = y * W + x;
      o << (p == s ? 'S' : a[p] < 0 ? '.' : '#');
    }
    o << "\n";
  }
}
struct Net {
  int head[K], to[16 * K], nxt[16 * K], c[16 * K], n, e, lv[K], q[K], cur[K];
  int newv() {
    assert(n < K);
    head[n] = -1;
    return n++;
  }
  void init() {
    n = e = 0;
    newv();
    newv();
  }
  void add(int u, int v, int w = INF) {
    assert(e + 2 <= 16 * K);
    to[e] = v;
    nxt[e] = head[u];
    head[u] = e;
    c[e++] = w;
    to[e] = u;
    nxt[e] = head[v];
    head[v] = e;
    c[e++] = 0;
  }
  bool bfs() {
    fill_n(lv, n, -1);
    lv[0] = 0;
    q[0] = 0;
    for (int i = 0, z = 1; i < z; i++) {
      int u = q[i];
      cur[u] = head[u];
      for (int j = head[u]; j != -1; j = nxt[j])
        if (c[j] && lv[to[j]] < 0) {
          int v = to[j];
          q[z++] = v;
          lv[v] = lv[u] + 1;
        }
    }
    return lv[1] >= 0;
  }
  int dfs(int u, int f) {
    if (u == 1)
      return f;
    int ret = 0;
    for (int &j = cur[u]; j != -1; j = nxt[j])
      if (c[j] && lv[to[j]] == lv[u] + 1) {
        int t = dfs(to[j], min(c[j], f - ret));
        ret += t;
        c[j] -= t;
        c[j ^ 1] += t;
        if (ret == f)
          break;
      }
    return ret;
  }
  int run() {
    int f = 0;
    while (bfs())
      f += dfs(0, INF);
    return f;
  }
} net;
int olds[K], news[K], np[K], nb[K], na, nn, T, ns, orient;
// Old tree: selecting a node on the source side requires its parent.
// Only subtrees touched by conflicts need vertices.
int mark(int p) {
  if (ia[p])
    return ia[p];
  int u = ia[p] = net.newv();
  olds[na++] = p;
  if (!a[p])
    net.add(0, u, 1);
  else
    for (int z : steps)
      if (a[p + z] == a[p] - 1 && pa[p + z] == p)
        net.add(mark(p + z), u);
  return u;
}
// Donor tree: selecting a node on the sink side requires its parent.
// Each conflict forbids keeping both the old and the new vertex.
void grow(int p, int src, int dad, int k, int dadnode) {
  if (!can[p])
    return;
  if (a[p] >= T)
    return;
  for (int z : steps)
    if (a[p + z] >= T && a[p + z] > k + 1)
      return;
  int v = ib[p] = net.newv();
  news[nn] = p;
  np[nn] = dad;
  nb[nn++] = k;
  if (dadnode)
    net.add(dadnode, v);
  if (a[p] >= 0 && (a[p] != k || k == 0))
    net.add(mark(p), v);
  for (int z : steps)
    if (a[p + z] >= 0 && abs(a[p + z] - k) > 1)
      net.add(mark(p + z), v);
  if (!k)
    net.add(v, 1, 1), ns++;
  else
    for (int i = 0; i < 4; i++) {
      int r = src + steps[i];
      if (b[r] == k - 1 && pb[r] == src)
        grow(p + dr[orient][i], r, p, k - 1, v);
    }
}
// The root is fixed. Each eligible donor target adds one, minus the cut.
int graft(int p, int src, bool ties) {
  T = a[p];
  na = nn = ns = 0;
  net.init();
  for (int i = 0; i < 4; i++) {
    int r = src + steps[i];
    if (b[r] == T - 1 && pb[r] == src)
      grow(p + dr[orient][i], r, p, T - 1, 0);
  }
  int gain = 0;
  if (ns) {
    gain = ns - net.run();
    if (gain || ties) {
      for (int j = 0; j < na; j++) {
        int t = olds[j];
        if (net.lv[ia[t]] < 0)
          a[t] = -1;
      }
      for (int j = 0; j < nn; j++) {
        int t = news[j];
        if (net.lv[ib[t]] < 0) {
          assert(a[t] < 0 || a[t] == nb[j]);
          a[t] = nb[j];
          pa[t] = np[j];
        }
      }
    }
  }
  for (int j = 0; j < na; j++)
    ia[olds[j]] = 0;
  for (int j = 0; j < nn; j++)
    ib[news[j]] = 0;
  return gain;
}
int main(int argc, char **argv) {
  rng = argc > 2 ? stoull(argv[2]) : 32021;
  int R = argc > 1 ? stoi(argv[1]) : 12;
  D = 1466;
  if (!(cin >> h >> w) || h != 895 || w != 1151)
    return 1;
  W = w + 2;
  H = h + 2;
  N = W * H;
  s = W + 1 + w / 2;
  steps[0] = -1;
  steps[1] = 1;
  steps[2] = -W;
  steps[3] = W;
  for (int i = 0; i < 8; i++) {
    dr[i][1] = (i & 1 ? -1 : 1) * (i & 4 ? W : 1);
    dr[i][3] = (i & 2 ? -1 : 1) * (i & 4 ? 1 : W);
    dr[i][0] = -dr[i][1];
    dr[i][2] = -dr[i][3];
  }
  fill_n(a, N, -1);
  for (int i = 1; i <= h; i++)
    for (int j = 1; j <= w; j++) {
      int p = i * W + j;
      char c;
      if (!(cin >> c))
        return 1;
      if (c != '.')
        a[p] = 0;
      can[p] = j > 1 && j < w && i < h && (i != 1 || j >= 1 + w / 2);
    }
  int ans = norm(a, pa);
  cerr << ans << endl;
  for (int it = 1; it <= R; it++) {
    copy_n(a, N, b);
    copy_n(pa, N, pb);
    int gain = 0;
    int stat[400] = {};
    // The four scales come from the nested rectangles in the supplied seed.
    for (int z = 0; z < 230; z++) {
      int m = rnd(32), k = m < 16 ? 87 : m < 26 ? 123 : m < 31 ? 179 : 251;
      int nx = k == 87 ? 16 : k == 251 ? 4 : 8, ny = k <= 123 ? 8 : 4;
      int x = rnd(nx), y = rnd(ny), u = rnd(nx), v = rnd(ny);
      int p;
      auto center = [&](int x, int y) {
        return (y * 2 + 1) * ((h + 1) / (2 * ny)) * W +
               (x * 2 + 1) * ((w + 1) / (2 * nx));
      };
      p = center(x, y);
      int t = center(u, v);
      orient = rnd(4);
      if (k == 87 || k == 179)
        orient = (orient & 2) | ((x ^ u) & 1);
      else
        orient = (orient & 1) | (((y ^ v) & 1) << 1);
      if (a[p] != k || b[t] != k)
        continue;
      int g = graft(p, t, rnd(8) == 0);
      gain += g;
      stat[k] += g;
    }
    int t = norm(a, pa);
    cerr << it << " " << t << " +" << gain << " extra " << t - ans - gain << " "
         << 1. * clock() / CLOCKS_PER_SEC << " ";
    for (int i = 0; i < 400; i++)
      if (stat[i])
        cerr << i << ":" << stat[i] << " ";
    cerr << endl;
    assert(t >= ans + gain);
    ans = t;
  }
  dump();
}
