"""Additional cross-checks for the factor investing book. Python 3.8+, NumPy.

Run this script alongside assets/factors/factor_examples.py. All return
examples here use basis points unless the values are explicitly scaled.
No input data, writes or network access. Tolerances reflect displayed digits.
"""
from math import atanh, exp, lgamma, log, pi, sqrt
from statistics import NormalDist

import numpy as np


def check(actual, displayed, digits=None):
    tol = 1e-10 if digits is None else 0.5 * 10 ** (-digits) + 1e-12
    np.testing.assert_allclose(actual, displayed, atol=tol, rtol=0)


def ranks(v):
    """All sample arrays used here have distinct values."""
    np.testing.assert_equal(np.unique(v).size, v.size)
    return v.argsort().argsort() + 1


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def score_diagnostics():
    x = np.repeat([-1., 0., 1.], 2)
    y = np.repeat([0, 40, 10], 2) + np.tile([100, -100], 3)
    for pair, ic, pnl in [([1/3]*3, .0402, 4.08), ([.1, .4, .5], -.0506, -5.13)]:
        p = np.repeat(pair, 2) / 2
        xc, yc = x - p @ x, y - p @ y
        f = xc / sqrt(p @ xc**2)
        w = p * f
        check([w.sum(), w @ f], [0, 1])
        check(w @ y, pnl, 2)
        check(w @ y / sqrt(p @ yc**2), ic, 4)

    rho = np.array([.01, .03, .05, .10, .15])
    check(6 / pi * np.arcsin(rho/2), [.0095, .0286, .0478, .0955, .1434], 4)
    check(2 / pi * np.arcsin(rho), [.0064, .0191, .0318, .0638, .0959], 4)
    # Integrate the uniform examples with Gauss-Legendre weights.
    x, w = np.polynomial.legendre.leggauss(12)
    w /= 2
    for m, linear_ic in [(x**3, .0458), (x**2 - 1/3, 0.)]:
        var_y = 400 * (w @ m**2)
        check(w @ (x*m) / sqrt((w @ x**2)*var_y), linear_ic, 4)
        check(sqrt((w @ m**2)/var_y), .05)
    check(((.9 + .1*x)**2 - 1/3) @ w, .48)
    k = np.array([2, 5, 10, 20])
    check(100 * np.sqrt(1-1/k**2), [86.60, 97.98, 99.50, 99.87], 2)
    scales = np.array([0, 1., 1/3])
    check(100**2 + (30*scales)**2 - 2*.10*100*30*scales, [10000, 10300, 9900])
    print("Sections 1-4: weighted trades, population ranks, nonlinear scores and calibration OK")


