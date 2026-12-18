#include <bits/stdc++.h>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using namespace std;
bool keep_top = false;
int h = 1791, w = 2303, W = w + 2, N = (h + 2) * W, D = 2938,
    steps[] = {1, -1, W, -W};
vector<int> readboard(string name) {
  ifstream f(name);
  int y, x;
  f >> y >> x;
  assert(h == y && w == x);
  vector<int> a(N, -1);
  int n = 0;
  for (int i = 1; i <= h; i++)
    for (int j = 1; j <= w; j++) {
      char c;
      f >> c;
      assert(f && (c == 'S' || c == '#' || c == '.'));
      assert((c == 'S') == (i == 1 && j == (w + 1) / 2));
      if (c != '.')
        a[i * W + j] = -2, n++;
    }
  vector<int> q{W + (w + 1) / 2};
  a[q[0]] = D;
  for (int i = 0; i < int(q.size()); i++) {
    int p = q[i];
    for (int z : steps)
      if (a[p + z] == -2) {
        assert(a[p] > 0);
        a[p + z] = a[p] - 1;
        q.push_back(p + z);
      }
  }
  assert(int(q.size()) == n);
  return a;
}
const int INF = 100000000;
using V = vector<int>;
V flag, take;
// Each table is local. Simple tables use one byte per entry.
struct Factor {
  V pos;
  V cost;
  vector<signed char> simple;
  int value(int i) const {
    if (!cost.empty())
      return cost[i];
    return simple[i] < 0 ? -INF : simple[i];
  }
};
vector<Factor> listf;
vector<V> inc;
V mark;
void add(Factor &&f) {
  for (int p : f.pos)
    inc[p].push_back(listf.size());
  listf.push_back(move(f));
}
vector<char> cl;
int score = 0;
// Tabulate a local constraint and remove all variables that never affect it.
template <class F> void emit(V pts, F func) {
  int t = 0;
  for (int u : pts)
    if (flag[u] && !mark[u])
      mark[u] = ++t;
  if (t >= 23) {
    cerr << "width " << t << endl;
    exit(3);
  }
  V pos(t);
  for (int u : pts)
    if (mark[u])
      pos[mark[u] - 1] = u;
  V val(1 << t);
  for (int i = 0; i < (1 << t); i++) {
    auto eval = [&](int p) {
      return mark[p] ? int((i >> (mark[p] - 1)) & 1) : take[p];
    };
    val[i] = func(eval);
  }
  for (int u : pos)
    mark[u] = 0;
  for (int i = t - 1; i >= 0; i--) {
    int d = 1 << i;
    bool need = 0;
    for (int k = 0; k < (int)val.size(); k++)
      if (!(k & d) && val[k] != val[k + d]) {
        need = true;
        break;
      }
    if (!need) {
      for (int j = d; j < (int)val.size() / 2; j++)
        val[j] = val[2 * (j & -d) + (j & (d - 1))];
      val.resize(val.size() / 2);
      pos.erase(pos.begin() + i);
    }
  }
  if (pos.empty())
    score += val[0];
  else {
    vector<signed char> z(val.size());
    for (size_t i = 0; i < val.size(); i++)
      z[i] = val[i] < 0 ? -1 : val[i];
    add({move(pos), {}, move(z)});
  }
}
V pts;
int toll;
vector<char> ok;
// Fix all clock labels >=6. ok=2 means adjacent to a 6, ok=1 means away from
// the fixed region.
void init(string file, int h0) {
  V a = readboard(file);
  listf.reserve(2850000);
  ok.resize(N);
  take.resize(N);
  flag.resize(N);
  inc.resize(N);
  mark.resize(N);
  cl.resize(N);
  for (int y = 1; y <= h; y++)
    for (int x = 1; x <= w; x++) {
      int p = y * W + x;
      if (a[p] >= 6 || (keep_top && y == 1 && x < (w + 1) / 2))
        continue;
      int k = 0;
      for (int z : steps)
        k = max(k, a[p + z]);
      if (k < 6)
        ok[p] = 1;
      else if (k == 6)
        ok[p] = 2, cl[p] = 5;
    }
  for (int l = 4; l >= 3; l--)
    for (int y = 1; y <= h; y++)
      for (int x = 1; x <= w; x++) {
        int p = y * W + x;
        if (ok[p] == 1)
          for (int z : steps)
            if (cl[p + z] == l + 1)
              cl[p] = l;
      }
  for (int y = 1; y <= h; y++)
    for (int x = 1; x <= w; x++) {
      int p = y * W + x;
      if (!cl[p])
        continue;
      take[p] = a[p] == cl[p];
      if (cl[p] < h0)
        flag[p] = 1, pts.push_back(p);
    }
  for (int p = 0; p < N; p++)
    if ((cl[p] == 3 || cl[p] == 4) && (take[p] || flag[p])) {
      V ps{p};
      for (int d : steps)
        if (cl[p + d] == cl[p] + 1)
          ps.push_back(p + d);
      emit(ps, [&](auto on) {
        if (!on(p))
          return 0;
        for (int q : ps)
          if (q != p && on(q))
            return 0;
        return -INF;
      });
    }
  cerr << "sources " << pts.size() << " edges " << listf.size() << endl;
  // One point per possible target. A path needs an active 3, no 5 near its 2
  // and no 4 near its 1.
  for (int y = 1; y <= h; y++)
    for (int x = 1; x <= w; x++) {
      int f = y * W + x;
      if (!((x + y) & 1) || ok[f] != 1)
        continue;
      V use, block;
      struct Path {
        V p, a;
      };
      vector<Path> paths;
      for (int j : steps) {
        int z = f + j;
        if (cl[z] == 3 || cl[z] == 5)
          block.push_back(z), use.push_back(z);
        if (ok[z] != 1)
          continue;
        V w;
        for (int d : steps)
          if (cl[z + d] == 4)
            w.push_back(z + d);
        for (int v : steps) {
          int u = z + v;
          if (ok[u] != 1 || u == f)
            continue;
          Path path;
          path.a = w;
          for (int d : steps) {
            int t = u + d;
            if (cl[t] == 3 && abs(t / W - y) + abs(t % W - x) == 3)
              path.p.push_back(t);
            if (cl[t] == 5)
              path.a.push_back(t);
          }
          if (path.p.empty())
            continue;
          for (int q : path.p)
            use.push_back(q);
          for (int q : path.a)
            use.push_back(q);
          paths.push_back(move(path));
        }
      }
      if (paths.empty())
        continue;
      emit(use, [&](auto on) {
        for (int q : block)
          if (on(q))
            return 0;
        for (auto &pt : paths) {
          bool fail = false;
          for (int q : pt.a)
            if (on(q))
              fail = true;
          if (!fail)
            for (int q : pt.p)
              if (on(q))
                return 1;
        }
        return 0;
      });
    }
  V sizes(30);
  long long sum = 0;
  for (auto &f : listf) {
    sizes[f.pos.size()]++;
    int z = 0;
    for (int j = f.pos.size() - 1; j >= 0; j--)
      z = z * 2 + take[f.pos[j]];
    sum += f.value(z);
  }
  toll = score + sum;
  cerr << "values ";
  for (int i = 0; i < 30; i++)
    if (sizes[i])
      cerr << i << ":" << sizes[i] << " ";
  cerr << " orig " << count(a.begin(), a.end(), 0) << " computed " << toll
       << " t=" << clock() * 1.e-6 << endl;
  assert(toll >= count(a.begin(), a.end(), 0));
}
struct Choice {
  int v;
  V others;
  vector<bool> choice;
};
vector<Choice> trace;
// Sum all factors involving p, maximize over p and record the maximizing bit
// for every remaining assignment.
void eliminate(int p, V &adj) {
  int m = adj.size();
  assert(m < 25);
  int size = 1 << m;
  Choice r;
  r.v = p;
  r.others = adj;
  r.choice.resize(size);
  V cost(2 * size);
  for (int i = 0; i < m; i++)
    mark[adj[i]] = 2 << i;
  mark[p] = 1;
  for (int k : inc[p]) {
    auto &f = listf[k];
    if (f.pos.empty())
      continue;
    V mask(1 << f.pos.size(), 0);
    int free = 2 * size - 1;
    for (int v : f.pos)
      free ^= mark[v];
    for (int i = 0; i < (int)mask.size(); i++) {
      if (i)
        mask[i] = mask[i & (i - 1)] | mark[f.pos[__builtin_ctz(i)]];
      int u = f.value(i);
      if (!u)
        continue;
      for (int j = free;; j = (j - 1) & free) {
        int &v = cost[j | mask[i]];
        v = max(-INF, v + u);
        if (!j)
          break;
      }
    }
    f = Factor{};
  }
  for (int i = 0; i < size; i++) {
    int a = cost[i * 2], b = cost[i * 2 + 1];
    cost[i] = max(a, b);
    r.choice[i] = a == b ? take[p] : b > a;
  }
  cost.resize(size);
  cost.shrink_to_fit();
  if (!m)
    score += cost[0];
  else
    add({adj, move(cost), {}});
  trace.push_back(move(r));
}
// Replay the choices backwards. Complete 2,1,0 greedily and check the whole
// board by BFS.
void recover(string name, string dest) {
  auto a = readboard(name);
  for (auto it = trace.rbegin(); it != trace.rend(); it++) {
    int mask = 0;
    for (auto q = it->others.rbegin(); q != it->others.rend(); q++)
      mask = mask * 2 + take[*q];
    take[it->v] = it->choice[mask];
  }
  for (int i = 0; i < N; i++)
    if (a[i] < 6)
      a[i] = take[i] ? cl[i] : -1;
  for (int k = 2; k >= 0; k--)
    for (int p = 0; p < N; p++)
      if (a[p] == -1 && ok[p]) {
        int top = 0;
        for (int d : steps)
          top = max(top, a[p + d]);
        if (top == k + 1)
          a[p] = k;
      }
  int actual = count(a.begin(), a.end(), 0);
  cerr << "initial " << toll << " best " << score << " gained " << score - toll
       << " counted " << actual << endl;
  assert(actual == score);
  ofstream out(dest + ".tmp");
  out << h << " " << w << '\n';
  for (int y = 1; y <= h; y++) {
    for (int x = 1; x <= w; x++) {
      int p = y * W + x;
      out << (a[p] < 0 ? '.' : a[p] == D ? 'S' : '#');
    }
    out << '\n';
  }
  out.close();
  auto b = readboard(dest + ".tmp");
  assert(a == b);
  int rc = rename((dest + ".tmp").c_str(), dest.c_str());
  assert(!rc);
}

