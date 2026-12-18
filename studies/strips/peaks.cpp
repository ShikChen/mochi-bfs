// GNU C++17. Pass the side length (1..11) as the only argument.
// stdout is one optimal board, stderr reports the optimum and its distance.
// With no initial estimate, the same exhaustive search remains valid.
#include <bits/stdc++.h>
using namespace std;
using U = __uint128_t;
U mask, leftB, rightB, origin;
int H, W;
long long visits;
inline int pc(U u) {
  return (__builtin_popcountll(u) + __builtin_popcountll(u >> 64));
}
inline U nbs(U x) {
  return (((x & ~leftB) >> 1) | ((x & ~rightB) << 1) | (x << W) | (x >> W)) &
         mask;
}
inline U low(U x) { return x & -x; }
U color;
int best, peakD;
U res, src;
inline void update(U z, U path, int d) {
  int s = pc(z);
  if (!s)
    return;
  if (s > best) {
    if (getenv("VERBOSE") && visits)
      cerr << "gain " << s << " " << d << " " << visits << " "
           << clock() * .000001 << endl;
    best = s;
    peakD = d;
    res = path | z;
    src = origin;
  }
}
// Every parent in a minimal witness needs a child adjacent to no other parent.
inline bool private_child(U z, U choices) {
  U a = (z & ~leftB) >> 1, b = (z & ~rightB) << 1, c = z >> W, d = z << W;
  U seenMany = (a & b) | (c & d) | ((a | b) & (c | d));
  return !(z & ~nbs(choices & ~seenMany));
}
U sym[8][128];
inline U transform(int t, U x) {
  U y = 0;
  while (x) {
    auto a = uint64_t(x);
    int p = a ? __builtin_ctzll(a) : 64 + __builtin_ctzll(uint64_t(x >> 64));
    y |= sym[t][p];
    x &= x - 1;
  }
  return y;
}
// Keep the largest representative under symmetries fixing all previous layers.
int acceptSym(unsigned avail, U x) {
  unsigned next = 0;
  for (; avail; avail &= avail - 1) {
    int i = __builtin_ctz(avail);
    U v = transform(i, x);
    if (v > x)
      return -1;
    if (v == x)
      next |= 1 << i;
  }
  return next;
}
// z is the entire layer at distance d. unused excludes all earlier
// layers and all their neighbors, including rejected candidates.
void dfs(U z, U path, U unused, int d, int ways) {
  visits++;
  U next = nbs(z) & unused;
  if (!next)
    return;
  U rem = unused ^ next;
  if (d == 0) {
    update(next, path, 1);
    update(nbs(next) & rem, path | next, 2);
  }
  // Filling the last three layers cannot lose any intended target.
  U last2 = nbs(next) & rem;
  U end = nbs(last2) & (rem ^ last2);
  update(end, path | next | last2, d + 3);
  int k = pc(z);
  int a = pc(rem & color), b = pc(rem & ~color);
  if (max(a, b) <= best + k)
    return; // d+4 or later costs at least k in the same parity
  if (!private_child(z, next))
    return;
  U keep = next & nbs(rem);
  U colorsame = (z & color) ? color : mask ^ color;
  int oppCount = pc(rem & ~colorsame);
  int grow = max(a, b) - best - 1;
  int min2 = max(k, (best + 8) / 8);
  U four = nbs(end) & rem;
  U last = last2 | end | four;
  // For a target t steps ahead, the reachable cells include at least
  // floor((t-3)/2) earlier layers of that color at offsets >= 2.
  // A grandparent can have at most eight targets two steps away.
  int cap = pc(four) > best ? grow : 0;
  for (int t = 5; t <= 2 * grow + 6; t++) {
    U extra = (nbs(last) & rem) & ~last;
    last |= extra;
    int used = (t - 3) / 2;
    int limit = pc(last & (t % 2 ? ~colorsame : colorsame)) - best - 1;
    int allow = (limit >= 0 ? limit / used : 0);
    if (limit >= min2 + (used - 1) * k)
      cap = max(cap, allow);
    if (t % 2 == 0 && k * (used + 1) > grow)
      break;
  }
  if (cap < k)
    return;
  // Each next-layer candidate is either private to one vertex of z
  // or adjacent to multiple vertices. Select nonempty private subsets first.
  U opt[128][16];
  int ns[128];
  int g = 0;
  U extra = keep;
  for (U t = z; t; t &= t - 1) {
    U owned = keep & nbs(low(t)) & ~nbs(z ^ low(t));
    if (!owned)
      return;
    extra ^= owned;

    ns[g] = 0;
    for (U u = owned; u; u = (u - 1) & owned)
      opt[g][ns[g]++] = u;
    g++;
  }
  for (U u = extra; u; u &= u - 1) {
    ns[g] = 2;
    opt[g][0] = low(u);
    opt[g][1] = 0;
    g++;
  }
  auto rec = [&](auto &&rec, int t, U v, int nv) -> void {
    if (t < g) {
      for (int j = 0; j < ns[t]; j++) {
        U u = opt[t][j];
        int cnt = nv + pc(u);
        if (cnt + max(k - t - 1, 0) > cap)
          continue;
        U y = v | u;
        if (t >= 3 && !private_child(y, rem))
          continue;
        rec(rec, t + 1, y, cnt);
      }
      return;
    }
    int nextWays = ways ? acceptSym(ways, v) : 0;
    if (nextWays < 0)
      return;
    U n = nbs(v) & rem;
    if (!private_child(v, n))
      return;
    U rr = rem ^ n;
    int count = pc(rr & colorsame);
    // if D=d+4 we might gain directly. D>=d+5 needs room for ancestors
    if (count <= best && max(count, oppCount) <= best + max(nv, min2))
      return;
    U y = nbs(n) & rr;
    U fixed = nbs(y) & (rr ^ y);
    if (!fixed)
      return;
    update(fixed, path | v | n | y, d + 4);
    if (max(count, oppCount) <= best + max(nv, min2))
      return;
    // Repeat the reachability bound with v fixed. Here t is counted
    // from v, so the first test is for a target at distance d+5.
    U check = y | fixed;
    int need = max(nv, (best + 8) / 8);
    bool viable = false;
    for (int t = 4;; t++) {
      U extra = (nbs(check) & rr) & ~check;
      check |= extra;
      if (pc(check & (t % 2 ? colorsame : ~colorsame)) > best + need) {
        viable = true;
        break;
      }
      if (t % 2)
        need += nv;
      if (!extra) {
        if (pc(check & (t % 2 ? ~colorsame : colorsame)) > best + need)
          viable = true;
        break;
      }
      if (need + best >= max(count, pc(rr & ~colorsame)))
        break;
    }
    if (!viable)
      return;
    dfs(v, path | v, rem, d + 1, nextWays);
  };
  rec(rec, 0, 0, 0);
}
int main(int argc, char **argv) {
  if (argc != 2 || atoi(argv[1]) < 1 || atoi(argv[1]) > 11)
    return 2;
  H = W = atoi(argv[1]);
  mask = (U(1) << (H * W)) - 1;
  leftB = 0;
  for (int i = 0; i < H; i++)
    leftB |= U(1) << (i * W);
  rightB = leftB << (W - 1);
  for (int i = 0; i < H; i++)
    for (int j = 0; j < W; j++)
      if ((i + j) % 2)
        color |= U(1) << (i * W + j);
  for (int t = 1; t < (W == H ? 8 : 4); t++)
    for (int i = 0; i < H; i++)
      for (int j = 0; j < W; j++) {
        int u = t & 1 ? H - 1 - i : i, v = t & 2 ? W - 1 - j : j;
        if (t & 4)
          swap(u, v);
        sym[t][i * W + j] = U(1) << (u * W + v);
      }
  // Optional fixed-seed search initializes a lower bound using real BFS boards.
  if (H * W > 80) {
    mt19937 rnd(11235);
    for (int trial = 0; trial < 500; trial++) {
      origin = U(1) << ((H / 2 - (trial % 3 == 1)) * W + W / 2);
      U walls = 0;
      int now = 0;
      for (int it = 0; it < 300; it++) {
        int p = rnd() % (W * H);
        U w = walls ^ (U(1) << p);
        if (w & origin)
          continue;
        int val = 0;
        U wave = origin, used = origin;
        for (int t = 1; wave; t++) {
          wave = nbs(wave) & ~(w | used);
          val = max(val, pc(wave));
          update(wave, used, t);
          used |= wave;
        }
        if (val >= now || rnd() % 100 < (val + 1 == now ? 17 : 2))
          walls = w, now = val;
      }
    }
    if (getenv("VERBOSE"))
      cerr << "start " << best << " " << peakD << endl;
  }
  for (int i = (H - 1) / 2; i >= 0; i--)
    for (int j = (W - 1) / 2; j >= 0; j--) {
      if (H == W && i < j)
        continue;
      origin = U(1) << (i * W + j);
      int ways = 0;
      for (int t = 1; t < (W == H ? 8 : 4); t++) {
        if (transform(t, origin) == origin)
          ways |= 1 << t;
      }
      update(origin, 0, 0);
      dfs(origin, origin, mask ^ origin, 0, ways);
      if (getenv("VERBOSE"))
        cerr << i << "," << j << " " << best << " " << clock() * .000001
             << endl;
    }
  cerr << H << "x" << W << " T=" << best << " D=" << peakD
       << " states=" << visits << endl;
  cout << H << " " << W << "\n";
  for (int i = 0; i < H; i++) {
    for (int j = 0; j < W; j++) {
      U q = U(1) << (i * W + j);
      cout << (src & q ? 'S' : res & q ? '#' : '.');
    }
    cout << '\n';
  }
}
