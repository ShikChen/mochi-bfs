#pragma once
#include "features.h"
#include <fstream>
// For each mixed region count the signed contribution of one face.
// A point belongs if some nearby label is at least j or its marked
// distance is <= t. Coefficients are precomputed independently.
struct Mixed {
  S weight[9][10];
  S value[10000][176];
  int state;
  void load() {
    ifstream f("mix.txt");
    for (int j = 0; j < 9; j++)
      for (int t = 0; t < 10; t++) {
        auto &v = weight[j][t];
        f >> v;
        assert(f && v >= 0 && v <= 1000000000);
        if (v)
          cout << "mixed level " << j + 1 << " radius " << t << " weight " << v
               << endl;
      }
    for (int a = 0; a < 10000; a++)
      for (int m = 0; m <= 10; m++)
        for (int mask = 1; mask < 16; mask++) {
          S total = 0;
          for (int j = 0; j < 9; j++)
            for (int t = 0; t < 10; t++) {
              if (!weight[j][t] || m < t)
                continue;
              int b = (m == t ? mask : 0);
              int temp = a;
              for (int y = 0; y < 4; y++) {
                if (temp % 10 >= j + 1)
                  b |= 1 << y;
                temp /= 10;
              }
              int q = -__builtin_popcount(b) - 4 * (b == 15);
              for (int r : {3, 5, 10, 12})
                if ((b & r) == r)
                  q += 2;
              total += q * weight[j][t];
            }
          value[a][16 * m + mask] = total;
        }
  }
  void prepare(const Grid &g) {
    state = 0;
    for (int i = 3; i >= 0; i--) {
      int high = 0;
      for (int u = dx[i]; u <= dx[i] + 2; u++)
        for (int v = dy[i]; v <= dy[i] + 2; v++)
          high = max(high, g.g[u][v]);
      state = 10 * state + high;
    }
  }
  S get(const int *h) const {
    int m = *min_element(h, h + 4), mask = 0;
    for (int i = 0; i < 4; i++)
      if (h[i] == m)
        mask |= 1 << i;
    return value[state][16 * m + mask];
  }
} mixed;