def stock_panel():
    rng = np.random.default_rng(1973)
    panel = []
    for _ in range(120):
        z, v, eps = rng.standard_normal((3, 200))
        x = .6*z + .8*v
        f = (x - x.mean()) / x.std()
        y = 2*f + 3*z + 100*eps
        panel.append([corr(f, y), corr(ranks(f), ranks(y))])
    panels = np.array(panel)
    avg, sd = panels.mean(axis=0), panels.std(axis=0, ddof=1)
    check(avg, [.0439, .0393], 4)
    check(sd, [.0693, .0691], 4)
    check(100*(panels > 0).mean(axis=0), [74.17, 70.83], 2)
    check(avg/sd, [.634, .569], 3)
    print("Section 5: Pearson and rank IC, mean, sample SD and information ratio")
    print(np.column_stack([avg, sd, avg/sd]))

    normal = NormalDist()
    q = np.array([.5, .3, .2, .1, .05, .01])
    z = np.array([normal.inv_cdf(1-p) for p in q])
    spread = np.array([2*normal.pdf(a) for a in z]) / q
    check(z, [0, .524, .842, 1.282, 1.645, 2.326], 3)
    check(spread, [1.596, 2.318, 2.800, 3.510, 4.125, 5.330], 3)
    check(spread*q, [.798, .695, .560, .351, .206, .053], 3)
    print("Section 6: conditional spreads and mean timing payoffs OK")

    f = np.arange(1., 7.)
    w = (f - f.mean()) / (6*f.std())
    y = np.array([0., -150., 50., 250., 150., -200.])
    for last, ic, cos, sd_pct, pnl in [(-200, .0310, .1083, 1.572, 4.88),
                                        (-250, -.0432, .0252, 1.694, -7.32)]:
        y[-1] = last
        check([corr(f, y), corr(ranks(f), ranks(y)), y@f/np.linalg.norm(y)/np.linalg.norm(f)],
              [ic, .0286, cos], 4)
        check(y.std()/100, sd_pct, 3)
        check(w@y, pnl, 2)
        check(w@y, corr(f, y)*y.std())
        h = (f - f.mean()) / f.std(ddof=1)
        check(h@y/5, corr(f, y)*y.std(ddof=1))
    check(np.mean(np.array([.10, -.05])*[100, 400]), -5)

    f = np.array([1., 2., 3., 5., 6., 7.])
    y = np.array([58., -116., 70., 72., -109., 70.])
    z = np.repeat(np.eye(2), 3, axis=0)
    check(np.polyfit(f, y, 1)[0], 52/28)
    check(np.linalg.lstsq(np.column_stack([f, z]), y, rcond=None)[0][0], 2.5)
    for weights in [np.ones(6), np.arange(1., 7.)]:
        u = f - z @ np.linalg.solve(z.T @ (weights[:, None]*z), z.T @ (weights*f))
        trade = weights*u / (weights @ (u*u))
        check(z.T @ trade, np.zeros(2))
        check(f @ trade, 1.)
        fit = np.linalg.lstsq(np.sqrt(weights[:, None])*np.column_stack([f, z]),
                             np.sqrt(weights)*y, rcond=None)[0]
        check(trade @ y, fit[0])
    print("Sections 8-9: six-stock stress test, OLS and WLS replication OK")


