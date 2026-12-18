// A signed potential on labeled 3 by 4 strips. Each strip occurs twice, with
// opposite signs.
#include "local.h"
#include <unordered_map>
namespace delta {
using Map = unordered_map<I, I>;
Map price, bound3;
I bound1[4096], target, core;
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
        bound1[z] = max(bound1[z], abs(x));
        I &y = bound3[key(z, r, l, 0, 0)];
        y = max(y, abs(x));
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
I bound(int z) {
  return bound1[z & 4095] + bound1[z >> 4] + bound1[transpose[z] & 4095] +
         bound1[transpose[z] >> 4] + ((z & 0x660) ? core : target);
}
I width(int z, int r, int l) {
  I t = 0;
  for (int j = 0; j < 2; j++) {
    t += get(bound3, key(z & 4095, r & 4095, l & 4095, 0, 0));
    t += get(bound3, key(z >> 4, r >> 4, l >> 4, 0, 0));
    z = transpose[z];
    r = transpose[r];
    l = transpose[l];
  }
  return t;
}
I flow4(int z, int r, int l, int p, int q) {
  I t = 0;
  for (int j = 0; j < 2; j++) {
    t += get(price, key(z & 4095, r & 4095, l & 4095, p & 4095, q & 4095));
    t -= get(price, key(z >> 4, r >> 4, l >> 4, p >> 4, q >> 4));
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
          if (d + dx + score < need) {
            if (++failed <= 3)
              cerr << "deficit " << z << " " << r << " " << l << " " << p << " "
                   << (need - d - dx - score) << endl;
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
