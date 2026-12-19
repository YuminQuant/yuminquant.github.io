"""Reproduce the synthetic examples in The Mathematics of Factor Investing. Run with NumPy."""

import numpy as np


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def rms(x):
    return np.sqrt(np.mean(x * x))


def hac_se(x, lag):
    z = x - np.mean(x)
    n = z.size
    lrv = z @ z / n
    for k in range(1, lag + 1):
        lrv += 2 * (1 - k / (lag + 1)) * (z[k:] @ z[:-k]) / n
    return np.sqrt(lrv / n)


def panel():
    rng = np.random.default_rng(1973)
    rows = []
    for _ in range(120):
        c, u, noise = rng.standard_normal((3, 200))
        x = 0.6 * c + 0.8 * u
        f = (x - x.mean()) / x.std()
        y = 2 * f + 3 * c + 100 * noise  # basis points
        deciles = y[f.argsort()].reshape(10, 20).mean(axis=1)
        b = np.linalg.lstsq(np.column_stack((np.ones_like(f), f, c)), y, rcond=None)[0][
            1
        ]
        ic = corr(f, y)
        assert np.isclose(ic * y.std(), f @ y / len(y))
        rows.append([*deciles, deciles[-1] - deciles[0], ic, ic * y.std(), b])
    a = np.array(rows)
    means = a[:, 10:].mean(axis=0)
    errors = np.array([hac_se(v, 4) for v in a[:, 10:].T])
    np.testing.assert_allclose(means, [16.13, 0.0439, 4.41, 2.72], atol=0.005)
    np.testing.assert_allclose(means[1], 0.0439, atol=0.00005)
    np.testing.assert_allclose(means / errors, [4.71, 6.23, 6.14, 3.27], atol=0.005)
    print("Cross-sectional deciles (bp)", a.mean(axis=0)[:10])
    for label, v in zip(
        ["Spread", "IC", "Simple slope", "Controlled slope"], a[:, 10:].T
    ):
        print(label, "mean, HAC SE, t", v.mean(), hac_se(v, 4), v.mean() / hac_se(v, 4))


def timing():
    rng = np.random.default_rng(2026)
    n = 22032
    innovations, noise, shocks = rng.standard_normal((3, n))
    s = np.empty(n)
    s[0] = innovations[0]
    for i in range(1, n):
        s[i] = 0.9 * s[i - 1] + np.sqrt(0.19) * innovations[i]
    observable = 0.6 + s + 1.5 * noise
    # Element i is the payoff over the first tradable interval after decision i.
    payoff = 0.3 + s + 10 * shocks
    t = np.arange(2000, 22000)
    for lookback in [1, 5, 15, 30]:
        v = np.convolve(observable, np.ones(lookback) / lookback, mode="full")[:n]
        x = v[t]
        for h in [1, 5, 10, 20]:
            y = sum(payoff[t + j] for j in range(h))
            ic = corr(x, y)
            cos = (x @ y) / len(x) / rms(x) / rms(y)
            p, q = ic * y.std(), cos * rms(y)
            assert np.isclose(p, np.mean((x - x.mean()) / x.std() * y))
            assert np.isclose(q, np.mean(x / rms(x) * y))
            print(lookback, h, "IC, CosIC, P, Q", np.round([ic, cos, p, q], 5))
            if (lookback, h) == (5, 5):
                print("moments", x.mean(), x.std(), rms(x), y.mean(), y.std(), rms(y))
                w = x - 0.4
                direct = np.mean(w * y)
                np.testing.assert_allclose(
                    direct, x.std() * p + (x.mean() - 0.4) * y.mean()
                )
                exposure = np.convolve(w, np.ones(h) / h, mode="full")
                holding_pnl = exposure @ payoff[t[0] : t[-1] + h]
                np.testing.assert_allclose(holding_pnl, w @ y / h)
                print(
                    "preset-scale payoff, per elapsed bar",
                    direct,
                    holding_pnl / len(exposure),
                )
                cuts = np.quantile(v[30:2000], np.arange(1, 10) / 10)
                bins = np.searchsorted(cuts, x, side="right")
                means = np.array([y[bins == i].mean() for i in range(10)])
                print(
                    "counts",
                    np.bincount(bins),
                    "means",
                    means,
                    "spread",
                    means[9] - means[0],
                )
                print(
                    "tail position mean",
                    np.mean(((bins == 9) * 1 - (bins == 0) * 1) * y),
                )
                print("lag, ACF, delayed one-step IC, cumulative IC")
                for k in [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30]:
                    print(
                        k,
                        *(
                            round(z, 5)
                            for z in (
                                corr(x, v[t + k]),
                                corr(x, payoff[t + k]),
                                corr(x, sum(payoff[t + j] for j in range(k + 1))),
                            )
                        ),
                    )


