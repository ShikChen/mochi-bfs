#include <bits/stdc++.h>
using namespace std;
int main() {
  int h, w, s = -1;
  cin >> h >> w;
  vector<string> g(h + 2, string(w + 2, '.'));
  int n = 0;
  for (int i = 1; i <= h; i++) {
    string row;
    cin >> row;
    assert((int)row.size() == w);
    g[i] = "." + row + ".";
    for (int j = 1; j <= w; j++) {
      char c = g[i][j];
      assert(c == '#' || c == '.' || c == 'S');
      if (c == 'S') {
        assert(s == -1);
        s = i * (w + 2) + j;
      }
      n += c != '.';
    }
  }
  assert(s > 0);
  deque<int> q{s};
  int reached = 0;
  g[s / (w + 2)][s % (w + 2)] = '.';
  int D = 0, T = 0, r = 0, last = 0;
  for (; !q.empty(); D++) {
    last = q.size();
    reached += last;
    if (T < last) {
      T = last;
      r = D;
    }
    for (int count = last; count > 0; --count) {
      int u = q.front();
      q.pop_front();
      for (int z : {1, -1, w + 2, -w - 2}) {
        int v = u + z;
        auto &c = g[v / (w + 2)][v % (w + 2)];
        if (c == '#')
          q.push_back(v), c = '.';
      }
    }
  }
  cout << "unreached " << n - reached << " reached " << reached << " ";
  cout << h << " " << w << " area " << h * w << " T " << T << " at round "
       << r + 1 << " last " << last << " rounds " << D << " ratio "
       << setprecision(13) << T / (1. * h * w) << endl;
}
