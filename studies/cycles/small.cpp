// Exhaustively compare global graph counts with the local formula.
// There are 3^12 pairs of nested sets on a 3 by 4 lattice.
#include <bits/stdc++.h>
using namespace std;
using I = long long;
#include "prefix.h"

// Verify the remaining faces directly by filling the missing points in
// the original (unrotated) square grid, using all eight neighbours.
int holes8(int t, const bool included[4][5]) {
  // A point (i,j) maps to (i+j,i-j), with a one-cell clear frame.
  constexpr int side = 10;
  bool used[side * side] = {};
  auto occupy = [&](int row, int col) {
    assert(0 < row && row + 1 < side && 0 < col && col + 1 < side);
    used[row * side + col] = true;
  };
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 4; j++)
      if ((t >> (4 * i + j)) & 1)
        occupy(i + j + 2, i - j + 5);
  for (int i = 0; i <= 3; i++)
    for (int j = 0; j <= 4; j++)
      if (included[i][j])
        occupy(i + j + 1, i - j + 5);
  int components = 0, queue[side * side];
  for (int u = 0; u < side * side; ++u)
    if (!used[u]) {
      ++components;
      used[u] = true;
      queue[0] = u;
      int tail = 1;
      for (int head = 0; head < tail; ++head) {
        int v = queue[head];
        for (int i = max(0, v / side - 1); i <= min(side - 1, v / side + 1); i++)
          for (int j = max(0, v % side - 1); j <= min(side - 1, v % side + 1); j++) {
            int x = side * i + j;
            if (!used[x]) {
              used[x] = true;
              queue[tail++] = x;
            }
          }
      }
    }
  return components - 1; // the frame belongs to the unique infinite component
}

int main() {
  constexpr int h = 3, w = 4, n = h * w;
  int cases = 0, connected = 0, tight = 0, holes = 0;
  for (int z = 0; z < (1 << n); z++)
    for (int t = z;; t = (t - 1) & z) {
      auto bit = [](int i, int j) {
        return 0 <= i && i < h && 0 <= j && j < w ? 1 << (w * i + j) : 0;
      };
      int parent[n];
      iota(parent, parent + n, 0);
      auto root = [&](int x) {
        while (parent[x] != x)
          x = parent[x];
        return x;
      };
      int count = __builtin_popcount(t), comps = count, edges = 0, faces = 0;
      bool included[h + 1][w + 1] = {};
      I total = 0;
      for (int i = 0; i <= h; i++)
        for (int j = 0; j <= w; j++) {
          int a = bit(i - 1, j - 1) | bit(i - 1, j) | bit(i, j - 1) | bit(i, j);
          if ((a & t) && !(a & (z ^ t))) {
            included[i][j] = true;
            faces++;
            edges += __builtin_popcount(a & t);
            int p = __builtin_ctz(a & t);
            for (int k = a & t; k; k &= k - 1) {
              int q = root(__builtin_ctz(k)), r = root(p);
              if (q != r)
                parent[q] = r, comps--;
            }
          }
          int zz = 0, tt = 0;
          for (int u = 0; u < 4; u++)
            for (int v = 0; v < 4; v++) {
              int b = bit(i + u - 2, j + v - 2), m = 1 << (4 * u + v);
              if (z & b)
                zz |= m;
              if (t & b)
                tt |= m;
            }
          total += nerve::rank4(zz, tt);
        }
      int squares = 0;
      for (int i = 0; i < h; i++)
        for (int j = 0; j < w; j++)
          if (t & bit(i, j)) {
            if ((t & bit(i + 1, j)) && included[i + 1][j] &&
                included[i + 1][j + 1])
              squares++;
            if ((t & bit(i, j + 1)) && included[i][j + 1] &&
                included[i + 1][j + 1])
              squares++;
          }
      assert(total == 4LL * (edges - count - faces - squares));
      assert(total >= -4LL * comps);
      int h8 = holes8(t, included);
      assert(total == 4LL * (h8 - comps));
      holes += h8;
      if (comps == 1)
        connected++, tight += (total == -4);
      cases++;
      if (!t)
        break;
    }
  assert(cases == 531441);
  cout << "nested sets " << cases << " connected " << connected << " tight "
       << tight << " holes " << holes << endl;
}
