// This program discards all clock and gate requirements. Its pack scores
// apply only to the numerical relaxation, not to the physical grid.
#ifdef NDEBUG
#error Assertions must be enabled
#endif
#include <bits/stdc++.h>
using namespace std;
using I = long long;
using Z = __int128_t;
constexpr int T = 1 << 18, N = 8 * T;
constexpr I q = 100000, scale = 100000000, root2lo = 141421356;

int main() {
  assert(Z(root2lo) * root2lo < 2 * Z(scale) * scale);
  int R = 1;
  while (5 * R * R <= 16 * N)
    ++R;
  R += 4;
  vector<tuple<int, int, int>> states;
  for (int x = 11; x < R; x += 2)
    for (int y = 9; y < R && x * y <= N; ++y)
      if (8 * x >= 5 * y && 5 * x <= 16 * y)
        states.emplace_back(x * y, x, y);
  sort(states.begin(), states.end());
  for (auto [tag, p, x0, y0, minscore] : vector<tuple<string, I, int, int, I>>{
           {"pivot", 20282, 465, 331, 248430},
           {"wide", 20289, 1361, 997, 2198462},
           {"minus", 20289, 1361, 997, 2198462},
           {"all", 20334, 1239, 852, 1713694}}) {
    vector<vector<int>> dp(R, vector<int>(R));
    int count;
    string input;
    cin >> input >> count;
    assert(cin && input == tag && count > 0);
    for (int i = 0; i < count; ++i) {
      int x, y, n;
      cin >> x >> y >> n;
      assert(cin && x >= 11 && x % 2 && y >= 9 && x * y < T && 8 * x >= 5 * y &&
             5 * x <= 16 * y);
      assert(x < R && y < R && n > 0 && n <= x * y);
      dp[y][x] = max(dp[y][x], n);
    }
    int checked = 0;
    for (auto [P, x, y] : states) {
      int a = (x - 1) / 2, b = a + 1;
      int &n = dp[y][x];
      if (a >= 9) {
        int lo =
            max({11, (5 * a + 7) / 8, 2 * y - (16 * b) / 5, 2 * y - R + 1}) | 1;
        int hi = min({R - 1, 2 * y - 11, 16 * a / 5, 2 * y - (5 * b + 7) / 8});
        for (int u = lo; u <= hi; u += 2) {
          int v = 2 * y - u;
          int L = dp[a][u], M = dp[b][v];
          if (L && M)
            n = max(n, L + M);
        }
      }
      // At (19,14) only the pair (11,9)+(17,10) yields 54.
      if ((tag == "minus" || tag == "all") && x == 19 && y == 14) {
        assert(n == 54);
        if (tag == "minus")
          n = 53;
      }
      if (n && P >= T) {
        // Lower bound for 64*p*scale*E, replacing sqrt(2) by a smaller
        // rational.
        Z num =
            (64 * (Z(p) * P - Z(q) * n) - Z(p) * (x * x + 2 * y * y + 512)) *
                scale +
            Z(p) * (2 * P - 32) * root2lo;
        assert(num >= 0);
        ++checked;
      }
    }
    assert(checked);
    cout << tag << " states " << count << " checked on [T,8T] " << checked
         << " cap " << p << "/" << q << endl;
    I total = 0;
    for (int m = 0; m < 8; m++) {
      int x = x0 - 2 * (m & 1), y = y0 - ((m >> 1) & 1) - (m >> 2);
      int f = dp[y][x];
      assert(x * y <= N && f > 0);
      cout << f << " ";
      total += f;
    }
    I den = 8LL * (x0 - 1) * (y0 - 1);
    assert(total == minscore);
    cout << "relaxed pack " << total << "/" << den << endl;
    if (tag == "all")
      assert(total * 100000 > 20332 * den);

    // Recover a concrete choice of maximum trees. Break ties by the smallest
    // possible left width and split whenever the maximum can be obtained by a
    // split.
    if (tag == "all") {
      map<pair<int, int>, I> counts;
      for (int m = 0; m < 8; m++)
        counts[{x0 - 2 * (m & 1), y0 - __builtin_popcount(m >> 1)}]++;
      for (auto it = states.rbegin(); it != states.rend(); it++) {
        auto [size, x, y] = *it;
        if (!counts.count({x, y}))
          continue;
        I mult = counts.at({x, y});
        int a = (x - 1) / 2, b = a + 1;
        if (a < 9)
          continue;
        for (int u = max(11, 2 * y - R + 1) | 1; u < min(R, 2 * y - 10);
             u += 2) {
          if (dp[a][u] && dp[b][2 * y - u] &&
              dp[a][u] + dp[b][2 * y - u] == dp[y][x]) {
            counts[{u, a}] += mult;
            counts[{2 * y - u, b}] += mult;
            break;
          }
        }
      }
      cout << "Uses of 54 at (19,14): " << counts.at({19, 14}) << endl;
      assert(counts.at({19, 14}) == 8416);
    }
  }
}