def analytic_examples():
    from statistics import NormalDist
    from math import sqrt, asin, pi

    normal = NormalDist()
    print(
        "tail probability, cutoff, conditional spread multiplier, opportunity mean multiplier"
    )
    for q in (0.5, 0.3, 0.2, 0.1, 0.05, 0.01):
        z = normal.inv_cdf(1 - q)
        print(q, z, 2 * normal.pdf(z) / q, 2 * normal.pdf(z))
    print("IC, win rate, continuous and sign Sharpe ratios")
    for r in (0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15):
        m = sqrt(2 / pi) * r
        print(r, 0.5 + asin(r) / pi, r / sqrt(1 + r * r), m / sqrt(1 - m * m))
    # A 55% hit rate can coexist with zero mean payoff and zero IC.
    assert 55 * 9 - 45 * 11 == 0
    # Section 8. All six returns are distinct, so ordinary ranks suffice.
    score = np.arange(1, 7)
    for last in (-4, -5):
        ret = 50 * np.array([0, -3, 1, 5, 3, last])
        ranks = ret.argsort().argsort() + 1
        w = (score - score.mean()) / (6 * score.std())
        cosine = score @ ret / (np.linalg.norm(score) * np.linalg.norm(ret))
        np.testing.assert_allclose(corr(score, ranks), 1 / 35)
        np.testing.assert_allclose(w @ ret, corr(score, ret) * ret.std())
        print("IC, CosIC, RankIC, SD and payoff (bp)", corr(score, ret),
              cosine, corr(score, ranks), ret.std(), w @ ret)
    # Partial out two industry indicators, then regress on the residual.
    industry = np.repeat(np.eye(2), 3, axis=0)
    x = np.array([1.0, 2, 3, 5, 6, 7])
    y = np.array([58.0, -116, 70, 72, -109, 70])
    u = x - industry @ np.linalg.lstsq(industry, x, rcond=None)[0]
    b = (u @ y) / (u @ u)
    assert np.isclose(
        b, np.linalg.lstsq(np.column_stack([x, industry]), y, rcond=None)[0][0]
    )
    print(
        "raw slope, controlled slope, exposures",
        np.polyfit(x, y, 1)[0],
        b,
        industry.T @ u,
    )
    np.testing.assert_allclose([np.polyfit(x, y, 1)[0], b], [52 / 28, 2.5])
    # Expected conditional spread vs. average profit for a threshold entry.
    print("threshold, participation, gross, net (bp per opportunity)")
    for z in np.arange(0, 3.01, 0.25):
        active = 2 * normal.cdf(-z)
        print(z, active, 2 * normal.pdf(z), 2 * normal.pdf(z) - active)

    # Signal and label covariance matrices for the latent state in Part III.
    def variance(n, noise):
        return n * (1 + noise) + 2 * sum((n - j) * 0.9**j for j in range(1, n))

    def geometric(n):
        return (1 - 0.9**n) / 0.1

    print("population IC grid")
    for length in [1, 5, 15, 30]:
        for h in [1, 5, 10, 20]:
            ic = (
                geometric(length)
                * geometric(h)
                / sqrt(variance(length, 2.25) * variance(h, 100))
            )
            # Build the full covariance of the two sums independently.
            a = np.arange(length)
            b = np.arange(h)
            vx = (0.9 ** np.abs(a[:, None] - a)).sum() + 2.25 * length
            vy = (0.9 ** np.abs(b[:, None] - b)).sum() + 100 * h
            direct = (0.9 ** (a[:, None] + b)).sum() / sqrt(vx * vy)
            np.testing.assert_allclose(ic, direct)
            print(length, h, round(ic, 5))
    print("lookback, one-bar IC, ACF1, gross, turnover, net at 0.5 bp and 2 bp")
    for length in [1, 2, 3, 5, 8, 10, 15, 20, 30]:
        v = variance(length, 2.25)
        gross = geometric(length) / sqrt(v)
        acf = 1 - (3.25 - 0.9**length) / v
        turn = 2 * sqrt((1 - acf) / pi)
        print(
            length,
            *np.round(
                [
                    gross / sqrt(101),
                    acf,
                    gross,
                    turn,
                    gross - 0.5 * turn,
                    gross - 2 * turn,
                ],
                5,
            ),
        )
    for cost, expected in ((0, 5), (0.5, 8), (2, 15)):

        def net(length):
            v = variance(length, 2.25)
            return geometric(length) / sqrt(v) - cost * 2 * sqrt(
                (3.25 - 0.9**length) / (v * pi)
            )

        best = max(range(1, 31), key=net)
        np.testing.assert_equal(best, expected)
        print("cost and maximizing integer lookback (1 to 30)", cost, best)


