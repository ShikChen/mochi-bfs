#include <bits/stdc++.h>
using namespace std;
using I = long long;
#include "areas.h"
int loc[65536][5][5];
bool connected(int z) {
  int u = z & -z;
  while (1) {
    int v = u | ((u & 0x7777) << 1) | ((u & 0xeeee) >> 1);
    v = (v | (v << 4) | (v >> 4)) & z;
    if (u == v)
      return u == z;
    u = v;
  }
}
int main() {
  int count = 0, strict = 0;
  I saved = 0, holes = 0;
  for (int m = 0; m < 65536; m++)
    for (int i = 1; i <= 4; i++)
      for (int j = i; j <= 4; j++)
        loc[m][i][j] = areas::f(m, i, j);
  for (int x = 1; x < 65536; x++) {
    if (!connected(x))
      continue;
    count++;
    int f[15][15] = {};
    for (int a = 1; a <= 12; a++) {
      unsigned rows[18] = {};
      for (int p = x; p; p &= p - 1) {
        int b = __builtin_ctz(p);
        for (int i = b / 4; i < b / 4 + a; i++)
          rows[i] |= 1U << (b % 4);
      }
      for (int b = 1; b <= 12; b++) {
        for (auto &v : rows) {
          f[a][b] += __builtin_popcount(v);
          v |= v << 1;
        }
        if (a > 1 && b > 1)
          assert(f[a][b] - f[a - 1][b] - f[a][b - 1] + f[a - 1][b - 1] <= 1);
      }
    }
    int sums[5][5] = {};
    // Evaluate all translated 4x4 windows that can meet x.
    for (int top = -3; top <= 3; top++)
      for (int left = -3; left <= 3; left++) {
        int m = 0;
        for (int p = x; p; p &= p - 1) {
          int b = __builtin_ctz(p), r = b / 4 - top, c = b % 4 - left;
          if (0 <= r && r < 4 && 0 <= c && c < 4)
            m |= 1 << (4 * r + c);
        }
        for (int i = 1; i <= 4; i++)
          for (int j = i; j <= 4; j++)
            sums[i][j] += loc[m][i][j];
      }
    for (int a = 1; a <= 4; a++)
      for (int b = a; b <= 4; b++)
        assert(sums[a][b] == 4 * (f[a][b] + f[b][a]));
    for (int a = 1; a <= 3; a++)
      for (int b = 1; b <= 3; b++) {
        // Count holes directly using four-neighbour flood fill on absent cells.
        bool seen[8][8] = {};
        for (int p = x; p; p &= p - 1) {
          int v = __builtin_ctz(p);
          for (int i = 1; i <= a; i++)
            for (int j = 1; j <= b; j++)
              seen[v / 4 + i][v % 4 + j] = true;
        }
        int h = -1;
        for (int i = 0; i < 8; i++)
          for (int j = 0; j < 8; j++)
            if (!seen[i][j]) {
              ++h;
              int q[64] = {8 * i + j};
              seen[i][j] = true;
              int tail = 1;
              for (int p = 0; p < tail; p++) {
                int r = q[p] / 8, c = q[p] % 8;
                for (auto d :
                     {pair<int, int>{0, 1}, {0, -1}, {-1, 0}, {1, 0}}) {
                  int u = r + d.first, v = c + d.second;
                  if (0 <= u && u < 8 && 0 <= v && v < 8 && !seen[u][v]) {
                    seen[u][v] = true;
                    q[tail++] = u * 8 + v;
                  }
                }
              }
            }
        assert(f[a + 1][b + 1] - f[a + 1][b] - f[a][b + 1] + f[a][b] == 1 - h);
        holes += h;
      }
    for (int i = 2; i < 12; i++)
      assert(f[i + 1][i + 1] - 2 * f[i][i] + f[i - 1][i - 1] <= 2);
    for (int i = 4; i <= 12; i++) {
      int upper = f[4][4] + (i - 4) * (2 * f[4][4] - f[4][3] - f[3][4]) +
                  (i - 4) * (i - 4);
      int old = f[2][2] + (i - 2) * (f[2][2] - f[1][1]) + (i - 2) * (i - 1);
      assert(f[i][i] <= upper && upper <= old);
      if (i == 12) {
        saved += old - upper;
        strict += upper < old;
      }
    }
  }
  cout << "connected " << count << " strict at 12 " << strict << " holes "
       << holes << " total saving " << saved << endl;
}
