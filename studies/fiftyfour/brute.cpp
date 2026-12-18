// Independent enumeration in the original four-neighbour lattice.
// Inputs: h,w,root. Outputs: #boards, then best layer sizes for odd D=3..31.
#include <bits/stdc++.h>
using namespace std;
using U = uint32_t;
int main(int argc, char **argv) {
  if (argc != 4)
    return 2;
  int h = atoi(argv[1]), w = atoi(argv[2]), root = atoi(argv[3]);
  int W = 2 * h + 2, B = 2 * root + 2, C = 2 * (w - root);
  vector<pair<int, int>> p{{0, 0}, {0, 1}, {1, 1}};
  for (int i = 1; i < W; i++)
    for (int j = 1 - B; j < C; j++) {
      if ((i - j) % 2 || (i <= 2 && j <= 2))
        continue;
      p.emplace_back((i + j) / 2, (i - j) / 2);
    }
  int n = p.size();
  if (n > 28)
    return 2;
  U adj[32] = {};
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++)
      if (abs(p[i].first - p[j].first) + abs(p[i].second - p[j].second) == 1)
        adj[i] |= 1u << j;
  int best[32] = {};
  for (U bits = 7; bits < (1u << n); bits += 8) {
    U cur = 1, unseen = bits ^ 1;
    for (int d = 0; cur; d++) {
      if (d >= 3 && d % 2)
        best[d] = max(best[d], __builtin_popcount(cur));
      U next = 0;
      for (U a = cur; a; a &= a - 1)
        next |= adj[__builtin_ctz(a)];
      cur = next & unseen;
      unseen ^= cur;
    }
  }
  cout << (1u << (n - 3));
  for (int i = 3; i < 32; i += 2)
    cout << ' ' << best[i];
  cout << endl;
}