def diagnostics():
    """Additional checks for projections, signal libraries and inference."""
    from math import asin, pi, sqrt, e
    from statistics import NormalDist

    n = NormalDist()
    # Gauss-Legendre quadrature integrates the degree-six moments exactly.
    x, mass = np.polynomial.legendre.leggauss(4)
    mass /= 2
    for mean, var, expected in [(x**3, 399 / 7, sqrt(21) / 100),
                                (x**2 - 1 / 3, 399 * 4 / 45, 0)]:
        pred_var = mass @ mean**2
        total = pred_var + var
        ic = (mass @ (x * mean)) / sqrt((mass @ x**2) * total)
        np.testing.assert_allclose([ic, sqrt(pred_var / total)], [expected, 0.05], atol=1e-12)
    for rho in [0, 0.1, 0.5]:
        cov = (1 - rho) * np.eye(25) + rho
        ic = 0.03 / sqrt(cov.mean())
        np.testing.assert_allclose(ic, 0.03 * sqrt(25 / (1 + 24 * rho)))
        print("25-signal library", rho, ic)
    print("Pearson, Gaussian Spearman, Gaussian Kendall")
    for r in (0.01, 0.03, 0.05, 0.1, 0.15):
        print(r, 6 * asin(r / 2) / pi, 2 * asin(r) / pi)
    # Returns in bp. Each pair shares a score and a total weight.
    x = np.repeat([-1.0, 0, 1], 2)
    y = np.repeat([0.0, 40, 10], 2) + np.tile([-100, 100], 3)
    for p in (np.ones(3) / 3, np.array([0.1, 0.4, 0.5])):
        p = np.repeat(p / 2, 2)
        f = (x - p @ x) / sqrt(p @ ((x - p @ x) ** 2))
        w = p * f
        design = np.column_stack([np.ones_like(x), f])
        bp = np.linalg.lstsq(design * np.sqrt(p[:, None]), y * np.sqrt(p), rcond=None)[
            0
        ][1]
        np.testing.assert_allclose([w.sum(), w @ f, w @ y], [0, 1, bp], atol=1e-12)
        sd = sqrt(p @ ((y - p @ y) ** 2))
        print("observation weights, weighted slope and IC", p, bp, bp / sd)
    print("incremental IC after orthogonalization, optimal IC")
    for a, d in ((0.045, 0.9), (0.02, 0), (0.01, -0.5), (0, 0.8)):
        delta = (a - d * 0.05) / sqrt(1 - d * d)
        c = np.array([0.05, a])
        optimum = sqrt(c @ np.linalg.solve([[1, d], [d, 1]], c))
        np.testing.assert_allclose(optimum**2, 0.05**2 + delta**2)
        print(a, d, delta, optimum)
    print("penalty, coefficients, training and population IC")
    sigma = np.array([[1.0, 0.98], [0.98, 1.0]])
    chat = np.array([0.06, 0.04])
    for penalty in (0, 0.02, 0.1, 0.5):
        w = np.linalg.solve(sigma + penalty * np.eye(2), chat)
        scale = sqrt(w @ sigma @ w)
        print(penalty, w, w @ chat / scale, 0.05 * w.sum() / scale)
    print("horizon, autocorrelation, variance multiplier, effective observations, z")
    for h, phi in ((1, 0.9), (30, 0), (30, 0.5), (30, 0.9), (30, 0.99)):
        mult = 1 + 2 * sum((1 - k / 2000) * phi**k * (1 - k / h) for k in range(1, h))
        print(h, phi, mult, 2000 / mult, 0.05 * sqrt(2000 / mult))
    print("independent trials, null benchmark, deflated Sharpe score")
    for m in (1, 10, 50, 100, 1000):
        gamma = np.euler_gamma
        benchmark = (
            0
            if m == 1
            else 0.032
            * ((1 - gamma) * n.inv_cdf(1 - 1 / m) + gamma * n.inv_cdf(1 - 1 / (e * m)))
        )
        score = n.cdf(
            (0.1 - benchmark) * sqrt(999) / sqrt(1 + 0.5 * 0.1 + 5 * 0.1**2 / 4)
        )
        print(m, benchmark, score)


