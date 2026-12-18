#include <bits/stdc++.h>
using namespace std;
using U = uint64_t;
int H = 8, W = 12, root = 4, top = 9;
struct F {
  int s, up, down;
};
inline F face(int a, int b, int c, int d, int row, int col) {
  if (row == 0 && col <= root + 1)
    return {};
  int t = max(max(a, b), max(c, d));
  if (!t)
    return {};
  if (t == 1)
    return {1, 0, a + b + c + d == 1 ? 1 : 0};
  int m = min(min(a ? a : 15, b ? b : 15), min(c ? c : 15, d ? d : 15));
  if (t == top && m == top && (a + b + c + d > top))
    return {0, top, 0};
  if (t - m != 1)
    return {};
  return {0, m, ((a == t) + (b == t) + (c == t) + (d == t) == 1) ? t : 0};
}
// On a face containing at least two high nodes and no low node,
// give the first such incidence to up, and further ones to down.
int st(int v, F f) {
  if (f.up == top && (v & 15) == top && (v & 16))
    return 32;
  return v ? ((v % 16 == f.up ? 16 : 0) | (v % 16 == f.down ? 32 : 0)) : 0;
}
// value t and bits if up/down provided
inline bool one(int a, int b, bool up) {
  if (up)
    return !b || b == a || b == a + 1;
  return !b || (a > 1 && b == a - 1) || (a == top && b == top);
}
bool poss(int v, int b, int c) {
  if (!v)
    return true;
  if (v >= 48)
    return true;
  int a = v & 15;
  if (v & 32)
    return one(a, b, 1) || one(a, c, 1);
  if (v & 16)
    return one(a, b, 0) || one(a, c, 0);
  return (one(a, b, 1) && one(a, c, 0)) || (one(a, b, 0) && one(a, c, 1));
}
inline int at(U x, int i) { return x >> (i * 6) & 63; }
inline U put(U x, int i, int v) { return x ^ (U(at(x, i) ^ v) << (i * 6)); }
const U MASK = (1ULL << 54) - 1;
struct Table {
  vector<U> t;
  size_t n = 0;
  static U hashkey(U x) {
    x ^= x >> 30;
    x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x >> 27;
    x *= 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
  }
  void reset(size_t sz = 1 << 16) {
    assert(sz && !(sz & (sz - 1)));
    t.assign(sz, 0);
    n = 0;
  }
  int get(U u) const {
    size_t mask = t.size() - 1;
    for (size_t i = hashkey(u) & mask; t[i]; i = (i + 1) & mask)
      if ((t[i] & MASK) == u)
        return int(t[i] >> 54) - 1;
    return -999;
  }
  void add(U u, int v) {
    size_t mask = t.size() - 1;
    U z = u | (U(v + 1) << 54);
    size_t i = hashkey(u) & mask;
    for (; t[i]; i = (i + 1) & mask)
      if ((t[i] & MASK) == u) {
        t[i] = max(t[i], z);
        return;
      }
    t[i] = z;
    if (++n * 10 >= 7 * t.size()) {
      if (t.size() >= (1 << 25)) {
        cerr << "size abort\n";
        exit(3);
      }
      vector<U> tmp;
      tmp.swap(t);
      reset(tmp.size() * 2);
      for (U x : tmp)
        if (x)
          add(x & MASK, (x >> 54) - 1);
    }
  }
};

int ok[64][16][16];
int viable[64][64][16][16]; // old and next old, new and second next old
void prep() {
  for (int a = 0; a < 64; a++)
    for (int b = 0; b <= 10; b++)
      for (int c = 0; c <= 10; c++)
        ok[a][b][c] = poss(a, b, c);
  for (int a = 0; a < 64; a++)
    for (int b = 0; b < 64; b++)
      for (int c = 0; c <= 10; c++)
        for (int k = 0; k <= 10; k++) {
          if ((a & 15) > 10 || (b & 15) > 10)
            continue;
          for (int d = 0; d <= top; d++) {
            F f = face(a & 15, b & 15, c, d, 1, 0);
            int va = a | st(a, f), vb = b | st(b, f);
            if (va && va < 48)
              continue;
            if (vb && vb < 48) {
              if (vb < 16 || !one(vb & 15, d, vb >= 32) ||
                  !one(vb & 15, k, vb >= 32))
                continue;
            }
            viable[a][b][c][k] |= 1 << d;
          }
        }
}

