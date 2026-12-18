#pragma once
#include "features.h"
#include <array>
#include <cmath>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <tuple>
#include <unordered_map>
#include <vector>

// One 4 by 4 record.  Distances are stored only for the middle four sites.
#include "wide.h"
namespace patchwork {
static_assert(K == wide::top);
constexpr int keep = 438570000, cap = 12960000;
struct Small {
  U digits;
  int dist, score;
  bool operator<(const Small &b) const {
    return tie(digits, dist, score) < tie(b.digits, b.dist, b.score);
  }
  int label(int i, int j) const { return (digits >> (4 * (i * 4 + j))) & 15; }
  int radius(int i, int j) const {
    return (dist >> (4 * ((i - 1) * 2 + j - 1))) & 15;
  }
  Small view(int s) const {
    Small b{0, 0, score};
    for (int i = 0; i < 4; i++)
      for (int j = 0; j < 4; j++) {
        int r = i, c = j;
        if (s & 4)
          swap(r, c);
        if (s & 1)
          r = 3 - r;
        if (s & 2)
          c = 3 - c;
        b.digits |= U(label(r, c)) << (4 * (4 * i + j));
        if (1 <= i && i <= 2 && 1 <= j && j <= 2)
          b.dist |= radius(r, c) << (4 * (2 * i + j - 3));
      }
    return b;
  }
  // From the left strip to the top strip, in the frame of the NW quadrant.
  U border(bool top) const {
    U answer = 0;
    for (int r = 1; r <= 3; r++)
      for (int c = 0; c <= 3; c++) {
        int i = top ? c : r, j = top ? 4 - r : c;
        answer = answer * 16 + label(i, j);
      }
    for (int c = 1; c <= 2; c++)
      answer = answer * 16 + (top ? radius(c, 2) : radius(2, c));
    return answer;
  }
};
vector<Small> pool;
inline void record(const Grid &g, const int *d, S score) {
  if (score < keep)
    return;
  assert(score < 500000000);
  static_assert(4LL * 500000000 + 4LL * cap < 2147483647);
  Small a{0, 0, int(score)};
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 4; j++)
      a.digits |= U(g.g[i][j]) << (4 * (4 * i + j));
  for (int j = 0; j < 4; j++)
    a.dist |= d[j] << (4 * j);
  Small low = a;
  for (int s = 1; s < 8; s++)
    low = min(low, a.view(s));
  pool.push_back(low);
}
struct Edge {
  int from, to, mirror, rows, cols, dist, score;
};
vector<Edge> edges;
vector<U> oriented;
S failed[4] = {};
using List = vector<int>;
List enter, leave, prevEdge, nextEdge;
void form() {
  sort(pool.begin(), pool.end());
  int n = 0;
  for (auto &a : pool) {
    if (n == 0 || pool[n - 1].digits != a.digits || pool[n - 1].dist != a.dist)
      n++;
    pool[n - 1] = a; // If a key occurs more than once, use its greatest score.
  }
  pool.resize(n);
  cout << "retained small windows " << n << endl;
  unordered_map<U, int> ids;
  auto node = [&](U z) {
    return ids.emplace(z, int(ids.size())).first->second;
  };
  edges.reserve(8 * pool.size());
  oriented.reserve(8 * pool.size());
  for (auto &w : pool) {
    Small view[8];
    int id[8];
    for (int k = 0; k < 8; k++) {
      view[k] = w.view(k);
      int j = 0;
      while (j < k &&
             (view[j].digits != view[k].digits || view[j].dist != view[k].dist))
        j++;
      if (j < k)
        id[k] = id[j];
      else {
        id[k] = int(edges.size());
        oriented.push_back(view[k].digits);
        edges.push_back({node(view[k].border(false)),
                         node(view[k].border(true)), -1, -1, -1, view[k].dist,
                         w.score});
      }
    }
    // Transposition reverses the order around the central point.
    for (int k = 0; k < 8; k++) {
      auto bind = [](int &slot, int v) {
        assert(slot == -1 || slot == v);
        slot = v;
      };
      auto &e = edges[id[k]];
      bind(e.mirror, id[k ^ 4]);
      bind(e.rows, id[k ^ (k & 4 ? 2 : 1)]);
      bind(e.cols, id[k ^ (k & 4 ? 1 : 2)]);
    }
  }
  enter.assign(ids.size(), -1);
  leave.assign(ids.size(), -1);
  prevEdge.resize(edges.size());
  nextEdge.resize(edges.size());
  for (int i = int(edges.size()) - 1; i >= 0; i--) {
    auto &e = edges[i];
    nextEdge[i] = leave[e.from];
    leave[e.from] = i;
    prevEdge[i] = enter[e.to];
    enter[e.to] = i;
  }
  cout << "oriented windows " << edges.size() << " overlap keys " << ids.size()
       << endl;
}
// Relative distances at the eight neighbours, clockwise from NW.
using Halo = array<int, 8>;
set<Halo> valid[K + 2];
void possibilities() {
  int dr[] = {-1, -1, -1, 0, 1, 1, 1, 0}, dc[] = {-1, 0, 1, 1, 1, 0, -1, -1};
  for (int s = 1; s <= K; s++) {
    set<Halo> out;
    Halo ones;
    ones.fill(1);
    out.insert(ones);
    // Include the distance at the middle site by tracking whether a nearest
    // witness has already been chosen.
    for (int i = -s - 1; i <= s + 1; i++)
      for (int j = -s - 1; j <= s + 1; j++) {
        int d = max(abs(i), abs(j));
        if (d < s)
          continue;
        Halo a;
        for (int k = 0; k < 8; k++)
          a[k] = min(1, max(abs(i - dr[k]), abs(j - dc[k])) - s);
        auto add = [&](const set<Halo> &old, set<Halo> &to) {
          for (Halo h : old) {
            for (int k = 0; k < 8; k++)
              h[k] = min(h[k], a[k]);
            to.insert(h);
          }
        };
        auto old = valid[s];
        add(old, valid[s]);
        if (d == s)
          add(out, valid[s]);
        else {
          auto copy = out;
          add(copy, out);
        }
      }
  }
  cout << "distance patterns";
  for (int s = 1; s <= K; s++)
    cout << " " << valid[s].size();
  cout << endl;
}
bool accepts(const int *ids) {
  int s = edges[ids[0]].dist >> 12;
  if (s == 0 || s == K + 1)
    return true;
  Halo h;
  for (int i = 0; i < 4; i++) {
    int d = edges[ids[i]].dist;
    assert((d >> 12) == s);
    h[2 * i] = (d & 15) - s;
    h[2 * i + 1] = ((d >> 4) & 15) - s;
  }
  return valid[s].count(h);
}
unordered_map<U, int> variables;
// The two quadrants are the left and right halves of the top strip.
// Transposing both and swapping halves reflects the strip horizontally.
// Flipping the first vertically and the second horizontally reverses its sign.
U pairKey(int a, int b) { return U(a) << 32 | U(b); }
U along(int a, int b) {
  return min(pairKey(a, b), pairKey(edges[b].mirror, edges[a].mirror));
}
int index(int a, int b) {
  U x = along(a, b), y = along(edges[a].rows, edges[b].cols);
  if (x == y)
    return 0;
  int j = variables.emplace(min(x, y), int(variables.size()) + 1).first->second;
  return 2 * j + int(x > y);
}
struct Large {
  int score, term[4];
};
vector<Large> rows;
S skipped = 0, total = 0;
constexpr int cutoff = 1838770000 - 4 * cap;
void generate() {
  possibilities();
  form();
  List head(enter.size(), -1), link(edges.size());
  rows.reserve(21800000);
  // Find every cycle of four directed edges. At least one dihedral image
  // starts with a minimum edge among the four edges and their mirrors.
  for (int a = 0; a < int(edges.size()); a++) {
    if (edges[a].mirror < a)
      continue;
    int p = edges[a].from, q = edges[a].to;
    for (int d = enter[p]; d != -1; d = prevEdge[d]) {
      if (d < a)
        continue;
      if (edges[d].mirror < a)
        continue;
      auto &start = head[edges[d].from];
      link[d] = start;
      start = d;
    }
    for (int b = leave[q]; b != -1; b = nextEdge[b]) {
      if (b < a || edges[b].mirror < a)
        continue;
      for (int c = leave[edges[b].to]; c != -1; c = nextEdge[c]) {
        if (c < a || edges[c].mirror < a)
          continue;
        for (int d = head[edges[c].to]; d != -1; d = link[d]) {
          int group[] = {a, b, c, d};
          int score =
              edges[a].score + edges[b].score + edges[c].score + edges[d].score;
          if (score <= cutoff) {
            skipped++;
            continue;
          }
          if (!accepts(group))
            continue;
          int issue = wide::reject(oriented[a], oriented[b], oriented[c],
                                   oriented[d], edges[a].dist >> 12);
          if (issue) {
            failed[issue]++;
            continue;
          }
          total++;
          rows.push_back(
              {score, {index(a, b), index(b, c), index(c, d), index(d, a)}});
        }
      }
    }
    for (int d = enter[p]; d != -1; d = prevEdge[d])
      head[edges[d].from] = -1;
  }
  cout << "wide tests rejected " << failed[1] << " " << failed[2] << " "
       << failed[3] << endl;
  cout << "low score cycles " << skipped << " tested cycles " << total
       << " strip variables " << variables.size() << endl;
}
// Compute a bounded integer price for each 5 by 4 strip. These iterations
// only suggest prices. The last pass checks every inequality independently.
S finish(S smallMax) {
  generate();
  int n = int(variables.size()) + 1;
  vector<int> price(2 * n), previous(n), best(2 * n), peaks(2 * n), active;
  // Every nonzero price belongs to a pair of small windows.
  // For all pairs, control twice the larger score plus the smaller one
  // and twice the absolute price. A missing window then has a uniform bound.
  vector<int> pairBase(n, 0);
  for (auto e : variables) {
    int x = edges.at(e.first >> 32).score,
        y = edges.at(uint32_t(e.first)).score;
    pairBase.at(e.second) = x + y + max(x, y);
  }
  // Only the cached pair bounds and large windows are used from here on.
  decltype(variables)().swap(variables);
  decltype(pool)().swap(pool);
  decltype(edges)().swap(edges);
  decltype(oriented)().swap(oriented);
  for (auto *t : {&enter, &leave, &prevEdge, &nextEdge})
    List().swap(*t);
  int goal = 1839360000;
  vector<int> limits(n, 0);
  for (int j = 1; j < n; j++)
    limits[j] = clamp((goal - keep - pairBase[j]) / 2, 0, cap);
  int low = numeric_limits<int>::max();
  auto eval = [&](const Large &q, const vector<int> &v) {
    int u = q.score;
    for (int a : q.term)
      u -= v[a];
    return u;
  };
  for (int k = 0; k <= 1200; k++) {
    bool full = (k % 30 == 0);
    int high = 0;
    if (full)
      active.clear();
    int size = full ? int(rows.size()) : int(active.size());
    fill(peaks.begin(), peaks.end(), goal);
    for (int r = 0; r < size; r++) {
      int j = full ? r : active[r];
      auto &q = rows[j];
      int u = eval(q, price);
      if (full && u >= goal - 2000000)
        active.push_back(j);
      high = max(high, u);
      if (u <= goal)
        continue;
      for (int a : q.term)
        peaks[a] = max(peaks[a], u);
    }
    if (full && high < low) {
      best = price;
      low = high;
    }
    for (int j = 1; j < n; j++) {
      int p = 2 * j;
      int delta = int((S(peaks[p]) - peaks[p + 1]) * 13 / 100);
      int next = clamp(price[p] + delta, -limits[j], limits[j]);
      price[p] =
          clamp(next + (next - previous[j]) * 70 / 100, -limits[j], limits[j]);
      price[p + 1] = -price[p];
      previous[j] = next;
    }
  }
  assert(best[0] == 0 && best[1] == 0);
  for (int j = 1; j < n; j++)
    assert(best[2 * j] == -best[2 * j + 1] && abs(best[2 * j]) <= cap);
  S worst = 0;
  for (auto &q : rows) {
    S u = q.score;
    for (int j : q.term)
      u -= best.at(j);
    worst = max(worst, u);
  }
  assert(worst == low);
  // With any small window missing, the two adjacent strips have price zero.
  S maxPair = 3 * max(smallMax, S(keep));
  for (int j = 1; j < n; j++)
    maxPair = max(maxPair, S(pairBase[j]) + 2 * abs(best[2 * j]));
  cout << "pair bound " << maxPair << endl;
  S missing = maxPair + keep;
  S any = max({worst, missing, S(cutoff + 4 * cap)});
  cout << "missing bound " << missing << " skipped bound " << cutoff + 4 * cap
       << " listed bound " << worst << endl;
  return (any + 3) / 4;
}
} // namespace patchwork
