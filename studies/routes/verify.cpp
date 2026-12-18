#include "features.h"
#include <fstream>
#include <limits>
#ifdef NDEBUG
#error This checker requires assertions
#endif

// Check all rows in one pass. A nonzero priority denotes a signed
// coefficient larger than all later priorities and ordinary fees combined.
struct Price {
  int order = 0;
  S value = 0;
};
struct Check {
  S scale, unit, Ulimit;
  vector<Price> prices;
  S ordinary = 0, prioritized = 0, worst = std::numeric_limits<S>::min();
  S corners = 0, near = 0;
  void read(size_t n) {
    ifstream f("strip.bin", ios::binary);
    f >> scale >> unit >> Ulimit;
    for (S &t : weights) {
      f >> t;
      assert(t >= 0 && t <= scale);
    }
    init_tables();
    assert(f && f.get() == '\n');
    assert(scale == 1000000000 && unit > 0 && unit <= scale);
    assert(Ulimit >= 0 && Ulimit <= scale);
    prices.resize(n);
    for (size_t i = 1; i < n; i++) {
      int v = f.get();
      assert(v >= 0);
      if (v >= 128)
        v -= 256;
      if (abs(v) <= 116)
        prices[i].value = v * unit;
      else if (v == -128) {
        S a = 0;
        for (int b = 0; b < 4; b++) {
          int byte = f.get();
          assert(byte >= 0);
          a += S(byte) << (8 * b);
        }
        if (a >= (S(1) << 31))
          a -= S(1) << 32;
        prices[i].value = a;
      } else {
        assert(abs(v) <= 126);
        prices[i].order = (v > 0 ? 1 : -1) * (abs(v) - 116);
      }
    }
    assert(f.get() == EOF);
  }
  void operator()(const Grid &g, int *id) {
    int plus = 11, minus = 11;
    S value = 0;
    for (int t = 0; t < 4; t++) {
      int k = id[t], s = k < 0 ? -1 : 1;
      Price p = prices.at(abs(k));
      value += p.value * s;
      int priority = s * p.order;
      if (priority > 0)
        plus = min(plus, priority);
      if (priority < 0)
        minus = min(minus, -priority);
    }
    if (plus < 11 || minus < 11) {
      assert(plus < minus);
      prioritized++;
      return;
    }
    ordinary++;

    int C = (g.occupied & inside) != 0;
    int T = g.target();
    assert(C + T <= 1);
    int Y = C + T;
    corners += T;
    near += C;
    S cost = T * scale + charge(g, Y) - value;
    worst = max(worst, cost);
    if (cost > Ulimit) {
      cerr << "Bad window " << g.full() << " value " << cost << endl;
      for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 4; j++)
          cerr << g.g[i][j];
        cerr << endl;
      }
      assert(false);
    }
  }
};
int main() {
  Catalogue c;
  c.build();
  Check test;
  test.read(c.keys.size());
  c.enumerate([&](const Grid &g, int *id) { test(g, id); });
  cout << "scale " << test.scale << endl;
  for (int i = 0; i < features; i++)
    if (weights[i])
      cout << "level " << i / stride + 1 << " term " << i % stride << " weight "
           << weights[i] << endl;
  cout << "priority " << test.prioritized << " ordinary " << test.ordinary
       << endl;
  cout << "terminal " << test.corners << " adjacent " << test.near << endl;
  cout << "worst " << test.worst << " claimed " << test.Ulimit << endl;
  cout << "upper " << test.Ulimit << "/" << 2 * test.scale << endl;
}