// Upper bound for suffix gains. Treat all t>=2 as a single, unconstrained
// colour.
int rev;
const int p6[] = {1, 6, 36, 216, 1296, 7776, 46656, 279936, 1679616, 10077696};
signed char *cache[13][9];
inline int col(U v) { return v == 0 ? 0 : (v & 15) == 1 ? 1 + (v >> 4) : 5; }
int suffix(int jj, int i, U x, int h) {
  if (jj > W)
    return 0;
  if (!cache[jj][i])
    cache[jj][i] = (signed char *)calloc(p6[H + 1], 1);
  if (!cache[jj][i] || h < 0 || h >= p6[H + 1])
    abort();
  auto &entry = cache[jj][i][h];
  if (entry)
    return entry - 1;
  int j = rev ? W - 1 - jj : jj;
  int a = at(x, H), b = i == H ? 0 : at(x, i), c = i == 0 ? 0 : at(x, i - 1);
  int mx = i == H || jj == W ? 0 : min(2, max(0, top));
  if (i == 0 && j <= root + 1)
    mx = j == root ? min(2, top) : 0;
  int mn = i == 0 && j == root ? mx : 0;
  int best = -120;
  for (int d = mn; d <= mx; d++) {
    F f = face(a & 15, b & 15, c & 15, d, i, j + rev);
    if (a && (a | st(a, f)) < 48)
      continue;
    int vb = b | st(b, f), vc = c | st(c, f),
        vd = d | st(d, f) |
             (d == 2     ? 48
              : d == top ? 16
                         : 0);
    if (i && !ok[vc][i < 2 ? 0 : at(x, i - 2) & 15][d])
      continue;
    int k = h + (col(vb) - col(a)) * p6[H];
    U u = put(x, H, vb);
    if (i)
      u = put(u, i - 1, vc), k += (col(vc) - col(c)) * p6[i - 1];
    if (i < H)
      u = put(u, i, vd), k += (col(vd) - col(b)) * p6[i];
    int val = suffix(jj + (i == H), i == H ? 0 : i + 1, u, k);
    if (val >= 0)
      best = max(best, f.s + val);
  }
  entry = best + 1;
  return best;
}
inline int upper(int jj, int i, U x) {
  U u = 0;
  int h = 0;
  for (int k = 0; k <= H; k++) {
    int v = at(x, k);
    if ((v & 15) >= 2)
      v = 50;
    u |= U(v) << (6 * k);
    h += col(v) * p6[k];
  }
  return suffix(jj, i, u, h);
}

// Retain only information common to all refinements of the same board.
// At k-1 an up flag could be gained by merging high labels. Ignore it.
U norm(U x, int k) {
  U y = 0;
  for (int q = 0; q <= H; q++) {
    int v = at(x, q);
    if ((v & 15) >= k)
      v = k;
    else if ((v & 15) == k - 1)
      v &= 47;
    y |= U(v) << (q * 6);
  }
  return y;
}
void save(string filename, const Table &t) {
  FILE *f = fopen(filename.c_str(), "wb");
  if (!f)
    abort();
  if (fwrite(&t.n, sizeof(size_t), 1, f) != 1)
    abort();
  vector<U> data;
  data.reserve(t.n);
  for (U x : t.t)
    if (x)
      data.push_back(x);
  if (fwrite(data.data(), sizeof(U), data.size(), f) != data.size() ||
      fclose(f))
    abort();
}
void load(string filename, Table &t, bool dict) {
  FILE *f = fopen(filename.c_str(), "rb");
  size_t n;
  if (!f || fread(&n, sizeof(size_t), 1, f) != 1)
    abort();
  vector<U> data(n);
  if (fread(data.data(), sizeof(U), n, f) != n || fclose(f))
    abort();
  if (dict) {
    t.reset();
    for (U x : data)
      t.add(x & MASK, int(x >> 54) - 1);
  } else {
    t.t.swap(data);
    t.n = n;
  }
}

