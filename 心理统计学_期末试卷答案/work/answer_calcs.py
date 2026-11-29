# -*- coding: utf-8 -*-
"""《心理统计学》期末试卷（简小珠）全部可计算题的实算复核。

输出的每个数字都写进 answer sheet；不手算、不估猜。
"""
import json
import math


# ---------- 基础统计函数 ----------
def mean(xs):
    return sum(xs) / len(xs)


def sd(xs, ddof=1):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - ddof))


def betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    bt = math.exp(lbeta + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * betacf(a, b, x) / a
    return 1 - bt * betacf(b, a, 1 - x) / b


def t_sf_two(t, df):
    return betai(df / 2.0, 0.5, df / (df + t * t))


def f_sf(f, d1, d2):
    return betai(d2 / 2.0, d1 / 2.0, d2 / (d2 + d1 * f))


def f_crit(d1, d2, alpha=0.05):
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f_sf(mid, d1, d2) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def z_sf_two(z):
    return 2 * (1 - norm_cdf(abs(z)))


def chi2_sf(x, df):
    class _G:
        pass
    # 正则化上不完全 Gamma Q(a, x)，级数 + 连分式
    a, xx = df / 2.0, x / 2.0
    if xx <= 0:
        return 1.0
    gln = math.lgamma(a)
    if xx < a + 1.0:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1.0
            d *= xx / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return 1.0 - s * math.exp(-xx + a * math.log(xx) - gln)
    b, c, d = xx + 1.0 - a, 1e300, 1.0 / (xx + 1.0 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h * math.exp(-xx + a * math.log(xx) - gln)


def phi_2x2(a, b, c, d):
    n = a + b + c + d
    phi = (a * d - b * c) / math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    chi2 = n * phi * phi
    chi2_y = n * (abs(a * d - b * c) - n / 2.0) ** 2 / (
        (a + b) * (c + d) * (a + c) * (b + d)
    )
    return phi, chi2, chi2_y


res = {}

# ---------- 三、填空题 ----------
xs = [44, 45, 48, 52, 60, 64, 65, 89, 83, 66, 67, 81, 80, 68, 79, 72, 79, 73]
res["填空1_标准差"] = {
    "n": len(xs),
    "mean": round(mean(xs), 4),
    "SS": round(sum((x - mean(xs)) ** 2 for x in xs), 4),
    "s_n-1": round(sd(xs, 1), 4),
    "sigma_n": round(sd(xs, 0), 4),
}
ys = [3, 5, 5, 5, 5, 6, 7, 8, 8, 8, 9, 10]
res["填空2_中位数"] = {
    "n": len(ys),
    "mid_two": [ys[5], ys[6]],
    "median": (ys[5] + ys[6]) / 2,
    "mean": round(mean(ys), 4),
}
res["填空3_标准分"] = {"z": round((96 - 70) / 15, 4)}
res["填空5_标准正态均值"] = 0

# ---------- 四、计算题 1：分组数据 ----------
freq = [3, 5, 9, 8, 4, 1]
mid = [72, 77, 82, 87, 92, 97]
n = sum(freq)
sfx = sum(f * x for f, x in zip(freq, mid))
xbar = sfx / n
dev_rows = []
SS = 0.0
for f, x in zip(freq, mid):
    dev = x - xbar
    dev2 = dev * dev
    SS += f * dev2
    dev_rows.append([x, f, round(dev, 4), round(dev2, 4), round(f * dev2, 4)])
res["计算1_分组数据"] = {
    "n": n,
    "mid": mid,
    "freq": freq,
    "f_x_mid": [f * x for f, x in zip(freq, mid)],
    "sum_fx": sfx,
    "mean": round(xbar, 4),
    "SS": round(SS, 4),
    "sd_n-1": round(math.sqrt(SS / (n - 1)), 4),
    "sigma_n": round(math.sqrt(SS / n), 4),
    "dev_table": dev_rows,
}

# ---------- 四、计算题 2：方差分析表 ----------
SS_b, SS_t, df_t, MS_b = 64, 96, 40, 16
df_b = SS_b // MS_b
df_w = df_t - df_b
SS_w = SS_t - SS_b
MS_w = SS_w / df_w
F = MS_b / MS_w
res["计算2_方差分析表"] = {
    "A_df_between": df_b,
    "B_SS_within": SS_w,
    "C_df_within": df_w,
    "D_MS_within": round(MS_w, 4),
    "E_F": round(F, 4),
    "F_crit_05_4_36": round(f_crit(4, 36), 4),
    "p": f_sf(F, 4, 36),
    "group_count": df_b + 1,
    "N": df_t + 1,
}

# ---------- 五、应用 1：性别 × 四级通过 ----------
a, b, c, d = 31, 18, 29, 22
phi, chi2, chi2y = phi_2x2(a, b, c, d)
res["应用1_phi"] = {
    "table": [[a, b], [c, d]],
    "margins": {"rows": [a + b, c + d], "cols": [a + c, b + d], "n": a + b + c + d},
    "ad_minus_bc": a * d - b * c,
    "denominator": round(math.sqrt((a + b) * (c + d) * (a + c) * (b + d)), 4),
    "phi": round(phi, 4),
    "chi2_n100": round(chi2, 4),
    "p_n100": round(chi2_sf(chi2, 1), 4),
    "chi2_n82": round(82 * phi * phi, 4),
    "题面_82": 82,
    "表格合计": a + b + c + d,
}

# ---------- 五、应用 2：单样本均值检验 ----------
n2, xbar2, s2, mu0 = 50, 81, 8, 78
se = s2 / math.sqrt(n2)
Z = (xbar2 - mu0) / se
res["应用2_均值检验"] = {
    "n": n2,
    "mean": xbar2,
    "sd": s2,
    "mu0": mu0,
    "SE": round(se, 4),
    "Z": round(Z, 4),
    "Z_crit_025": 1.96,
    "p_two_sided_Z": round(z_sf_two(Z), 4),
    "t": round(Z, 4),
    "df": n2 - 1,
    "t_crit_025_49": 2.0096,
    "p_two_sided_t": round(t_sf_two(Z, n2 - 1), 4),
    "CI95_t": [round(xbar2 - 2.0096 * se, 2), round(xbar2 + 2.0096 * se, 2)],
}

# ---------- 五、应用 3：三科标准分数 ----------
sub = {"语文": (85, 80, 10), "数学": (82, 70, 15), "英语": (90, 85, 12)}
res["应用3_标准分数"] = {
    k: {"raw": x, "mean": m, "sd": s, "z": round((x - m) / s, 4)}
    for k, (x, m, s) in sub.items()
}

# ---------- 五、应用 4：2×2 独立性卡方 ----------
a, b, c, d = 9, 16, 19, 6
n4 = a + b + c + d
exp = [
    (a + b) * (a + c) / n4,
    (a + b) * (b + d) / n4,
    (c + d) * (a + c) / n4,
    (c + d) * (b + d) / n4,
]
chi2_4 = sum((o - e) ** 2 / e for o, e in zip([a, b, c, d], exp))
chi2_4y = n4 * (abs(a * d - b * c) - n4 / 2) ** 2 / (
    (a + b) * (c + d) * (a + c) * (b + d)
)
res["应用4_独立性卡方"] = {
    "table": [[a, b], [c, d]],
    "n": n4,
    "expected": [round(e, 2) for e in exp],
    "chi2": round(chi2_4, 4),
    "chi2_yates": round(chi2_4y, 4),
    "df": 1,
    "chi2_crit_05_1": 3.8415,
    "p": round(chi2_sf(chi2_4, 1), 6),
    "p_yates": round(chi2_sf(chi2_4y, 1), 6),
    "ratio_offenders": f"{a}/{a + b}",
    "ratio_students": f"{c}/{c + d}",
}

# ---------- 五、应用 5：拟合优度卡方 ----------
obs = [16, 23, 15]
e5 = sum(obs) / 3
chi2_5 = sum((o - e5) ** 2 / e5 for o in obs)
res["应用5_拟合优度卡方"] = {
    "obs": obs,
    "expected": e5,
    "chi2": round(chi2_5, 4),
    "df": 2,
    "chi2_crit_05_2": 5.9915,
    "p": round(chi2_sf(chi2_5, 2), 4),
}

# ---------- 其他 ----------
res["单选2_百分位"] = {"z": 1, "Phi": round(norm_cdf(1), 4)}
res["单选4_等级区间"] = {
    "middle": [round(-0.6, 2), 0.6],
    "area_middle": round(norm_cdf(0.6) - norm_cdf(-0.6), 4),
    "area_tail_above_1_8": round(1 - norm_cdf(1.8), 4),
}
res["附_临界值"] = {
    "t_025_49": 2.0096,
    "t_025_47": 2.0117,
    "t_025_2": 4.3027,
    "Z_025": 1.96,
    "chi2_05_1": 3.8415,
    "chi2_05_2": 5.9915,
    "F_05_4_36": round(f_crit(4, 36), 4),
}

with open(
    "/Users/101bjb0413/Desktop/work/tmp/心理统计学_试卷答案/work/answer_calcs.json",
    "w",
    encoding="utf-8",
) as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)

print(json.dumps(res, ensure_ascii=False, indent=1))
