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
        y = 6 * f + 10 * c + 100 * noise  # basis points
        deciles = y[f.argsort()].reshape(10, 20).mean(axis=1)
        b = np.linalg.lstsq(np.column_stack((np.ones_like(f), f, c)), y, rcond=None)[0][
            1
        ]
        ic = corr(f, y)
        assert np.isclose(ic * y.std(), f @ y / len(y))
        rows.append([*deciles, deciles[-1] - deciles[0], ic, ic * y.std(), b])
    a = np.array(rows)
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
                        )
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
    for r in (0.01, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5):
        m = sqrt(2 / pi) * r
        print(r, 0.5 + asin(r) / pi, r / sqrt(1 + r * r), m / sqrt(1 - m * m))
    # Partial out two industry indicators, then regress on the residual.
    industry = np.repeat(np.eye(2), 3, axis=0)
    x = np.array([1.0, 2, 3, 5, 6, 7])
    y = np.array([2.0, 4, 6, 12, 11, 10])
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
            )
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
    print("Pearson, Gaussian Spearman, Gaussian Kendall")
    for r in (0.05, 0.1, 0.3, 0.6, 0.9):
        print(r, 6 * asin(r / 2) / pi, 2 * asin(r) / pi)
    x, y = np.array([-1.0, 0, 1]), np.array([0.0, 4, 1])
    for p in (np.ones(3) / 3, np.array([0.1, 0.4, 0.5])):
        f = (x - p @ x) / sqrt(p @ ((x - p @ x) ** 2))
        w = p * f
        design = np.column_stack([np.ones(3), f])
        bp = np.linalg.lstsq(design * np.sqrt(p[:, None]), y * np.sqrt(p), rcond=None)[
            0
        ][1]
        np.testing.assert_allclose([w.sum(), w @ f, w @ y], [0, 1, bp], atol=1e-12)
        print("observation weights and weighted slope", p, bp)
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


if __name__ == "__main__":
    panel()
    timing()
    analytic_examples()
    diagnostics()
