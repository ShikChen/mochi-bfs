#include <bits/stdc++.h>
#ifdef NDEBUG
#error Assertions must be enabled
#endif
using namespace std;
/* Reconstruct in ordinary x,y coordinates and run an ordinary four-neighbour
 * BFS. A and B are the half widths in the (u,v) coordinates. */
constexpr int A = 2304, B = 3072, D = 7633, T = 2840036;
constexpr int C = (A + B) / 2 + 2, W = 2 * C + 1;
constexpr int moves[] = {1, -1, W, -W};
using Grid = vector<int16_t>;
int at(int u, int v) {
  assert(abs(u) <= A && abs(v) <= B && (u - v) % 2 == 0);
  return (C + (u - v) / 2) * W + C + (u + v) / 2;
}
// -1 for a cell outside the eight optional rectangles
int band(int u, int v) {
  int x = abs(u), y = abs(v);
  if (x >= A - 38 && x < A && y >= 44 && y <= B - 44)
    return 2 * (u > 0) + (v > 0);
  if (y >= B - 38 && y < B && x >= 44 && x <= A - 44)
    return 4 + 2 * (v > 0) + (u > 0);
  return -1;
}
int solve(Grid &board, int goal) {
  vector<int> todo;
  int root = at(-A, 0);
  assert(board[root] == -2);
  board[root] = D;
  todo.push_back(root);
  for (size_t i = 0; i < todo.size(); i++) {
    int p = todo[i];
    for (int d : moves)
      if (board[p + d] == -2) {
        assert(board[p] > 0);
        board[p + d] = board[p] - 1;
        todo.push_back(p + d);
      }
  }
  assert(count(board.begin(), board.end(), -2) == 0);
  int total = count(board.begin(), board.end(), 0);
  assert(total == goal);
  cout << "reachable " << todo.size() << " distance " << D << " last " << total
       << "\n";
  return total;
}
int main(int argc, char **argv) {
  Grid plain(W * W, -1);
  ifstream f("seed.txt");
  int a, b, d, t;
  f >> a >> b >> d >> t;
  assert(f && a == A && b == B && d == D && t == T);
  int exceptions = 0;
  for (int u = -A; u <= A; u++) {
    string line;
    f >> line;
    assert(f && int(line.size()) == B + 1 - (u & 1));
    int v = -B + (u & 1);
    for (char ch : line) {
      assert(ch == '.' || ch == '#');
      if (ch == '#') {
        if (abs(u) > A - 3 || abs(v) > B - 3) {
          assert((u == -A && v == 0) || (u == -A + 1 && v == -1) ||
                 (u == -A + 2 && v == 0));
          exceptions++;
        }
        plain[at(u, v)] = -2;
      }
      v += 2;
    }
  }
  assert(exceptions == 3);
  Grid patched = plain;
  ifstream patch("patch.txt");
  assert(patch);
  int u, v, k, n = 0;
  while (patch >> u >> v >> k) {
    assert(k >= 0 && k < 8 && band(u, v) == k);
    int p = at(u, v);
    assert(plain[p] == patched[p]);
    patched[p] = -3 - patched[p];
    ++n;
  }
  assert(n == 78056);
  solve(plain, T);
  solve(patched, T + 4938);
  if (argc == 2) {
    assert(string(argv[1]) == "--labels");
    for (int r = 0; r < 2; ++r) {
      ofstream g(r ? "dist2" : "dist", ios::binary);
      for (int u = -A; u <= A; ++u) {
        for (int v = -B + (u & 1); v <= B; v += 2) {
          auto value = (r ? patched : plain)[at(u, v)];
          g.write(reinterpret_cast<const char *>(&value), 2);
        }
        if (u & 1)
          g.write("xx", 2);
      }
    }
  }
  int gain[8] = {};
  int diff = 0;
  for (int i = -A; i <= A; i++)
    for (int j = -B + (i & 1); j <= B; j += 2) {
      int p = at(i, j);
      if (plain[p] == patched[p])
        continue;
      int r = band(i, j);
      assert(r >= 0 && max(plain[p], patched[p]) <= 52);
      diff++;
      gain[r] += (patched[p] == 0) - (plain[p] == 0);
    }
  assert(diff == 99713);
  cout << "label changes " << diff << " gains";
  int s = 0;
  for (int x : gain) {
    cout << " " << x;
    s += x;
  }
  cout << "\n";
  assert(gain[0] == gain[1] && s == 4938);
  int tlim = T + s / 2, area = 2 * A * B;
  cout << "lower bound " << tlim << "/" << area << " = " << setprecision(16)
       << 1. * tlim / area << '\n';
}
