/* 布料模擬：一顆一顆的點用彈簧連起來，碰到身體會停、會摩擦，布和布之間不會穿過去。
   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloth.c -o cloth.so -lm（wear.py 會自己編譯） */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef float F;
typedef struct { F a[3], b[3], ra, rb; } Cap;                       /* 手臂：兩頭粗細不同的圓柱 */
typedef struct {                                                   /* 身體：先算好的距離場格子（毫米級），原點、間距、格數 */
  F lo[3], h; int n[3]; const F *d;
} Grid;

static inline F tri(const Grid *g, const F *p, F *n) {               /* 距離和方向 */
  F u[3]; int c[3]; for (int k = 0; k < 3; k++) { u[k] = (p[k] - g->lo[k]) / g->h; if (u[k] < 0 || u[k] > g->n[k] - 1.001f) return 9.f; c[k] = (int)u[k]; u[k] -= c[k]; }
  int sy = g->n[2], sx = g->n[1] * g->n[2]; const F *d = g->d + c[0] * sx + c[1] * sy + c[2];
  F a = d[0], b = d[1], e = d[sy], f = d[sy + 1], a2 = d[sx], b2 = d[sx + 1], e2 = d[sx + sy], f2 = d[sx + sy + 1];
  F x = u[0], y = u[1], z = u[2], x1 = 1 - x, y1 = 1 - y, z1 = 1 - z;
  F v = x1 * (y1 * (z1 * a + z * b) + y * (z1 * e + z * f)) + x * (y1 * (z1 * a2 + z * b2) + y * (z1 * e2 + z * f2));
  n[0] = y1 * (z1 * (a2 - a) + z * (b2 - b)) + y * (z1 * (e2 - e) + z * (f2 - f));
  n[1] = x1 * (z1 * (e - a) + z * (f - b)) + x * (z1 * (e2 - a2) + z * (f2 - b2));
  n[2] = x1 * (y1 * (b - a) + y * (f - e)) + x * (y1 * (b2 - a2) + y * (f2 - e2));
  F l = 1.f / sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2] + 1e-12f); n[0] *= l; n[1] *= l; n[2] *= l; return v;
}
static inline F capd(const Cap *c, const F *p, F *n, F *t_) {
  F ab[3], ap[3]; F l2 = 0, d = 0; for (int k = 0; k < 3; k++) { ab[k] = c->b[k] - c->a[k]; ap[k] = p[k] - c->a[k]; l2 += ab[k] * ab[k]; d += ab[k] * ap[k]; }
  F t = d / l2; t = t < 0 ? 0 : t > 1 ? 1 : t; F r = 0; for (int k = 0; k < 3; k++) { n[k] = ap[k] - ab[k] * t; r += n[k] * n[k]; }
  r = sqrtf(r) + 1e-9f; for (int k = 0; k < 3; k++) n[k] /= r; *t_ = t; return r - (c->ra + (c->rb - c->ra) * t);
}

/* 走一格（1/60 秒）。x 位置、v 速度、w 1/重量（0 是釘住的）；約束：i j 長度 L、壓縮時的硬度 kc、拉開時的硬度 ks，按顏色分組（同一組不會碰到同一顆點）
   lay 第幾層布（內層小）、thk 布厚；skip 不互相推的點對（同一塊布裡靠得很近的鄰居用格子編號判斷：nb）
   caps 這一格開始和結束的位置（手臂在動） */
