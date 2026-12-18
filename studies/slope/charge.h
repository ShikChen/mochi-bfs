// A signed potential on labeled 3 by 4 strips. Each strip occurs twice, with
// opposite signs.
#include "local.h"
#include "prefix.h"
#include <unordered_map>
namespace full {
using Map = unordered_map<I, I>;
Map price;

int hor[4096], vert[4096];
I key(int z, int r, int l, int p, int q) {
  return z + (I(r) << 12) + (I(l) << 24) + (I(p) << 36) + (I(q) << 48);
}
void input() {
  for (int i = 1; i < 4096; i++) {
    int j = __builtin_ctz(i);

    hor[i] = hor[i & (i - 1)] | (1 << (j ^ 3));
    vert[i] = vert[i & (i - 1)] | (1 << (4 * (2 - j / 4) + j % 4));
  }
  ifstream in("flow.txt");
  int n;
  in >> n;
  assert(in && n > 0 && n <= 200000);
  for (int i = 0; i < n; i++) {
    int z, r, l, p, q;
    I v;
    in >> z >> r >> l >> p >> q >> v;
    assert(in && z > 0 && z < 4096 && !(r & ~z) && !(l & ~r) && !(p & ~l) &&
           !(q & ~p));
    assert(-1000000000000LL < v && v < 1000000000000LL);
    for (int a = 0; a < 2; ++a) {
      for (int b = 0; b < 2; ++b) {
        I k = key(z, r, l, p, q);
        assert(!price.count(k) || price.at(k) == v);
        price[k] = v;
        z = hor[z];
        r = hor[r];
        l = hor[l];
        p = hor[p];
        q = hor[q];
      }
      z = vert[z];
      r = vert[r];
      l = vert[l];
      p = vert[p];
      q = vert[q];
      v = -v;
    }
  }
  cout << "full overlaps " << n << " expanded " << price.size() << endl;
}
} // namespace full
namespace delta {
using Map = unordered_map<I, I>;
Map price;
I target, core;
int transpose[65536], hor[4096], vert[4096];
I key(int z, int r, int l, int p, int q) {
  q &= ((p & 15) == 15 ? 15 : 0) | ((p & 240) == 240 ? 240 : 0) |
       ((p & 3840) == 3840 ? 3840 : 0);
  return z + (I(r) << 12) + (I(l) << 24) + (I(p) << 36) + (I(q) << 48);
}
I count1, count2, count3, failed;
void input() {
  for (int i = 1; i < 65536; i++) {
    int j = __builtin_ctz(i);
    transpose[i] = transpose[i & (i - 1)] | (1 << (4 * (j % 4) + j / 4));
    if (i >= 4096)
      continue;
    hor[i] = hor[i & (i - 1)] | (1 << (j ^ 3));
    vert[i] = vert[i & (i - 1)] | (1 << (4 * (2 - j / 4) + j % 4));
  }
  ifstream in("delta.txt");
  int n;
  in >> target >> core >> n;
  assert(core >= 0 && core < 1000000000000LL && core % 4 == 0);
  assert(in && target > 0 && target < 1000000000000LL && target % 4 == 0 &&
         n > 0 && n < 100000);
  for (int i = 0; i < n; i++) {
    int z, r, l, p, q;
    I x;
    in >> z >> r >> l >> p >> q >> x;
    assert(in && 0 < z && z < 4096 && !(r & ~z) && !(l & ~r) && !(p & ~l) &&
           !(q & ~p));
    assert(-1000000000000LL < x && x < 1000000000000LL);
    for (int d = 0; d < 2; d++) {
      for (int j = 0; j < 2; j++) {
        I a = key(z, r, l, p, q);
        assert(!price.count(a) || price[a] == x);
        price[a] = x;
        z = hor[z];
        r = hor[r];
        l = hor[l];
        p = hor[p];
        q = hor[q];
      }
      z = vert[z];
      r = vert[r];
      l = vert[l];
      p = vert[p];
      q = vert[q];
      x = -x;
    }
  }
  cout << "overlaps " << n << " expanded " << price.size() << " target "
       << target << " core " << core << endl;
}
I get(const Map &data, I k) {
  auto it = data.find(k);
  return it == data.end() ? 0 : it->second;
}
// Minimise each signed contribution on a strip separately.
// A missing price contributes zero. Old entries already include 4 reflections.
I flow(int z, int r, int l, int p, int q) {
  return get(price, key(z, r, l, p, q)) +
         get(full::price, full::key(z, r, l, p, q));
}
Map mn3;
I mn[4096];
void tighten() {
  assert(!price.empty() && !full::price.empty());
  auto apply = [](I k, I cost) {
    I &lo = mn3[k & ((1LL << 36) - 1)];
    lo = min(lo, cost);
    mn[k & 4095] = min(mn[k & 4095], cost);
  };
  for (auto [k, v] : price)
    apply(k, v);
  for (auto [k, v] : full::price) {
    int z = k & 4095, r = (k >> 12) & 4095, l = (k >> 24) & 4095,
        p = (k >> 36) & 4095, q = k >> 48;
    apply(k, flow(z, r, l, p, q));
  }
}
// For an unspecified subset of a fixed mask a, the best rank either
// has no central vertex, or occupies every central vertex of z. In the
// latter case, removing external high vertices cannot reduce the rank.
I top(int z, int a) { return max(0LL, nerve::rank4(z, a & 0x660)); }
I bound(int z) {
  auto &w = nerve::price;
  I total = (z & 0x660) ? core + nerve::gain[1] : target + nerve::gain[0];
  total += areas::bound(z);
  total += w[0] * nerve::rank4(z, z) + top(z, z) * (w[1] + w[2] + w[3] + w[4]);
  for (int j = 0; j < 2; j++) {
    total -= mn[z & 4095] + mn[vert[z >> 4]];
    z = transpose[z];
  }
  return total;
}
I width(int z, int r, int l) {
  auto &w = nerve::price;
  I t = (z & 0x660) ? nerve::gain[1] : (z != r ? nerve::gain[0] : 0LL);
  t += areas::width(z, r, l);
  t += w[0] * nerve::rank4(z, z) + w[1] * nerve::rank4(z, r) +
       w[2] * nerve::rank4(z, l) + top(z, l) * (w[3] + w[4]);
  for (int j = 0; j < 2; j++) {
    t -= get(mn3, key(z & 4095, r & 4095, l & 4095, 0, 0));
    t -= get(mn3, key(vert[z >> 4], vert[r >> 4], vert[l >> 4], 0, 0));
    z = transpose[z];
    r = transpose[r];
    l = transpose[l];
  }
  return t;
}
I flow4(int z, int r, int l, int p, int q) {
  I t = 0;
  for (int j = 0; j < 2; ++j) {
    t += flow(z & 4095, r & 4095, l & 4095, p & 4095, q & 4095);
    t -= flow(z >> 4, r >> 4, l >> 4, p >> 4, q >> 4);
    z = transpose[z];
    r = transpose[r];
    l = transpose[l];
    p = transpose[p];
    q = transpose[q];
  }
  return t;
}
void test(int z, int r, int l, I d) {
  I need = (z & 0x660) ? core : (z != r ? target : 0);
  if (d >= need + width(z, r, l))
    return;
  count2++;
  for (int p = l;; p = (p - 1) & l) {
    if (fine::allowed(z, r, l, p))
      for (int q = p;; q = (q - 1) & p) {
        I dx = fine::refine(z, r, l, p, q);
        if (dx != INF) {
          dx += refinefee::bonus(z, r, l, p);
          count3++;
          I score = flow4(z, r, l, p, q);
          I newneed = need + nerve::bonus(z, r, l, p, q);
          if (d + dx + score < newneed) {

            if (++failed <= 3)
              cerr << "deficit " << z << " " << r << " " << l << " " << p << " "
                   << (newneed - d - dx - score) << endl;
          }
        }
        if (!q)
          break;
      }
    if (!p)
      break;
  }
}
} // namespace delta