def equity_risk():
    """Part VII, sections 34–37. All returns are in bp and variances in bp²."""
    check = np.testing.assert_allclose
    # Same six stocks as section 9. Changing the identification constraint
    # changes the market and industry coefficients but preserves the fit.
    industry = np.repeat(np.eye(2), 3, axis=0)
    y = np.array([58.0, -116, 70, 72, -109, 70])
    X = np.column_stack((np.ones(6), industry))
    for q in ([0.5, 0.5], [0.8, 0.2]):
        constraint = np.array([0.0, *q])[:, None]
        system = np.block([[X.T @ X, constraint], [constraint.T, np.zeros((1, 1))]])
        f = np.linalg.solve(system, np.r_[X.T @ y, 0.0])[:3]
        check(X @ f, industry @ [4, 11])
        check(constraint.T @ f, 0.0, atol=1e-12)
        print("Industry shares, market and industry returns", q, f)

    # Most recent observation first. Compare zero and estimated factor means.
    g = np.array([[6.0, 3], [3, -6], [-6, -3], [-3, 6]])
    p = 0.5 ** np.arange(len(g))
    p /= p.sum()
    Q = g.T @ (p[:, None] * g)
    mu = p @ g
    S = (Q - np.outer(mu, mu)) / (1 - p @ p)
    check(S, np.cov(g, rowvar=False, aweights=p))
    check(Q, [[27, 6], [6, 18]])
    F = 0.5 * Q + 0.5 * np.diag(np.diag(Q))
    X = np.array([[1.0, 1], [1, 0], [1, -1]])
    D = np.diag([9.0, 16, 25])
    V = X @ F @ X.T + D
    check(V, [[60, 30, 9], [30, 43, 24], [9, 24, 64]])
    np.linalg.cholesky(V)
    print("Factor covariance, raw / corrected / shrunk", Q, S, F, sep="\n")
    print("Stock covariance", V, sep="\n")
    portfolios = np.array([[0.5, 0.5, 0], [0.5, 0, -0.5], [0.25, -0.5, 0.25]])
    for w, total in zip(portfolios, [40.75, 26.5, 6.125]):
        exposure = X.T @ w
        common = exposure @ F @ exposure
        specific = w @ D @ w
        check([w @ V @ w, common + specific], [total, total])
        print(
            "weights, common, specific, volatility", w, common, specific, np.sqrt(total)
        )

    # Section 36. Impose exact sample moments on one synthetic cross-section.
    rng = np.random.default_rng(36)
    groups = np.repeat(np.eye(20), 50, axis=0)

    def within(x):
        return x - groups @ (groups.T @ x / 50)

    def pair(data, rho):
        # Orthogonalize two centered columns, then scale each to unit SD.
        u, v = np.linalg.qr(data)[0].T * np.sqrt(len(data))
        return u, rho * u + np.sqrt(1 - rho**2) * v

    draws = rng.standard_normal((20, 2))
    a, b = pair(draws - draws.mean(axis=0), 0.25)
    c, d = pair(within(rng.standard_normal((1000, 2))), 0.05)
    s = 0.28 * (groups @ a) + 0.96 * c
    y = 120 * (groups @ b) + 160 * d
    z, e = within(s), within(y)
    check([s.std(), z.std(), y.std(), e.std()], [1, 0.96, 200, 160])
    check([corr(s, y), corr(s, e), corr(z, y), corr(z, e)],
          [0.0804, 0.0480, 0.0400, 0.0500])
    check(1 - e.var() / y.var(), 0.36)
    check((s @ e) / (s @ y), 7.68 / 16.08)
    print("Score, label, dispersion, IC, IC x SD, slope, realized gross")
    for score_name, score in [("raw", s), ("neutral", z)]:
        w = (score - score.mean()) / (len(score) * score.std())
        for label_name, label in [("total", y), ("residual", e)]:
            ic = corr(score, label)
            payoff = ic * label.std()
            slope = np.polyfit(score, label, 1)[0]
            check(payoff, w @ label)
            check(slope, payoff / score.std())
            if score_name == "neutral":
                check(w @ label, 8.0)
            print(score_name, label_name, label.std(), ic, payoff, slope, w @ y)
    check(s.std() ** 2 * np.polyfit(s, e, 1)[0], z.var() * np.polyfit(z, y, 1)[0])

    # A WLS projection can raise dispersion measured with a different metric.
    W = np.diag([4.0, 4, 1]) / 9
    x = np.column_stack((np.ones(3), np.arange(3)))
    r = np.array([0.0, 1, 0])
    fit = np.linalg.solve(x.T @ W @ x, x.T @ W @ r)
    residual = r - x @ fit

    def wvar(a):
        centered = a - np.diag(W) @ a
        return centered @ W @ centered

    check(
        [wvar(r), wvar(residual), r.var(), residual.var()],
        [20 / 81, 16 / 81, 2 / 9, 8 / 27],
    )
    print(
        "WLS example, before and after",
        wvar(r),
        wvar(residual),
        r.var(),
        residual.var(),
    )

    # Unit risk penalty. Neutrality to both columns makes the common term vanish.
    def constrained_position(matrix, alpha):
        A = np.linalg.solve(matrix, X)
        b = np.linalg.solve(X.T @ A, A.T @ alpha)
        return np.linalg.solve(matrix, alpha - X @ b)

    alpha = np.array([2.0, -1, 3])
    w = constrained_position(V, alpha)
    check(X.T @ w, 0.0, atol=1e-12)
    check(w, constrained_position(D, alpha))
    check(w, constrained_position(V, alpha - X @ [1.0, 2.0]))
    print("Fully neutral optimum", w)