// Minimum degree only determines the order. The remaining neighbors are made
// into a clique.
void graph(int cap) {
  vector<V> adj(N);
  auto link = [&](int v, int u) {
    if (v != u && find(adj[v].begin(), adj[v].end(), u) == adj[v].end())
      adj[v].push_back(u);
  };
  for (auto &f : listf)
    for (int v : f.pos)
      for (int u : f.pos)
        link(v, u);
  V hist(500);
  priority_queue<pair<int, int>> q;
  for (int p : pts)
    q.push({-int(adj[p].size()), p});
  int total = 0, sz = 0;
  long long ops = 0;
  while (!q.empty()) {
    auto [d, p] = q.top();
    q.pop();
    if (!flag[p] || d != -int(adj[p].size()))
      continue;
    if (-d > cap)
      abort();
    hist[-d]++;
    total++;
    sz = max(sz, -d);
    ops += 1LL << (-d);
    eliminate(p, adj[p]);
    flag[p] = 0;
    for (int v : adj[p]) {
      adj[v].erase(find(adj[v].begin(), adj[v].end(), p));
      for (int u : adj[p])
        link(v, u);
      q.push({-int(adj[v].size()), v});
    }
  }
  assert(size_t(total) == pts.size());
  cerr << "processed " << total << " left " << pts.size() - total << " max "
       << sz << " cells " << ops << " " << clock() * 1.e-6 << endl;
  for (int i = 0; i <= sz; i++)
    cerr << i << ":" << hist[i] << " ";
  cerr << endl;
}
int main(int argc, char **argv) {
  if (argc != 4 || !(string(argv[3]) == "free" || string(argv[3]) == "keep")) {
    cerr << "usage: ./last6 base.txt result.txt free|keep" << endl;
    return 1;
  }
  keep_top = string(argv[3]) == "keep";
  init(argv[1], 6);
  graph(22);
  recover(argv[1], argv[2]);
}