static void nearby(int n, const F *x, F R, const int *exs, const int *exj, int **start_, int **list_) {
  F cs = R; int H = 1; while (H < n * 2) H <<= 1; int *head = malloc(sizeof(int) * H), *next = malloc(sizeof(int) * n), *start, *list = 0; memset(head, -1, sizeof(int) * H);
  #define HASH(a, b, c) (((unsigned)(a) * 73856093u ^ (unsigned)(b) * 19349663u ^ (unsigned)(c) * 83492791u) & (H - 1))
  int *cx = malloc(sizeof(int) * 3 * n); for (int i = 0; i < n; i++) { for (int k = 0; k < 3; k++) cx[i * 3 + k] = (int)floorf(x[i * 3 + k] / cs); int q = HASH(cx[i * 3], cx[i * 3 + 1], cx[i * 3 + 2]); next[i] = head[q]; head[q] = i; }
  start = malloc(sizeof(int) * (n + 1)); int *cnt = calloc(n + 1, sizeof(int));
  for (int pass = 0; pass < 2; pass++) {
    #pragma omp parallel for schedule(dynamic, 512)
    for (int i = 0; i < n; i++) { int m = 0; int seen[27], ns = 0;
      for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) { int q = HASH(cx[i * 3] + a, cx[i * 3 + 1] + b, cx[i * 3 + 2] + c), dup = 0; for (int s = 0; s < ns; s++) dup |= seen[s] == q; if (dup) continue; seen[ns++] = q;
        for (int j = head[q]; j >= 0; j = next[j]) { if (j == i) continue; F d2 = 0; for (int k = 0; k < 3; k++) { F e = x[i * 3 + k] - x[j * 3 + k]; d2 += e * e; } if (d2 > R * R) continue; int no = 0; for (int e = exs[i]; e < exs[i + 1]; e++) if (exj[e] == j) { no = 1; break; } if (no) continue; if (pass) list[start[i] + m] = j; m++; } }
      cnt[i] = m; }
    if (!pass) { start[0] = 0; for (int i = 0; i < n; i++) start[i + 1] = start[i] + cnt[i]; list = malloc(sizeof(int) * (start[n] + 1)); }
  }
  free(head); free(next); free(cx); free(cnt); *start_ = start; *list_ = list;
}
void step(int n, F *x, F *v, const F *w, const F *thk, const int *lay,
          int nc, const int *ci, const int *cj, const F *cl, const F *ck, const F *cc, int ng, const int *gs,
          int nb, const int *bi, const F *bc, int nbg, const int *bs,
          int nq, const int *qi, const F *qk, const F *qa, const F *qe, int nqg, const int *qs,
          const Grid *body, const F *off, int ncap, const Cap *c0, const Cap *c1, const int *capmask,
          int nex, const int *exs, const int *exj,
          const F *grav, const F *gf, F damp, F mu, F mus, int sub, F dt, int selfc) {
  F h = dt / sub; F *px = malloc(sizeof(F) * 3 * n), *x0 = malloc(sizeof(F) * 3 * n), *dx = malloc(sizeof(F) * 3 * n); int *dn = malloc(sizeof(int) * n);
  F tm = 0; for (int i = 0; i < n; i++) if (thk[i] > tm) tm = thk[i];
  const F VM = .15f; const int RB = 3; F R = tm * (1.f + 2.f * VM * RB);     /* 每走三小步重新找一次附近的點；一小步最多動布厚的 0.15 倍，才不會來不及發現就穿過去 */
  int *start = 0, *list = 0;
  for (int s = 0; s < sub; s++) {
    if (selfc && s % RB == 0) { free(start); free(list); nearby(n, x, R, exs, exj, &start, &list); }
    F q0 = (F)s / sub, q1 = (F)(s + 1) / sub; Cap A[16], B[16]; for (int c = 0; c < ncap; c++) { const F *a = (const F *)&c0[c], *b = (const F *)&c1[c]; F *o = (F *)&A[c], *o2 = (F *)&B[c]; for (int k = 0; k < 8; k++) { o[k] = a[k] + (b[k] - a[k]) * q0; o2[k] = a[k] + (b[k] - a[k]) * q1; } }
    F dk = expf(-damp * h);
    #pragma omp parallel for
    for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) { F *p = x + i * 3 + k, *u = v + i * 3 + k; px[i * 3 + k] = *p; if (w[i] > 0) { *u = (*u + grav[k] * gf[i] * h) * dk; F mv = VM * thk[i] / h; if (*u > mv) *u = mv; if (*u < -mv) *u = -mv; *p += *u * h; } }
    /* 彈簧 */
    for (int g = 0; g < ng; g++) {
      #pragma omp parallel for
      for (int c = gs[g]; c < gs[g + 1]; c++) { int i = ci[c], j = cj[c]; F wi = w[i], wj = w[j]; if (wi + wj <= 0) continue; F d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = x[i * 3 + k] - x[j * 3 + k]; l += d[k] * d[k]; } l = sqrtf(l) + 1e-9f; F e = l - cl[c], a = (e > 0 ? ck[c] : cc[c]); if (a < 0) continue; F lam = e / ((wi + wj) + a / (h * h)) / l; for (int k = 0; k < 3; k++) { x[i * 3 + k] -= wi * lam * d[k]; x[j * 3 + k] += wj * lam * d[k]; } }
    }
    /* 彎曲 */
    for (int g = 0; g < nbg; g++) {
      #pragma omp parallel for
      for (int c = bs[g]; c < bs[g + 1]; c++) { int i = bi[c * 3], j = bi[c * 3 + 1], k_ = bi[c * 3 + 2]; F wi = w[i], wj = w[j], wk = w[k_], W = wi + 4 * wj + wk; if (W <= 0) continue; F q = 1.f / (W + bc[c] / (h * h)); for (int k = 0; k < 3; k++) { F e = (x[i * 3 + k] - 2 * x[j * 3 + k] + x[k_ * 3 + k]) * q; x[i * 3 + k] -= wi * e; x[j * 3 + k] += 2 * wj * e; x[k_ * 3 + k] -= wk * e; } }
    }
    /* 兩個三角形之間的彎折：四顆點、四個係數；qe 是布記得的彎度（燙過、戴久了的形狀），0 就是平的 */
    for (int g = 0; g < nqg; g++) {
      #pragma omp parallel for
      for (int c = qs[g]; c < qs[g + 1]; c++) { const int *q = qi + c * 4; const F *k = qk + c * 4; F W = 0, e[3] = {-qe[c * 3], -qe[c * 3 + 1], -qe[c * 3 + 2]}; for (int a = 0; a < 4; a++) { W += w[q[a]] * k[a] * k[a]; for (int b = 0; b < 3; b++) e[b] += k[a] * x[q[a] * 3 + b]; } if (W <= 0) continue; F s_ = 1.f / (W + qa[c] / (h * h)); for (int a = 0; a < 4; a++) for (int b = 0; b < 3; b++) x[q[a] * 3 + b] -= w[q[a]] * k[a] * e[b] * s_; }
    }
    /* 布和布 */
    if (selfc) {
      #pragma omp parallel for schedule(static)
      for (int i = 0; i < n; i++) { F o[3] = {0, 0, 0}; int m = 0; if (w[i] > 0) for (int e = start[i]; e < start[i + 1]; e++) { int j = list[e]; F D = .5f * (thk[i] + thk[j]), d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = x[i * 3 + k] - x[j * 3 + k]; l += d[k] * d[k]; } if (l >= D * D) continue; l = sqrtf(l) + 1e-9f; F s_ = w[i] / (w[i] + w[j]) * (D - l) / l; for (int k = 0; k < 3; k++) o[k] += d[k] * s_;
            F t[3], vn = 0, tl = 0; for (int k = 0; k < 3; k++) { t[k] = (x[i * 3 + k] - px[i * 3 + k]) - (x[j * 3 + k] - px[j * 3 + k]); vn += t[k] * d[k] / l; } for (int k = 0; k < 3; k++) { t[k] -= vn * d[k] / l; tl += t[k] * t[k]; } tl = sqrtf(tl) + 1e-9f; F f = mus * (D - l) / tl; if (f > 1) f = 1; f *= w[i] / (w[i] + w[j]); for (int k = 0; k < 3; k++) o[k] -= t[k] * f; m++; }
        dn[i] = m; for (int k = 0; k < 3; k++) dx[i * 3 + k] = m ? o[k] / (1.f + .35f * (m - 1)) : 0; }
      #pragma omp parallel for
      for (int i = 0; i < n; i++) if (dn[i]) for (int k = 0; k < 3; k++) x[i * 3 + k] += dx[i * 3 + k];
    }
    /* 身體和手臂 */
    #pragma omp parallel for
    for (int i = 0; i < n; i++) { if (w[i] <= 0) continue; F nn[3], *p = x + i * 3, *q = px + i * 3; int m = capmask[i];
      if (m & 1) { F d = tri(body, p, nn) - off[i]; if (d < 0) { for (int k = 0; k < 3; k++) p[k] -= nn[k] * d; F t[3], dd = 0, tl = 0; for (int k = 0; k < 3; k++) { t[k] = p[k] - q[k]; dd += t[k] * nn[k]; } for (int k = 0; k < 3; k++) { t[k] -= dd * nn[k]; tl += t[k] * t[k]; } tl = sqrtf(tl) + 1e-9f; F f = mu * (-d) / tl; if (f > 1) f = 1; for (int k = 0; k < 3; k++) p[k] -= t[k] * f; } }
      for (int c = 0; c < ncap; c++) { if (!(m & (2 << c))) continue; F t_; F d = capd(&B[c], p, nn, &t_) - off[i]; if (d < 0) { for (int k = 0; k < 3; k++) p[k] -= nn[k] * d; F t[3], dd = 0, tl = 0; for (int k = 0; k < 3; k++) { F mv = (B[c].a[k] - A[c].a[k]) * (1 - t_) + (B[c].b[k] - A[c].b[k]) * t_; t[k] = p[k] - q[k] - mv; dd += t[k] * nn[k]; } for (int k = 0; k < 3; k++) { t[k] -= dd * nn[k]; tl += t[k] * t[k]; } tl = sqrtf(tl) + 1e-9f; F f = mu * (-d) / tl; if (f > 1) f = 1; for (int k = 0; k < 3; k++) p[k] -= t[k] * f; } }
    }
    #pragma omp parallel for
    for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) v[i * 3 + k] = w[i] > 0 ? (x[i * 3 + k] - px[i * 3 + k]) / h : 0;
  }
  free(px); free(x0); free(dx); free(dn); if (selfc) { free(start); free(list); }
}