def trading():
    # Integrate over a uniform angular grid, independent of the arcsine formula.
    angle = (np.arange(1000000) + .5)*2*pi/1000000
    x, z = np.cos(angle), np.sin(angle)
    def hit(r):
        return np.mean(x*(r*x + sqrt(1-r*r)*z) > 0)
    skill = [.01, .02, .03, .05, .075, .10, .15]
    check([100*hit(r) for r in skill], [50.32, 50.64, 50.96, 51.59, 52.39, 53.19, 54.79], 2)
    check(.55*9 - .45*11, 0.)
    r = .10
    check([r/sqrt(1+r*r), r*sqrt(2/pi)/sqrt(1-r*r*2/pi)], [.0995, .0800], 4)
    check(sqrt(2 / 1.5), 1.155, 3)
    correlations = [0, .01, .05, .1, .3, .5]
    breadth = []
    for c in correlations:
        cov = np.full((100, 100), c, float)
        np.fill_diagonal(cov, 1.)
        breadth.append(1/cov.mean())
    check(breadth, [100, 50.25, 16.81, 9.17, 3.26, 1.98], 2)
    persist = np.array([0., .5, .9, .99])
    linear_cost = 2*np.sqrt((1-persist)/pi)
    sign_cost = np.array([2*(1-hit(a)) for a in persist])
    check(linear_cost, [1.128, .798, .357, .113], 3)
    check(sign_cost, [1., .667, .287, .090], 3)
    check(linear_cost/10, [.113, .080, .036, .011], 3)
    check([.50-linear_cost[2], 10*linear_cost[2]], [.143, 3.568], 3)
    print("Sections 10, 23-26: sign accuracy, Sharpe, correlated breadth, costs OK")

    # Integrate the conditional net payoff over both tails, b = k = 1 bp.
    nodes, weights = np.polynomial.legendre.leggauss(96)
    def threshold(z):
        x = z + (10-z)*(nodes+1)/2
        density = np.exp(-x*x/2) / sqrt(2*pi)
        prob = (10-z)*(weights @ density)
        net = (10-z)*(weights @ ((x-1)*density))
        return prob, net, net/prob
    p, n, conditional = np.array([threshold(z) for z in [0, 1, 2]]).T
    check(100*p, [100, 31.73, 4.55], 2)
    check(n, [-.2021, .1666, .0625], 4)
    check(conditional, [-.202, .525, 1.373], 3)
    thresholds = np.linspace(0, 3, 301)
    check(thresholds[np.argmax([threshold(z)[1] for z in thresholds])], 1.)
    w = np.linspace(-3, 3, 6001)
    for u in [.5, 0]:
        for alpha in [-1., 0., 1.5, 2., 3.]:
            direct = w[np.argmax(alpha*w - w*w - abs(w-u))]
            check(direct, np.clip(u, (alpha-1)/2, (alpha+1)/2))
    print("Section 27: participation, net per opportunity, net per trade")
    print(np.column_stack([p, n, conditional]))

    # Direct covariance matrices of observations for all 30 lookbacks.
    rows = []
    for length in range(1, 31):
        idx = np.arange(length+1)
        state = .9**np.abs(idx[:, None] - idx)
        obs = state + 2.25*np.eye(length+1)
        a = np.ones(length+1)
        a[-1] = 0
        scale = sqrt(a @ obs @ a)
        delta = (a - a[::-1])/scale
        gross = a @ state[:, 0]/scale
        traded = sqrt((2/pi)*(delta @ obs @ delta))
        rows.append([gross/sqrt(101), gross, traded, gross-.5*traded, gross-2*traded])
    grid = np.array(rows)
    check(np.argmax(grid[:, [1, 3, 4]], axis=0)+1, [5, 8, 15])
    selected = grid[np.array([1, 3, 5, 8, 10, 15, 20, 30])-1]
    check(selected[:, 0], [.0552, .0697, .0714, .0690, .0664, .0596, .0535, .0442], 4)
    check(selected[:, 1:], [
        [.555,.960,.075,-1.364], [.700,.463,.469,-.226], [.718,.323,.557,.073],
        [.693,.231,.578,.232], [.667,.197,.569,.273], [.599,.148,.525,.302],
        [.538,.122,.477,.293], [.444,.094,.397,.257]], 3)
    crossing = (grid[4,1] - grid[14,1])/(grid[4,2] - grid[14,2])
    check(crossing, .68, 2)
    print("Section 28: cost-optimal lookbacks 5, 8, 15, crossover", crossing)


def inference():
    t = .05*sqrt(1998/(1-.05**2))
    check(t, 2.24, 2)
    # Numerically integrate Student's density over the central interval.
    x, w = np.polynomial.legendre.leggauss(64)
    df = 1998
    norm = exp(lgamma((df+1)/2) - lgamma(df/2) - .5*log(df*pi))
    p = 1 - t*norm*(w @ (1+(t*x)**2/df)**(-(df+1)/2))
    check(p, .025, 3)
    ci = np.tanh(atanh(.05) + np.array([-1,1])*1.96/sqrt(1997))
    check(ci, [.006, .094], 3)

    gamma = np.array([.010, .004, .001])
    hac = gamma[0] + 2*gamma[1:] @ np.array([2/3, 1/3])
    se = np.sqrt(np.array([gamma[0], hac])/250)
    check(hac, .016)
    check(se, [.00632, .008], 5)
    check(.015/se, [2.37, 1.88], 2)
    print("Section 29: t, p, Fisher interval, HAC SE", t, p, ci, se[-1])

    product = np.array([.9*0, .5*.5, .8*.625, .9*8/9])
    eff = 2000*(1-product)/(1+product)
    check(eff, [2000, 1200, 667, 222], 0)
    check(1/np.sqrt(eff), [.0224,.0289,.0387,.0671], 4)
    rows = []
    for h, phi in [(1,.9),(30,0),(30,.5),(30,.9),(30,.99)]:
        k = np.arange(1,h)
        inflation = 1 + 2*(phi**k) @ ((1-k/h)*(1-k/2000))
        neff = 2000/inflation
        rows.append((inflation, neff, .05*sqrt(neff)))
    v, n, z = np.array(rows).T
    check(v, [1.,1.,2.86,13.22,27.07], 2)
    check(n, [2000,2000,698,151,74], 0)
    check(z, [2.24,2.24,1.32,.62,.43], 2)
    print("Sections 30-31: dependence and overlap OK")

    check(100*(1-.95**100), 99.4, 1)
    ps = np.array([.004, .017, .026, .080, .310])
    check(np.flatnonzero(ps <= .05*np.arange(1,6)/5)[-1]+1, 3)
    normal = NormalDist()
    g = .5772156649015329
    benchmarks = [0.]
    for m in [10, 50, 100, 1000]:
        q1 = normal.inv_cdf(1-1/m)
        q2 = normal.inv_cdf(1-exp(-1)/m)
        benchmarks.append(.032*((1-g)*q1 + g*q2))
    score, skew, kurt = .10, -.5, 6.
    se = sqrt((1-skew*score + (kurt-1)*score**2/4)/999)
    dsr = [normal.cdf((score-b)/se) for b in benchmarks]
    check(benchmarks, [0,.050,.073,.081,.104], 3)
    check(dsr, [.999,.936,.798,.720,.449], 3)
    print("Section 32: multiplicity, null benchmark, DSR")
    print(np.column_stack([benchmarks, dsr]))

    for start in [101, 121, 141]:
        train = [i for i in range(1, start) if i+5 < start]
        check(max(train), start-6)
    contrast = np.array([1., -1.])
    cov = .5**2 * np.array([[1., .92], [.92,1.]])
    paired = sqrt(contrast @ cov @ contrast)
    check(paired, .20)
    check(sqrt(np.trace(cov)), .71, 2)
    check(.30/paired, 1.5)
    check(.30 + 1.96*paired*contrast[::-1], [-.09,.69], 2)
    print("Section 33: label maturity and paired comparison OK")