def blend_geometry():
    """Part VIII, sections 38–40. Use four stocks with three orthogonal contrasts."""
    check = np.testing.assert_allclose
    x, y, z = np.array([[1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]], float)
    basis = np.stack([x, y, z])
    check(basis.mean(axis=1), 0)
    check(basis @ basis.T / 4, np.eye(3))

    def evaluate(a, b, rho):
        scale = np.sqrt(1 - rho**2)
        delta = (b - rho * a) / scale
        if abs(delta) < 1e-14:  # Round-off in the zero-gain examples.
            delta = 0.0
        second = rho * x + scale * y
        target = a * x + delta * y + np.sqrt(1 - a**2 - delta**2) * z
        check(
            [corr(x, target), corr(second, target), corr(x, second)],
            [a, b, rho],
            atol=1e-13,
        )
        design = np.column_stack((x, second))
        w = np.linalg.lstsq(design, target, rcond=None)[0]
        check(design @ w, a * x + delta * y, atol=1e-13)
        equal = corr(x + second, target)
        signed = corr(design @ w, target)
        # Interior projection if both coefficients are positive, best ray otherwise.
        positive = signed if min(w) > 0 else max(a, b)
        check(
            [equal, positive, signed],
            [
                (a + b) / np.sqrt(2 + 2 * rho),
                np.hypot(a, max(0, delta)),
                np.hypot(a, delta),
            ],
        )
        assert positive <= a * np.sqrt(2 / (1 + rho)) + 1e-13
        print(f"{rho:.2f} {b:.4f} {equal:.5f} {positive:.5f} {signed:.5f} {delta:.5f}")

    print("rho, second IC, equal, best nonnegative, best signed, delta")
    for delta in [0.03, 0, -0.03]:
        evaluate(0.06, 0.03 + delta * np.sqrt(0.75), 0.5)
    for rho, b in [
        (0.99, 0.05),
        (0.99, 0.0495),
        (0.99, 0.04),
        (0.05, 0.01),
        (0.05, 0.0025),
        (0, 0.04),
        (0, 0),
    ]:
        evaluate(0.05, b, rho)

    def neutral(score):
        return score - z * (z @ score / 4)

    for first, second, before, after in [
        (3 * z + x, 3 * z + y, 0.9, 0),
        (x + z, x - z, 0, 1),
    ]:
        check(
            [corr(first, second), corr(neutral(first), neutral(second))],
            [before, after],
            atol=1e-13,
        )
    # Section 40. Opposite shocks within each pair create unforecastable risk.
    xx, yy = np.repeat(x, 2), np.repeat(y, 2)
    ret = 4 * (xx + yy) + np.sqrt(9968) * np.tile([1, -1], 4)
    check([ret.std(), corr(xx, ret), corr(yy, ret), corr(xx + yy, ret)],
          [100, 0.04, 0.04, 0.04 * np.sqrt(2)])
    g = (x + y) / 2
    V = np.eye(4) + 4 * np.outer(g, g)
    W = np.stack([x, y]) / 4
    check(W @ V @ W.T, [[1.25, 1], [1, 1.25]])

    a, rho = 0.05, 0.99
    scale = np.sqrt(1 - rho**2)
    delta = (a - rho * a) / scale
    target = a * x + delta * y + np.sqrt(1 - a**2 - delta**2) * z
    print("Estimated b, fitted d, rotation (degrees), test IC")
    for b_hat in [0.049, 0.0495, 0.05, 0.051]:
        d = (b_hat - rho * a) / scale
        angle = np.arctan2(d, a)
        test = corr(a * x + d * y, target)
        check(test, np.hypot(a, delta) * np.cos(angle - np.arctan2(delta, a)))
        print(f"{b_hat:.4f} {d:.5f} {np.degrees(angle):.2f} {test:.5f}")