/* 把彈簧分組：同一組裡沒有兩條共用同一顆點，才可以同時算 */
int color(int n, int nc, const int *ci, const int *cj, int *col) {
  unsigned long long *m = calloc(n, 8); int mx = 0; for (int c = 0; c < nc; c++) { unsigned long long u = m[ci[c]] | m[cj[c]]; int k = 0; while (k < 63 && (u >> k & 1)) k++; col[c] = k; m[ci[c]] |= 1ull << k; m[cj[c]] |= 1ull << k; if (k + 1 > mx) mx = k + 1; } free(m); return mx;
}

int color3(int n, int nb, const int *bi, int *col) {
  unsigned long long *m = calloc(n, 8); int mx = 0; for (int c = 0; c < nb; c++) { unsigned long long u = m[bi[c * 3]] | m[bi[c * 3 + 1]] | m[bi[c * 3 + 2]]; int k = 0; while (k < 63 && (u >> k & 1)) k++; col[c] = k; for (int e = 0; e < 3; e++) m[bi[c * 3 + e]] |= 1ull << k; if (k + 1 > mx) mx = k + 1; } free(m); return mx;
}

int color4(int n, int nq, const int *qi, int *col) {
  unsigned long long *m = calloc(n, 8); int mx = 0; for (int c = 0; c < nq; c++) { unsigned long long u = 0; for (int a = 0; a < 4; a++) u |= m[qi[c * 4 + a]]; int k = 0; while (k < 63 && (u >> k & 1)) k++; col[c] = k; for (int a = 0; a < 4; a++) m[qi[c * 4 + a]] |= 1ull << k; if (k + 1 > mx) mx = k + 1; } free(m); return mx;
}
/* 光線打不打得到：用三角形的格子，算「四周被擋住多少」和「燈照不照得到」 */
typedef struct { F lo[3], h; int n[3]; int *st, *it; const F *V; const int *T; } TG;
static int hit(const TG *g, const F *o, const F *d, F mx) {
  F t0 = 0, t1 = mx; for (int k = 0; k < 3; k++) { F i = 1.f / (fabsf(d[k]) < 1e-9f ? 1e-9f : d[k]), a = (g->lo[k] - o[k]) * i, b = (g->lo[k] + g->h * g->n[k] - o[k]) * i; if (a > b) { F t = a; a = b; b = t; } if (a > t0) t0 = a; if (b < t1) t1 = b; } if (t0 >= t1) return 0;
  int c[3], s[3]; F tn[3], td[3]; for (int k = 0; k < 3; k++) { F p = o[k] + d[k] * (t0 + 1e-6f); c[k] = (int)((p - g->lo[k]) / g->h); if (c[k] < 0) c[k] = 0; if (c[k] >= g->n[k]) c[k] = g->n[k] - 1; s[k] = d[k] > 0 ? 1 : -1; F i = fabsf(d[k]) < 1e-9f ? 1e9f : 1.f / fabsf(d[k]); td[k] = g->h * i; F e = g->lo[k] + (c[k] + (d[k] > 0)) * g->h; tn[k] = fabsf(d[k]) < 1e-9f ? 1e9f : (e - o[k]) / d[k]; }
  for (;;) {
    int q = (c[0] * g->n[1] + c[1]) * g->n[2] + c[2]; for (int e = g->st[q]; e < g->st[q + 1]; e++) { const int *t = g->T + g->it[e] * 3; const F *a = g->V + t[0] * 3, *b = g->V + t[1] * 3, *f = g->V + t[2] * 3; F e1[3], e2[3], p[3], tv[3], qv[3]; for (int k = 0; k < 3; k++) { e1[k] = b[k] - a[k]; e2[k] = f[k] - a[k]; tv[k] = o[k] - a[k]; }
      p[0] = d[1] * e2[2] - d[2] * e2[1]; p[1] = d[2] * e2[0] - d[0] * e2[2]; p[2] = d[0] * e2[1] - d[1] * e2[0]; F det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2]; if (fabsf(det) < 1e-14f) continue; F iv = 1.f / det, u = (tv[0] * p[0] + tv[1] * p[1] + tv[2] * p[2]) * iv; if (u < 0 || u > 1) continue;
      qv[0] = tv[1] * e1[2] - tv[2] * e1[1]; qv[1] = tv[2] * e1[0] - tv[0] * e1[2]; qv[2] = tv[0] * e1[1] - tv[1] * e1[0]; F w = (d[0] * qv[0] + d[1] * qv[1] + d[2] * qv[2]) * iv; if (w < 0 || u + w > 1) continue; F tt = (e2[0] * qv[0] + e2[1] * qv[1] + e2[2] * qv[2]) * iv; if (tt > 1e-5f && tt < mx) return 1; }
    int k = tn[0] < tn[1] ? (tn[0] < tn[2] ? 0 : 2) : (tn[1] < tn[2] ? 1 : 2); if (tn[k] > t1) return 0; c[k] += s[k]; if (c[k] < 0 || c[k] >= g->n[k]) return 0; tn[k] += td[k];
  }
}
static TG build(int nv, const F *V, int nt, const int *T, F h) {
  TG g; F hi[3]; for (int k = 0; k < 3; k++) { g.lo[k] = 1e9f; hi[k] = -1e9f; } for (int i = 0; i < nv; i++) for (int k = 0; k < 3; k++) { if (V[i * 3 + k] < g.lo[k]) g.lo[k] = V[i * 3 + k]; if (V[i * 3 + k] > hi[k]) hi[k] = V[i * 3 + k]; }
  g.h = h; for (int k = 0; k < 3; k++) { g.lo[k] -= h * .51f; g.n[k] = (int)((hi[k] - g.lo[k]) / h) + 2; } g.V = V; g.T = T; long N = (long)g.n[0] * g.n[1] * g.n[2]; g.st = calloc(N + 2, sizeof(int)); g.it = 0;
  for (int pass = 0; pass < 2; pass++) { for (int t = 0; t < nt; t++) { int a[3], b[3]; for (int k = 0; k < 3; k++) { F l = 1e9f, u = -1e9f; for (int e = 0; e < 3; e++) { F q = V[T[t * 3 + e] * 3 + k]; if (q < l) l = q; if (q > u) u = q; } a[k] = (int)((l - g.lo[k]) / h); b[k] = (int)((u - g.lo[k]) / h); }
      for (int i = a[0]; i <= b[0]; i++) for (int j = a[1]; j <= b[1]; j++) for (int l = a[2]; l <= b[2]; l++) { long q = ((long)i * g.n[1] + j) * g.n[2] + l; if (!pass) g.st[q + 2]++; else g.it[g.st[q + 1]++] = t; } }
    if (!pass) { for (long q = 0; q < N; q++) g.st[q + 2] += g.st[q + 1]; g.it = malloc(sizeof(int) * (g.st[N + 1] + 1)); } }
  return g;
}
/* 每一點：o1 四周的光（越近的東西擋得越多，最遠看到 far）、o2 燈照得到幾成（燈是一個圓） */
void light(int nv, const F *V, const F *N, int mv, const F *MV, int mt, const int *MT, F cell, int nd, const F *D, F far, F lift, const F *lamp, const F *lax, F lr, int nl, const F *LD, F *o1, F *o2) {
  TG g = build(mv, MV, mt, MT, cell);
  #pragma omp parallel for schedule(dynamic, 128)
  for (int i = 0; i < nv; i++) { const F *n = N + i * 3; F t[3], b[3]; F s = n[2] >= 0 ? 1.f : -1.f, a = -1.f / (s + n[2]), c = n[0] * n[1] * a; t[0] = 1 + s * n[0] * n[0] * a; t[1] = s * c; t[2] = -s * n[0]; b[0] = c; b[1] = s + n[1] * n[1] * a; b[2] = -n[1];
    F o[3]; for (int k = 0; k < 3; k++) o[k] = V[i * 3 + k] + n[k] * lift; F r = i * 2.39996323f, cr = cosf(r), sr = sinf(r), sum = 0;
    for (int e = 0; e < nd; e++) { F x = D[e * 3] * cr - D[e * 3 + 1] * sr, y = D[e * 3] * sr + D[e * 3 + 1] * cr, z = D[e * 3 + 2], d[3]; for (int k = 0; k < 3; k++) d[k] = t[k] * x + b[k] * y + n[k] * z; F f = far * (.12f + .88f * ((e * 7 + i * 13) % 16 + .5f) / 16.f); sum += !hit(&g, o, d, f); } o1[i] = sum / nd;
    if (o2) { sum = 0; F u[3], w[3]; F ax = fabsf(lax[1]) > .9f; u[0] = ax ? 1 : lax[2]; u[1] = 0; u[2] = ax ? 0 : -lax[0]; w[0] = lax[1] * u[2] - lax[2] * u[1]; w[1] = lax[2] * u[0] - lax[0] * u[2]; w[2] = lax[0] * u[1] - lax[1] * u[0]; for (int e = 0; e < nl; e++) { F x = (LD[e * 2] * cr - LD[e * 2 + 1] * sr) * lr, y = (LD[e * 2] * sr + LD[e * 2 + 1] * cr) * lr, d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = lamp[k] + u[k] * x + w[k] * y - o[k]; l += d[k] * d[k]; } l = sqrtf(l); for (int k = 0; k < 3; k++) d[k] /= l; sum += !hit(&g, o, d, l); } o2[i] = sum / nl; } }
  free(g.st); free(g.it);
}
