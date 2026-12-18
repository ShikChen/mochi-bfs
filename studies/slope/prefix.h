#include "areas.h"
// Test graph rank on five superlevel sets of centers.
// For each clean central face with n vertices, charge 4*(n-1).
// Each vertex participates in four central faces. An axis-neighbour pair
// with both incident faces clean yields one independent four-cycle.
namespace nerve {
I gain[2], price[5];
I rank4(int z, int t) {
  int who = t & 0x660, n = __builtin_popcount(who);
  if (!n || who != (z & 0x660))
    return -n;
  int res = 3 * n - 4;
  int low = z ^ t;
  for (auto a : {pair<int, int>{0x60, 0x66},
                 {0x600, 0x6600},
                 {0x220, 0x330},
                 {0x440, 0xcc0}}) {
    if ((t & a.first) == a.first && !(low & a.second))
      res -= 2;
  }
  return res;
}

void load() {
  ifstream input("rank.txt");
  input >> gain[0] >> gain[1];
  for (I v : gain)
    assert(input && -1000000000000LL < v && v < 1000000000000LL && v % 4 == 0);

  for (I &v : price) {
    input >> v;
    assert(input && v >= 0 && v < 1000000000000LL);
  }
  areas::load(input);
}
I bonus(int z, int r, int l, int p, int q) {
  I a = (z & 0x660) ? gain[1] : (z == r ? 0 : gain[0]);
  int j = 0;
  for (int v : {z, r, l, p, q})
    a += price[j++] * rank4(z, v);
  return a + areas::bonus(z, r, l, p, q);
}
} // namespace nerve
