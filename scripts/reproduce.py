#!/usr/bin/env python3
"""
Reproducible source-data audit of Membrez et al., Nature Metabolism (2024),
doi:10.1038/s42255-024-00997-x, Fig. 3e and Extended Data Fig. 3c (dct-1 vs pdr-1).

Usage (from the repository root):
    python3 scripts/reproduce.py            # verify checksums, recompute every reported number

Exit status is 0 only if every check passes. Requires: openpyxl
Author: lordmaster (mithril-logic)
"""
import hashlib
import math
import os
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
FIG3 = os.path.join(DATA, "42255_2024_997_MOESM4_ESM.xlsx")
ED3 = os.path.join(DATA, "42255_2024_997_MOESM8_ESM.xlsx")

FAILURES = []
N_CHECKS = 0


def check(label, condition, detail=""):
    global N_CHECKS
    N_CHECKS += 1
    status = "PASS" if condition else "FAIL"
    if not condition:
        FAILURES.append(label)
    print(f"  [{status}] {label}" + (f"  -> {detail}" if detail else ""))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def col(ws, letter, r0, r1):
    return [ws[f"{letter}{r}"].value for r in range(r0, r1 + 1)]


def formulas(ws, rng):
    return [c.coordinate for row in ws[rng] for c in row
            if isinstance(c.value, str) and c.value.startswith("=")]


def student_p(a, b):
    """Two-sided p-value of an unpaired two-sample t-test with equal variances."""
    na, nb = len(a), len(b)
    ma, mb = sum(a) / na, sum(b) / nb
    va = sum((x - ma) ** 2 for x in a) / (na - 1)
    vb = sum((x - mb) ** 2 for x in b) / (nb - 1)
    sp2 = ((na - 1) * va + (nb - 1) * vb) / (na + nb - 2)
    t = (mb - ma) / math.sqrt(sp2 * (1 / na + 1 / nb))
    df = na + nb - 2
    # two-sided tail via regularized incomplete beta
    x = df / (df + t * t)
    return betainc_reg(df / 2, 0.5, x), t


def betainc_reg(a, b, x):
    # continued fraction for the regularized incomplete beta (Numerical Recipes)
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbeta) * betacf(a, b, x) / a
    return 1 - math.exp(lbeta) * betacf(b, a, 1 - x) / b


def betacf(a, b, x):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / (c if abs(c) > tiny else tiny)
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / (c if abs(c) > tiny else tiny)
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return h


def pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa = sum((x - ma) ** 2 for x in a)
    sbb = sum((y - mb) ** 2 for y in b)
    return sab / math.sqrt(saa * sbb)