def index_enhancement():
    """Part IX. Numerical checks on fixed synthetic cross-sections, in bp."""
    check = np.testing.assert_allclose
    rng = np.random.default_rng(41)
    n = 80
    X = rng.normal(size=(n, 3))
    Z = np.column_stack((np.ones(n), X))
    p = rng.uniform(.5, 2, n)
    W = np.diag(p / p.sum())
    P = Z @ np.linalg.solve(Z.T @ W @ Z, Z.T @ W)
    M = np.eye(n) - P
    A = rng.normal(size=(n, 5)) + X @ rng.normal(size=(3, 5))
    y = 100 * rng.normal(size=n) + 4 * A[:, 0]
    A -= p @ A / p.sum()
    y -= p @ y / p.sum()
    B, G, e, g = M @ A, P @ A, M @ y, P @ y
    beta = rng.normal(size=5)

    def loss(v):
        return v @ W @ v

    base = loss(e - B @ beta)
    for features, label, extra in [(A, y, g - G @ beta), (B, y, g),
                                   (A, e, G @ beta), (B, e, g * 0)]:
        check(loss(label - features @ beta), base + loss(extra))
    H, K, d = B.T @ W @ B, G.T @ W @ G, B.T @ W @ e
    check(np.linalg.solve(H, B.T @ W @ y), np.linalg.solve(H, d))
    fit = np.linalg.solve(H + K, d)
    check(fit, np.linalg.solve(A.T @ W @ A, A.T @ W @ e))
    vals, U = np.linalg.eigh(H)
    root = (U * np.sqrt(vals)) @ U.T
    inv = np.linalg.inv(root)
    tau, q = np.linalg.eigh(inv @ K @ inv)
    check(q.T @ root @ fit, (q.T @ root @ np.linalg.solve(H, d)) / (1 + tau))
    Q = A @ np.linalg.solve(A.T @ W @ A, A.T @ W)
    assert np.linalg.norm(P @ Q @ e) > 1e-6
    Qfull = P + B @ np.linalg.solve(H, B.T @ W)
    check(Qfull @ M, M @ Qfull, atol=1e-12)

    # Direct budget-constrained solve, with optional additional equalities.
    def solve(V, signal, controls, rhs, lam):
        m = len(rhs)
        system = np.block([[lam * V, controls],
                           [controls.T, np.zeros((m, m))]])
        return np.linalg.solve(system, np.r_[signal, rhs])[:len(signal)]

    D = np.diag(rng.uniform(50, 150, n)**2)
    F = np.diag([500., 1000., 0.])  # singular factor covariance is allowed
    V = D + X @ F @ X.T
    L = np.linalg.inv(D)
    one = Z[:, :1]
    KD = L - (L @ one @ one.T @ L) / L.sum()
    alpha = A @ beta
    h = solve(V, alpha, one, [0], .02)
    check(X.T @ h, np.linalg.solve(np.eye(3) + X.T @ KD @ X @ F,
                                    X.T @ KD @ alpha) / .02)
    r = alpha - Z @ np.linalg.solve(Z.T @ L @ Z, Z.T @ L @ alpha)
    hr = solve(V, r, one, [0], .02)
    check(Z.T @ hr, 0, atol=1e-12)
    check(hr, solve(V, alpha, Z, np.zeros(4), .02), atol=1e-12)

    # Direct inverse identity with a singular common covariance (Section 46).
    U = X.T @ L @ X
    R = np.linalg.solve(np.eye(3) + F @ U, F)
    check(V @ (L - L @ X @ R @ X.T @ L), np.eye(n), atol=1e-12)
    # Let the band contain both budget-only optima. Check Section 49 in risk units.
    bound = np.maximum(abs(X.T @ h), abs(X.T @ hr))
    gamma = np.linalg.lstsq(Z, alpha - r, rcond=None)[0][1:]
    budget = bound @ abs(gamma)
    diff = h - hr
    gap = alpha @ diff - .01 * (h @ V @ h - hr @ V @ hr)
    check(gap, .01 * (diff @ V @ diff))
    assert 0 <= gap <= 2 * budget + 1e-12

    # Size alone has zero covariance, but the interaction earns a slope of 4.
    style, signal = np.array([[1., 1, -1, -1], [1., -1, 1, -1]])
    interaction = style * signal
    ret = 4 * interaction
    check([style @ ret / 4, signal @ ret / 4, interaction @ ret / 4], [0, 0, 4])

    # Exact centered orthonormal directions for the zero-IC hedge.
    draws = rng.normal(size=(n, 3))
    s, x, noise = np.linalg.qr(draws - draws.mean(axis=0))[0].T * np.sqrt(n)
    target = 100 * (.05 * s + np.sqrt(1 - .05**2) * noise)
    check([corr(s + 3*x, x), corr(x, target)], [3/np.sqrt(10), 0], atol=1e-12)
    for k in [0, .5, 1, 2, 3, 5, 10]:
        check(corr(s + k*x, target), .05 / np.sqrt(1+k*k))
    check(np.linalg.lstsq(np.column_stack((s + 3*x, x)), target,
                          rcond=None)[0], [5, -15])

    # Verify the analytic band by comparing feasible stationary and boundary points.
    V = np.diag([1., 1., 4.]) * 10000
    signal = np.array([1., -2., 1.])
    x = np.array([-1., 0., 1.])
    controls = np.column_stack((np.ones(3), x))
    h0 = solve(V, signal, controls[:, :1], [0], 1/600)
    check(h0, [.08, -.10, .02])
    check(x @ h0 / x.std(), -.0735, atol=.00005)

    def objective(h):
        return signal @ h - h @ V @ h / 1200

    def optimum(band):
        trials = [solve(V, signal, controls, [0, side], 1/600)
                  for side in (-band, band)]
        if abs(x @ h0) <= band:
            trials.append(h0)
        return max(trials, key=objective)

    for band, value, price in [(0, .12, 1), (.03, .1425, .5),
                               (.06, .15, 0), (.10, .15, 0)]:
        h = optimum(band)
        check(x @ h, -min(.06, band), atol=1e-12)
        check(objective(h), value)
        step = 1e-6
        check((objective(optimum(band + step)) - value) / step, price, atol=1e-5)
        print("Raw band, active weights, objective (bp), shadow price", band, h, value, price)
    check(1 - 2 * .65, -.30)


if __name__ == "__main__":
    panel()
    timing()
    analytic_examples()
    diagnostics()
    equity_risk()
    blend_geometry()
    index_enhancement()
