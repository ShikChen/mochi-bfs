// The same z,r,l are used for all three rim tables, tip charges and the inner
// centers.
I tipcost(int, int, int);
namespace syncwin {
I tab[65536][3];
int base4[256], mask[4][65536];
void init() {
  for (auto &a : tab)
    for (I &b : a)
      b = INF;
  for (int i = 1; i < 256; i++)
    base4[i] = base4[i / 2] * 4 + (i & 1);
  for (int i = 0; i < 4; i++)
    for (int z = 1; z < 65536; z++)
      mask[i][z] = base4[mask_at(z, i / 2 + 1, i % 2 + 1)];
}
void add(int m, int r, int l, int lev, I v) {
  I &c = tab[base4[m] + base4[r] + base4[l]][lev];
  c = min(c, v);
}
} // namespace syncwin
namespace syncwin {
I mark[3][65536];

I bonusTip(int z, int tips) {
  I reward = 4 * (scale + extra);
  if (__builtin_popcount(z) == 1)
    reward -= 4 * cap;
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 3; j++) {
      int window = (51 << (4 * i + j)) & z;
      if (!window || (window & ~tips))
        continue;
      I paid = 0;
      for (int a = window; a; a &= a - 1) {
        int p = __builtin_ctz(a);
        paid += 4 * fee[15 - p][mask_at(z, p / 4, p % 4)];
      }
      reward = min(reward, paid);
    }
  return reward;
}

} // namespace syncwin
I corners(int);
#include "refine.h"
#include "charge.h"
namespace syncwin {
void verify(int z, I cost, I rimcost, I diff) {
  if (diff >= delta::bound(z))
    return;
  delta::count1++;
  int inside[4], n = 0;
  const int idx[] = {5, 6, 9, 10};
  for (int i = 0; i < 4; i++)
    if (z >> idx[i] & 1)
      inside[n++] = i;
  I e[16] = {};
  for (int w = z; w; w &= w - 1) {
    int i = __builtin_ctz(w);
    e[i] = tipcost(z, i / 4, i % 4);
  }
  for (int q = z;; q = (q - 1) & z) {
    for (int j = 0; j < rim::n; j++) {
      auto &t = rim::H[j];
      I amt = 0;
      for (int w = z; w; w &= w - 1) {
        int i = __builtin_ctz(w);
        int k = rim::code[i][z] + rim::code[i][q];
        if (!t.seen[i][k]) {
          amt = -1;
          break;
        }
        amt += t.price[i][k];
      }
      mark[(t.type - 3) / 2][q] = amt;
    }
    if (!q)
      break;
  }

  for (int r = z;; r = (r - 1) & z) {
    int tips = z ^ r;
    if (mark[0][tips] >= 0) {
      I charge = 0;
      for (int w = tips; w; w &= w - 1)
        charge += e[__builtin_ctz(w)];
      for (int l = r;; l = (l - 1) & r) {
        if (mark[1][r ^ l] >= 0 && mark[2][l] >= 0) {
          I gain = -cost - charge + (n ? 0 : bonusTip(z, tips)) +
                   4 * (rimcost - mark[0][tips] - mark[1][r ^ l] - mark[2][l]);
          for (int a = 0; a < n; a++) {
            int i = inside[a], lev = ((r >> idx[i]) & 1) + ((l >> idx[i]) & 1);
            I v = tab[mask[i][z] + mask[i][r] + mask[i][l]][lev];
            if (v == INF) {
              gain = INF;
              break;
            }
            gain += v;
          }
          if (gain < INF) {
            assert(gain >= 0);
            delta::test(z, r, l, diff + gain);
          }
        }
        if (!l)
          break;
      }
    }
    if (!r)
      break;
  }
}
} // namespace syncwin