def reading_examples():
    # Opening ledger and matrix primer
    pnl = .05*200
    scaled = pnl*.4/.8
    ledger = scaled + np.cumsum([0, -1, -.5, -.4*4])
    check([pnl, *ledger], [10, 5, 4, 3.5, 1.9])
    check(ledger[-1]*1e8/1e4, 19000)
    h = np.array([.1, -.1])
    var = h @ [[10000, 6000], [6000, 22500]] @ h
    check(var, 205)
    check(sqrt(var), 14.32, 2)

    # Practice I. Use average ranks for ties after clipping.
    def midrank(a):
        return np.array([(a < v).sum()+.5*((a == v).sum()+1) for v in a])
    x = np.array([-9, -2, -1, 1, 2, 9])
    y = np.array([60, -120, 110, -130, 10, 70])
    for score, ic, rank_ic, gross in [(x, .0368, .0857, 4.58),
                                      (x.clip(-2, 2), .0413, .0883, 4.)]:
        check(corr(score, y), ic, 4)
        check(corr(midrank(score), midrank(y)), rank_ic, 4)
        check(score @ y/abs(score).sum(), gross, 2)

    x, state, noise, report_index = np.indices((2, 2, 2, 4)).reshape(4, -1)*2-1
    report = np.where(report_index == -1, -state, state)
    y = 4*x*state + sqrt(9984)*noise
    for forecast, ic, mse in [(4*x*state, .04, 9984), (2*x*report, .02, 9996),
                              (4*x*report, .02, 10000)]:
        check(corr(forecast, y), ic)
        check(np.mean((y-forecast)**2), mse)

    # Practice II. Same IC, opposite outcomes for concentrated portfolios.
    x = np.arange(-5, 6, 2)
    q = np.array([1, -2, 1, -1, 2, -1])
    for y, outer, pair in [(2*x+100*q, -90, 58), (2*x-100*q, 110, -42)]:
        check(corr(x, y), .0482, 4)
        check((y[-1]-y[0])/2, outer)
        check((y[-2:].sum()-y[:2].sum())/4, pair)
        check(x @ y/abs(x).sum(), 7.78, 2)
    print("Reading examples and Practices I-II OK")


if __name__ == "__main__":
    reading_examples()
    score_diagnostics()
    stock_panel()
    trading()
    inference()
