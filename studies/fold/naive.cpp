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
  vector<int> q{s};
  g[s / (w + 2)][s % (w + 2)] = '.';
  int D = 0, T = 0, r = 0, last = 0;
  for (int i = 0; i < (int)q.size(); D++) {
    int e = q.size();
    last = e - i;
    if (T < last) {
      T = last;
      r = D;
    }
    for (; i < e; i++)
      for (int z : {1, -1, w + 2, -w - 2}) {
        int v = q[i] + z;
        auto &c = g[v / (w + 2)][v % (w + 2)];
        if (c == '#')
          q.push_back(v), c = '.';
      }
  }
  cout << "unreached " << n - q.size() << " reached " << q.size() << " ";
  cout << h << " " << w << " area " << h * w << " T " << T << " at round "
       << r + 1 << " last " << last << " rounds " << D << " ratio "
       << setprecision(13) << T / (1. * h * w) << endl;
}