// Use via certify.py in a fresh directory. The next pass reads the maps
// saved by the preceding one for the same root and threshold.
int main(int argc, char **argv) {
  if (argc > 1)
    root = atoi(argv[1]);
  if (argc > 2)
    top = atoi(argv[2]);
  rev = argc > 3 ? atoi(argv[3]) : false;
  if (argc != 5 || root < 3 || root > 8 || top < 3 || top > 10 || rev != 0)
    return 2;
  prep();
  int goal = atoi(argv[4]);
  Table A, B;
  A.reset();
  B.reset();
  A.add(0, 0);
  Table tail, filter, proj;
  tail.reset();
  tail.add(0, 0);
  int count = (W + 1) * (H + 1);
  for (int z = 0; z < 2 * count; z++) {
    bool back = z >= count;
    int p = back ? 2 * count - 1 - z : z;
    int jj = p / (H + 1), i = p % (H + 1);
    string file = "layer" + to_string(p);
    if (back) {
      load(file, A, false);
      proj.reset();
    } else {
      if (top > 3)
        load("map" + to_string(top - 1) + "_" + to_string(p), filter, true);
      save(file, A);
    }
    int j = rev ? W - jj - 1 : jj;
    B.reset(back ? 1 << 12 : max(1 << 16, int(A.t.size()) / 2));
    int high = 0;
    int mx = (i == H || jj == W) ? 0 : top;
    mx = max(0, mx);
    if (i == 0 && j <= root + 1)
      mx = j == root ? top : 0;
    int mn = i == 0 && j == root ? top : 0;
    // viabilities for the current set of adjacent free faces
    for (U packed : A.t)
      if (packed) {
        int v = (packed >> 54) - 1;
        U x = packed & MASK;
        if (!back) {
          if (top == 3) {
            if (v + upper(jj, i, x) < goal)
              continue;
          } else if (v + filter.get(norm(x, top - 1)) < goal)
            continue;
        }
        U orig = x;
        int comps[9] = {}, present = 0;
        for (int q = 0; q <= H; q++) {
          int m = at(x, q) & 15;
          if (m >= top) {
            comps[q] = m;
            present |= 1 << m;
            x = put(x, q, (at(x, q) & 48) | top);
          }
        }
        int a = at(x, H), b = i == H ? 0 : at(x, i),
            c = i == 0 ? 0 : at(x, i - 1);
        int e = i >= H - 1 ? 0 : (at(x, i + 1) & 15);
        int mask = ((1 << (mx + 1)) - (1 << mn));
        // Once past the root, an empty high frontier closes the component.
        if ((rev ? j < root : j > root) && !present)
          mask &= ~(1 << top);
        if (i > 0)
          mask &= viable[a][b][c & 15][e];
        while (mask) {
          int d = __builtin_ctz(mask);
          mask &= mask - 1;
          F f = face(a & 15, b & 15, c & 15, d, i, j + rev);
          if (a && (a | st(a, f)) < 48)
            continue;
          int vb = b | st(b, f), vc = c | st(c, f),
              vd = d | st(d, f) | (d == top && i == 0 && j == root ? 16 : 0);
          if (i && !ok[vc][i < 2 ? 0 : at(x, i - 2) & 15][d])
            continue;
          if (i < H) {
            int e2 = (i >= H - 2 ? 0 : (at(x, i + 2) & 15));
            int nx = i == H - 1 ? 0 : top;
            if (jj == W)
              nx = 0;
            if (!(viable[vb][(i == H - 1 ? 0 : at(x, i + 1))][d][e2] &
                  ((1 << (nx + 1)) - 1)))
              continue;
          }
          U u = put(x, H, vb);
          if (i)
            u = put(u, i - 1, vc);
          if (i < H)
            u = put(u, i, vd);
          // High components are joined through every pure high face.
          // Normalise the partition in frontier order after forgetting A.
          int A = comps[H], D = d == top ? 15 : 0, C = i ? comps[i - 1] : 0,
              L = i < H ? comps[i] : 0;
          int unionbits = f.up == top
                              ? ((1 << A) | (1 << D) | (1 << C) | (1 << L)) & ~1
                              : 0;
          int seen = 0, next = top, mp[16] = {};
          for (int q = 0; q <= H; q++) {
            int cc = q == H ? L : q == i ? D : comps[q];
            if (!cc)
              continue;
            if (unionbits & (1 << cc)) {
              seen |= unionbits;
              cc = 15;
            } else
              seen |= 1 << cc;
            if (!mp[cc])
              mp[cc] = next++;
            if (next > 15)
              abort();
            u = put(u, q, (at(u, q) & 48) | mp[cc]);
          }
          if (A && !(seen & (1 << A)) && (seen || (rev ? j > root : j < root)))
            continue;
          // Reverse scan computes a continuation value only where the
          // best prefix plus some suffix reaches the requested threshold.
          if (back) {
            int cost = tail.get(u) + f.s;
            if (cost + v >= goal) {
              B.add(orig, cost);
              proj.add(norm(orig, top), cost);
            }
          } else {
            B.add(u, v + f.s);
            high = max(high, v + f.s);
          }
        }
      }
    cerr << p << " " << A.n << " " << B.n << " " << (back ? int(proj.n) : high)
         << endl;
    if (back) {
      save("map" + to_string(top) + "_" + to_string(p), proj);
      swap(tail, B);
    } else {
      swap(A, B);
      if (p + 1 == count) {
        int val = A.n ? int(A.t[0] >> 54) - 1 : 0;
        cout << val << endl;
        if (val < goal)
          return 0;
      }
    }
  }
  cout << tail.get(0) << endl;
}