def main():
    print("Checksums")
    expected = {}
    with open(os.path.join(DATA, "SHA256SUMS")) as f:
        for line in f:
            h, name = line.split()
            expected[name] = h
    for name, h in sorted(expected.items()):
        check(f"SHA-256 of {name}", sha256(os.path.join(DATA, name)) == h)

    f3 = openpyxl.load_workbook(FIG3)["Figure 3"]
    e3 = openpyxl.load_workbook(ED3)["Extended data Figure 3"]

    print("\nLabels")
    check("Fig. 3 source block is labelled 'figure 3e'", f3["B55"].value == "figure 3e", repr(f3["B55"].value))
    check("Fig. 3e columns B/C are dct-1 and D/E are pdr-1",
          f3["B57"].value == "dct-1" and f3["D57"].value == "pdr-1")
    check("Ext. Data Fig. 3 source block is labelled 'Ext figure 3c'", e3["B46"].value == "Ext figure 3c",
          repr(e3["B46"].value))
    check("Ext. Data Fig. 3c columns B/C are dct-1 and D/E are pdr-1",
          e3["B48"].value == "dct-1" and e3["D48"].value == "pdr-1")

    d_ctl, d_trig = col(f3, "B", 59, 64), col(f3, "C", 59, 64)
    p_ctl, p_trig = col(f3, "D", 59, 64), col(f3, "E", 59, 64)
    ed_ctl, ed_nr = col(e3, "B", 50, 55), col(e3, "C", 50, 55)
    ep_ctl, ep_nr = col(e3, "D", 50, 55), col(e3, "E", 50, 55)

    print("\nCell contents")
    check("Fig. 3e B59:E64 holds only hardcoded values (no formulas)", not formulas(f3, "B59:E64"))
    check("Ext. Data Fig. 3c B50:E55 holds only hardcoded values (no formulas)", not formulas(e3, "B50:E55"))
    check("dct-1 control replicate 1 is exactly 1 in Fig. 3e (normalized to replicate 1)", d_ctl[0] == 1)
    check("dct-1 control replicate 1 is exactly 1 in Ext. Data Fig. 3c", ed_ctl[0] == 1)

    print("\nShared control values")
    check("dct-1 control values are identical in Fig. 3e and Ext. Data Fig. 3c", d_ctl == ed_ctl)
    check("pdr-1 control values are identical in Fig. 3e and Ext. Data Fig. 3c", p_ctl == ep_ctl)

    groups = [("control (Fig. 3e)", d_ctl, p_ctl), ("Trigonelline (Fig. 3e)", d_trig, p_trig),
              ("NR (Ext. Data Fig. 3c)", ed_nr, ep_nr)]
    all_d, all_p, ratios = [], [], []
    print("\nRatios pdr-1 / dct-1")
    for name, d, p in groups:
        r = [b / a for a, b in zip(d, p)]
        ratios += r
        all_d += d
        all_p += p
        print(f"  {name}: " + ", ".join(f"{x:.7f}" for x in r))
    spread = (max(ratios) - min(ratios)) / (sum(ratios) / len(ratios))
    check("all 18 pdr-1 / dct-1 ratios agree to within 1e-4 relative", spread < 1e-4,
          f"min {min(ratios):.7f}, max {max(ratios):.7f}, relative spread {spread:.2e}")
    r = pearson(all_d, all_p)
    check("Pearson r between dct-1 and pdr-1 across the 18 values exceeds 0.9999999", r > 0.9999999,
          f"r = {r:.10f}")

    gm = math.exp(sum(math.log(v) for v in d_ctl) / len(d_ctl))
    check("the constant ratio equals 1 / geometric mean of the dct-1 control values",
          abs(1 / gm - ratios[0]) < 1e-5, f"geometric mean {gm:.9f}, 1/geometric mean {1/gm:.9f}, "
          f"observed ratio for control replicate 1 {ratios[0]:.9f}")
    check("pdr-1 is not identical to dct-1 (the two columns differ)", all_p != all_d)

    print("\nStatistics (unpaired two-sided t-test, equal variances)")
    for label, dc, dt, pc, pt, stored in [
        ("Fig. 3e Trigonelline vs control", d_ctl, d_trig, p_ctl, p_trig, (f3["C70"].value, f3["E70"].value)),
        ("Ext. Data Fig. 3c NR vs control", ed_ctl, ed_nr, ep_ctl, ep_nr, (None, None)),
    ]:
        pd_, td = student_p(dc, dt)
        pp_, tp = student_p(pc, pt)
        fcd = (sum(dt) / len(dt)) / (sum(dc) / len(dc))
        fcp = (sum(pt) / len(pt)) / (sum(pc) / len(pc))
        print(f"  {label}: dct-1 fold change {fcd:.6f}, t {td:.4f}, p {pd_:.6f}; "
              f"pdr-1 fold change {fcp:.6f}, t {tp:.4f}, p {pp_:.6f}; stored t-test cells {stored}")
        check(f"{label}: dct-1 and pdr-1 give the same fold change (within 1e-4)", abs(fcd - fcp) < 1e-4)
        check(f"{label}: dct-1 and pdr-1 give the same p-value (within 1e-5)", abs(pd_ - pp_) < 1e-5)

    if "--figures" in sys.argv:
        make_fig2()

    print(f"\n{N_CHECKS - len(FAILURES)}/{N_CHECKS} checks passed")
    return 1 if FAILURES else 0


def make_fig2():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    figs = os.path.join(ROOT, "figures")
    os.makedirs(figs, exist_ok=True)
    im1 = Image.open(os.path.join(DATA, "42255_2024_997_Fig3_HTML.png")).convert("RGB")
    im2 = Image.open(os.path.join(DATA, "42255_2024_997_Fig7_ESM.jpg")).convert("RGB")

    crop_3e = im1.crop((0, 540, 515, 975))
    crop_ed3c = im2.crop((486, 15, 722, 202))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 5.0), dpi=160)
    ax1.imshow(crop_3e)
    ax1.set_title("A. Published Fig. 3e (Trigonelline)\ndct-1 ctrl bar sits at ~0.87; pdr-1 is dct-1 × 1.1654\n(top dots: ~1.72 vs ~2.00; both * p = 0.0101)", fontsize=9.5, fontweight="bold")
    ax1.axis("off")

    ax2.imshow(crop_ed3c)
    ax2.set_title("B. Published Extended Data Fig. 3c (NR)\nSame scaled dct-1 / pdr-1 bar & dot pattern\n(both ** p = 0.0011)", fontsize=9.5, fontweight="bold")
    ax2.axis("off")

    fig.suptitle("Membrez et al., Nature Metabolism (2024) | Published panels directly plot the scaled pdr-1 copy",
                 fontsize=11, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = os.path.join(figs, "fig2_published_panels.png")
    fig.savefig(out)
    plt.close(fig)
    print(f"  wrote {out}")


if __name__ == "__main__":
    sys.exit(main())
