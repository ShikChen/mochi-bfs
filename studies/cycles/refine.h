// Conditional costs at ages 7 and 9. The sets m,r,l,p,q are nested
// neighborhoods at ages 3,5,7,9,11. A mask sum in radix d+1 encodes membership
// in d nested sets.
namespace fine {
int six[256], five[256], nbr[4][65536];
I val[1679616][5];
const int cell[] = {5, 6, 9, 10};
bool visible[16][1953125];
int outside[16][65536], power5[9];
void prep() {
  power5[0] = 1;
  for (int i = 1; i < 9; i++)
    power5[i] = 5 * power5[i - 1];
  for (int i = 0; i < 16; i++)
    for (int z = 1; z < 65536; z++) {
      int j = __builtin_ctz(z), x = j / 4 - i / 4, y = j % 4 - i % 4;
      outside[i][z] = outside[i][z & (z - 1)] +
                      (max(abs(x), abs(y)) < 2 ? power5[x * 3 + y + 4] : 0);
    }
}
void record(int m, int r, int l, int p, int t) {
  int code = (1 + t) * power5[4];
  for (int i = 0; i < 8; i++)
    code += power5[i + (i >= 4)] *
            (((m >> i) & 1) + ((r >> i) & 1) + ((l >> i) & 1) + ((p >> i) & 1));
  for (int i = 0; i < 16; i++) {
    int w = 0;
    for (int j = 0; j < 9; j++) {
      int x = i / 4 + j / 3 - 1, y = i % 4 + j % 3 - 1;
      if (0 <= x && x < 4 && 0 <= y && y < 4)
        w += power5[j] * (code / power5[j] % 5);
    }
    visible[i][w] = true;
  }
}
bool allowed(int z, int r, int l, int p) {
  for (int u = z & 0xf99f; u; u &= u - 1) {
    int i = __builtin_ctz(u);
    int w = outside[i][z] + outside[i][r] + outside[i][l] + outside[i][p];
    if (!visible[i][w])
      return false;
  }
  return true;
}
I conditioned[65536][2];
void update(int m, int r, int g, int tip, I v) {
  int k = syncwin::base4[m] + syncwin::base4[r] + syncwin::base4[g];
  conditioned[k][tip] = min(conditioned[k][tip], v);
}
I table2[390625][3];
int key4(int l, int p, int q, int g) {
  return five[l] + five[p] + five[q] + five[g];
}
void tip2(int l, int p, int g, int e, I v) {
  int free = p & ~touched(e);
  for (int q = free;; q = (q - 1) & free) {
    auto &x = table2[key4(l, p, q, g)][0];
    x = min(x, v);
    if (!q)
      break;
  }
}
void main2(int l, int p, int g, int e, I v, I sub) {
  int free = p & ~touched(e);
  for (int q = free;; q = (q - 1) & free) {
    if (e ? !(q & ~g) : !(g & ~q)) {
      I next = conditioned[syncwin::base4[p] + syncwin::base4[q] +
                           syncwin::base4[g]][e != 0];
      if (next < INF) {
        assert(next >= sub);
        auto &x = table2[key4(l, p, q, g)][e ? 1 : 2];
        x = min(x, v + next - sub);
      }
    }
    if (!q)
      break;
  }
}
map<int, Mean> avg;
void flush7() {
  for (auto &it : avg) {
    int mask = it.first >> 5, tied = 0, t = 2 + (it.first >> 4 & 1);
    for (int q = mask; q; q /= 6)
      tied += (q % 6 == t + 1);
    I value = it.second.floor_mean(tied);
    if (value == INF)
      continue;
    val[mask][t] = min(val[mask][t], value);
  }
  cout << "age 7 and 9 averages " << avg.size() << endl;
}
void init() {
  for (auto &a : conditioned)
    for (I &v : a)
      v = INF;
  for (auto &a : table2)
    for (I &v : a)
      v = INF;
  prep();
  for (auto &a : val)
    for (I &x : a)
      x = INF;
  for (int i = 1; i < 256; i++) {
    five[i] = 5 * five[i / 2] + (i & 1);
    six[i] = 6 * six[i / 2] + (i & 1);
  }
  for (int i = 0; i < 4; i++)
    for (int z = 1; z < 65536; z++)
      nbr[i][z] = six[mask_at(z, i / 2 + 1, i % 2 + 1)];
}
void insert(int m, int r, int l, int g, int lev, int b, I cost) {
  int index = six[m] + six[r] + six[l];
  int free = l & ~touched(b);
  if (lev == 2 && b)
    free &= g;
  for (int p = free;; p = (p - 1) & free) {
    bool marked = false;
    for (int q = p;; q = (q - 1) & p) {
      int pos = index + six[p] + six[q];
      if (lev < 2) {
        val[pos][lev] = min(val[pos][lev], cost);
        marked = true;
      } else
        for (int t = (b ? 2 : 3); t <= (b ? 2 : 4); t++) {
          int younger = t == 2 ? l : t == 3 ? p : q;
          int older = t == 2 ? p : q;
          if ((g & ~younger) || (t < 4 && (older & ~g)))
            continue;
          bool ok = false;
          for (int a : F)
            if ((a & older & g) && !(a & (m ^ younger)))
              ok = true;
          if (!ok)
            continue;
          I exact = table2[key4(l, p, q, g)][t - 2];
          if (exact == INF)
            continue;
          I sub = dp[0][l][g][b != 0];
          assert(exact >= sub);
          I v = cost + exact - sub;
          marked = true;
          if (t == 4)
            val[pos][t] = min(val[pos][t], v);
          else
            avg[pos * 32 + 16 * (t - 2) + b].add(
                __builtin_popcount(younger ^ older),
                __builtin_popcount(g ^ older), v);
        }
      if (!q)
        break;
    }
    if (marked)
      record(m, r, l, p, lev + (lev == 2 && !b));
    if (!p)
      break;
  }
}
I refine(int z, int r, int l, int p, int q) {
  I d = 0;
  for (int i = 0; i < 4; i++)
    if (z >> cell[i] & 1) {
      int k = cell[i], lev = ((r >> k) & 1) + ((l >> k) & 1);
      int w = nbr[i][z] + nbr[i][r] + nbr[i][l] + nbr[i][p] + nbr[i][q];
      I v = val[w][lev + ((p >> k) & 1) + ((q >> k) & 1)];
      if (v == INF)
        return INF;
      I a = syncwin::tab[syncwin::mask[i][z] + syncwin::mask[i][r] +
                         syncwin::mask[i][l]][lev];
      assert(a <= v);
      d += v - a;
    }
  return d;
}
} // namespace fine
