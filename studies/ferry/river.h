#pragma once
#include "features.h"
#include <array>
#include <fstream>
#include <unordered_map>

// A location, its distance to X_K, and the offset to a white face.
// Inputs list one representative of each orbit. Missing prices are zero.
struct Tide {
  struct Pair {
    int entry = 0, exit = 0;
  };
  struct Table {
    Pair values[20][20] = {};
    vector<pair<int, int>> list;
    Pair get(int a, int b) const {
      assert(-10 <= a && a < 10 && -10 <= b && b < 10);
      return values[a + 10][b + 10];
    }
  };
  struct Group {
    array<int, K + 2> ids = {};
  };
  vector<Table> tables;
  unordered_map<U, Group> catalogue;
  int r;
  S weight;
  const Group *source[4] = {};
  void read(istream &in) {
    int k, n;
    in >> weight >> k >> r >> n;
    assert(in && k == K && K == 9 && 1 <= r && r <= K);
    assert(0 <= weight && weight <= 1000000000 && n >= 0 && n <= 20000);
    tables.emplace_back();
    for (int t = 0; t < n; t++) {
      U code;
      int d, x, y, e, f;
      in >> code >> d >> x >> y >> e >> f;
      assert(in && code < (U(1) << 36) && 0 <= d && d <= K + 1);
      int h = (code >> 16) & 15;
      assert(h < K && -h - 1 <= x && x <= h && -h - 1 <= y && y <= h);
      assert(0 <= e && e <= 128 && 0 <= f && f <= 128 && (e || f));
      for (int trans = 0; trans <= 1; trans++)
        for (int a : {-1, 1})
          for (int b : {-1, 1}) {
            U p = 0;
            for (int i = -1; i <= 1; i++)
              for (int j = -1; j <= 1; j++) {
                int u = a * i, v = b * j;
                if (trans)
                  swap(u, v);
                p |= ((code >> (4 * (4 + 3 * i + j))) & 15)
                     << (4 * (4 + 3 * u + v));
              }
            int i = a > 0 ? x : -x - 1, j = b > 0 ? y : -y - 1;
            if (trans)
              swap(i, j);
            int &id = catalogue[p].ids[d];
            if (!id) {
              id = tables.size();
              tables.emplace_back();
            }
            auto &T = tables[id];
            Pair &value = T.values[i + 10][j + 10];
            if (!value.entry && !value.exit) {
              T.list.emplace_back(i, j);
              value = {e, f};
            } else
              assert(value.entry == e && value.exit == f);
          }
    }
    cout << "radius " << r << " weight " << weight << " entries " << n << endl;
  }
  bool select(const U *keys) {
    bool active = false;
    for (int t = 0; t < 4; t++) {
      auto it = catalogue.find(keys[t]);
      source[t] = it == catalogue.end() ? nullptr : &it->second;
      active |= source[t] != nullptr;
    }
    return active;
  }
  static int distance(int x, int y, int a, int b) {
    return max({x - a + 1, a - x, y - b + 1, b - y});
  }
  // Only reject an offset if the marked face cannot possibly be a source.
  bool possible(const Grid &g, const int *d, int h, int x, int y) const {
    for (int i = 0; i < 4; i++)
      if (d[i] + distance(x, y, 1 + dx[i], 1 + dy[i]) <= r)
        return false;
    for (int a = 0; a < 4; a++)
      for (int b = 0; b < 4; b++)
        if (g.g[a][b]) {
          int u = distance(x, y, a, b);
          if (K - g.g[a][b] + u <= r || (!h && u == 1))
            return false;
        }
    return true;
  }
  S eval(const Grid &g, const int *d, int start, const int *next) const {
    const Table *T[4];
    bool used = false;
    int bonus = 129;
    for (int i = 0; i < 4; i++) {
      int id = source[i] ? source[i]->ids[d[i]] : 0;
      used |= id != 0;
      T[i] = &tables[id];
      if (start >> i & 1)
        bonus = min(bonus, T[i]->get(-dx[i], -dy[i]).entry);
    }
    if (!used)
      return 0;
    S cost = 0;
    if (bonus <= 128 && *min_element(d, d + 4) >= r)
      cost -= 4 * bonus;
    for (int i = 0; i < 4; i++) {
      int h = g.g[1 + dx[i]][1 + dy[i]];
      for (auto [a, b] : T[i]->list) {
        Pair v = T[i]->get(a, b);
        int price = max(0, v.entry - v.exit);
        int x = 1 + dx[i] + a, y = 1 + dy[i] + b;
        if (h == K - 1)
          price += v.exit;
        else if (v.exit)
          for (int j = 0; j < 4; j++)
            if (next[i] >> j & 1) {
              int entry = T[j]->get(x - 1 - dx[j], y - 1 - dy[j]).entry;
              price += ((dx[i] != dx[j] && dy[i] != dy[j]) ? 4 : 2) *
                       max(0, v.exit - entry);
            }
        if (price && possible(g, d, h, x, y))
          cost += price;
      }
    }
    return cost * weight;
  }
};
struct Streams {
  vector<Tide> all;
  bool active;
  int start, next[4];
  void load() {
    ifstream f("tides.txt");
    int n;
    f >> n;
    assert(f && 0 <= n && n <= 8);
    all.resize(n);
    for (auto &t : all)
      t.read(f);
  }
  void prepare(const Grid &g) {
    U keys[4] = {};
    for (int i = 0; i < 4; i++)
      for (int x = 0; x < 3; x++)
        for (int y = 0; y < 3; y++)
          keys[i] |= U(g.g[x + dx[i]][y + dy[i]]) << (4 * (3 * x + y));
    active = false;
    for (auto &t : all)
      active |= t.select(keys);
    if (!active)
      return;
    bool C = false;
    for (int i = 0; i < 4; i++)
      C |= g.g[1 + dx[i]][1 + dy[i]] != 0;
    start = 0;
    for (int i = 0; i < 4; i++) {
      next[i] = 0;
      int x = 1 + dx[i], y = 1 + dy[i], h = g.g[x][y];
      if (h)
        start |= 1 << i;
      for (int a = x - 1; a <= x; a++)
        for (int b = y - 1; b <= y; b++) {
          bool legal = true, up = false;
          for (int k = 0; k < 4; k++) {
            int v = g.g[a + dx[k]][b + dy[k]];
            if (v && v != h && v != h + 1)
              legal = false;
            if (v == h + 1)
              up = true;
          }
          if (!legal || !up)
            continue;
          if (!C)
            start |= 1 << i;
          for (int j = 0; j < 4; j++) {
            int u = 1 + dx[j], v = 1 + dy[j];
            if (a <= u && u <= a + 1 && b <= v && v <= b + 1 &&
                g.g[u][v] == h + 1)
              next[i] |= 1 << j;
          }
        }
    }
  }
  S eval(const Grid &g, const int *d) const {
    if (!active)
      return 0;
    S sum = 0;
    for (const auto &t : all)
      sum += t.eval(g, d, start, next);
    return (sum + (sum > 0 ? 127 : 0)) / 128;
  }
} streams;
