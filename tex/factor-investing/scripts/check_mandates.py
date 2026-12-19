"""Reproduce the constructed examples in Parts XXIX–XXXIII with NumPy and SciPy."""
from itertools import permutations, product
from math import sqrt

import numpy as np
from numpy.testing import assert_allclose
from scipy.stats import chi2, norm


def measurement():
    # 166–167. Sum a whole block of correlations before aggregating groups.
    assert_allclose(sqrt(.070**2 - .060**2), .0361, atol=.00005)
    for size, groups, target in [(50, 20, .00394), (50, 40, .00197), (100, 20, .00347)]:
        eye = np.eye(size)
        block = (.2 + .8*eye) * (.3 + .7*eye)
        variance = groups*block.sum() / (groups*size)**2
        assert_allclose(variance, target)
    assert_allclose([1/.00394, sqrt(.00394)], [253.8071, .06277], atol=.00005)
    # 168. Rows load on the common feature and independent innovations.
    load = np.array([[1, 0, 0], [.8, .6, 0], [.8, 0, .6]])
    gram = load @ load.T
    assert_allclose(gram, gram[[0, 2, 1]][:, [0, 2, 1]])
    assert_allclose(gram[1, 2], .64)
    assert_allclose((1+3)/(1+99), .04)
    # 169–170. Enumerate the unknown pairings, then partial out the own signal.
    for known, bounds in [(2000, [.016, .024]), (200, [-.002, .006])]:
        ic = [(known + np.dot([-1, 1], y))/100000 for y in permutations([-200, 200])]
        assert_allclose(sorted(ic), bounds)
    assert_allclose(np.linalg.solve([[1, .5], [.5, 1]], [3, 3]), [2, 2])
    network = np.diag([.4, .4], -1)
    assert_allclose(np.linalg.solve(np.eye(3)-.5*network, [5, 0, 0]), [5, 1, .2])
    # 171. Minimize total squared error including the shared return shock.
    moment = np.diag([9, 16]) + 10000
    weights = np.linalg.solve(moment, np.ones(2))
    weights /= weights.sum()
    loss = weights @ moment @ weights
    assert_allclose(weights, [.64, .36])
    assert_allclose([loss-10000, (10009-loss)/200], [5.76, .0162])


def exposures():
    # 172–173. Full covariance and exact conditional coverage.
    h = np.repeat([.002, -.002], 50)
    g = np.sign(h)*.4
    cov = .2**2*np.eye(100) + .1**2*np.outer(g, g)
    assert_allclose(sqrt(h @ cov @ h), .00894, atol=.000005)
    interval = norm(.1, .12)
    assert_allclose(interval.cdf(.3)-interval.cdf(-.3), .9518, atol=.00005)
    margins = .3 - norm.ppf(1-.025/np.array([1, 10]))*.08
    assert_allclose(margins, [.1432, .0754], atol=.00005)
    # 174–176. Enumerate the envelope and check marginal risk contributions.
    x = np.linspace(0, 1, 1001)
    va = (4*x)**2 + (8*(1-x))**2
    worst = np.maximum(va, va[::-1])
    assert_allclose([x[worst.argmin()], worst.min(), va[800], worst[800]], [.5, 20, 12.8, 41.6])
    assert_allclose([va[650], va[350], (va[650]+va[350])/2], [14.6, 29, 21.8])
    v = np.array([[16, -6], [-6, 4]])
    rc = v.sum(axis=1)/sqrt(v.sum())
    assert_allclose(rc, [3.536, -.707], atol=.0005)
    assert_allclose(rc.sum(), sqrt(8))
    for w, share in [([2/3, 1/3], .5), ([.8, .2], .2)]:
        contributions = (np.array([4, 8])*w)**2
        assert_allclose(contributions[1]/contributions.sum(), share)
    # 177. Solve the interior hitting-time equations with absorbing boundaries.
    q = np.diag(np.full(18, .5), 1)
    times = np.linalg.solve(np.eye(19)-q-q.T, np.ones(19))
    assert_allclose(times[[9, 17]], [100, 36])
    positions = np.array([[.4, .2, .4], [.3, .4, .3]]) * [1, 1, 1.02]
    exposure = positions @ [-1, 0, 1] / positions.sum(axis=1)
    assert_allclose(exposure[0]-exposure[1], .00197, atol=.000005)


def paths():
    # 178. Distinguish a realized sum of squares from an ex ante probability.
    a, b = np.array([.001, -.002]), np.array([.003, .004, -.001])
    ss = sum(len(x)*x.var() for x in (a, b))
    ss += len(a)*len(b)/(len(a)+len(b))*(a.mean()-b.mean())**2
    assert_allclose(ss, len(np.r_[a, b])*np.r_[a, b].var())
    budget = .06**2-.08**2/2
    limit = sqrt(252*budget/chi2.ppf(.95, 126))
    assert_allclose([sqrt(2*budget), limit], [.0283, .0257], atol=.00005)
    # 179. Include opening wealth when locating the running peak.
    moves = np.array(list(product([.99, 1.01], repeat=3)))
    wealth = np.column_stack((np.ones(8), moves.cumprod(axis=1)))
    dd = 1-wealth/np.maximum.accumulate(wealth, axis=1)
    assert_allclose([(dd.max(axis=1) >= .019).mean(), (wealth[:, -1] <= .981).mean()], [3/8, 1/8])
    # 180–181. Compute exact growth and both benchmark-relative wealth ratios.
    growth = np.log1p(np.outer([1, 2], [.01, -.01])) @ [.505, .495]
    assert_allclose(growth, [.000050, -1.33e-8], atol=1e-9)
    index = np.array([.98, 1.02])
    relative = (index + .002*np.eye(2)).prod(axis=1)/index.prod()
    assert_allclose(1e4*(relative[0]-relative[1]), .8, atol=.001)
    # 182–183. Drawdown limits and the response of a recursive forecast.
    dd = np.array([.08, .06])
    assert_allclose((.1-dd)/(.05*(1-dd)), [.435, .851], atol=.0005)
    assert_allclose(92-40*.07, 89.2)
    v = 1
    for _ in range(10):
        v = .94*v+.06*4
    assert_allclose(2/sqrt(v), 1.30, atol=.005)


def trading():
    # 184–186. Volumes, correlated fills and impact of two half orders.
    assert_allclose(1e5*np.exp(.4*norm.ppf(.05)), 51800, atol=50)
    order = np.array([50, -50])
    cov = .2**2*np.array([[1, .5], [.5, 1]])
    assert_allclose([order @ [.8, .6], sqrt(order @ cov @ order)], [10, 10])
    kernel = .8**np.abs(np.subtract.outer(np.arange(4), np.arange(4)))
    split = np.array([.5, 0, 0, .5])
    assert_allclose(split @ kernel @ split, .756)
    # 187–188. Count shared time once, then simulate capacity one day at a time.
    x, y = np.array([0, 2, 5]), np.array([0, 3, 5])
    length = np.minimum.outer(x[1:], y[1:])-np.maximum.outer(x[:-1], y[:-1])
    assert_allclose(length.clip(min=0), [[2, 0], [1, 2]])
    for speed, days, residual in [(1, 5, .4), (.5, 10, 3.7)]:
        sizes = np.array([6., 3., 1.])
        for day in range(1, days+1):
            assert sizes.sum() > 1e-10
            sizes = np.maximum(0, sizes-speed*np.array([3, 1, .2]))
            if day == 3:
                assert_allclose(sizes.sum(), residual)
        assert_allclose(sizes, 0, atol=1e-10)
    # 189. Joint fills, just one leg and no fill.
    q = np.array([.64, .75, .60])
    mass = np.column_stack((q, .8-q, .8-q, q-.6))
    assert_allclose(mass.sum(axis=1), 1)
    assert_allclose(mass @ [3, -4, -4, 0], [.64, 1.85, .2])


def capital():
    # 190. Verify financing, return and variance with an explicit loading matrix.
    load = np.array([[1, 0, 0], [0, 1, 0], [0, .5, 1]])
    w = np.array([[.5, .5, 0], [.2, .4, .4]])
    assert_allclose(w.sum(axis=1), 1)
    assert_allclose(w @ load @ [1, 3, 0], 2)
    assert_allclose(((w @ load)**2) @ [100, 100, 16], [50, 42.56])
    # 191–193. Compare investment rules in the same objective.
    alpha = np.array([14, 2])
    h = np.array([min(1, alpha.mean()/10), np.minimum(1, alpha/10).mean()])
    assert_allclose(h, [.8, .6])
    assert_allclose((8*h-5*h**2) @ [1, -1], .2)
    for b, target in [([1, 1], 1), ([1, -1], 2)]:
        matrix = 2*np.eye(2)+np.outer(b, b)
        joint = np.linalg.solve(matrix, [4, 4])
        assert_allclose(joint, target)
        if target == 1:
            delta = joint-4/3
            assert_allclose(delta @ matrix @ delta/2, 4/9)
    x = np.linspace(0, 10, 1001)
    value = 5*x-.5*x*x+2*np.minimum(10-x, 6)
    assert_allclose([x[value.argmax()], value.max(), value[500]], [4, 24, 22.5])
    # 194. The cash calls have identical marginals in both scenarios.
    sale = np.maximum(np.array([0, 6, 6, 12])-8, 0)
    assert_allclose(np.array([[.9025, .0475, .0475, .0025], [.95, 0, 0, .05]]) @ sale, [.01, .2])
    # 195. Rows are observations, columns are health states.
    mass = np.array([[.8, .2], [.2, .8]]) * [.4, .6]
    assert_allclose(mass[:, 0]/mass.sum(axis=1), [8/11, 1/7])
    continuation = np.maximum(0, mass @ [4, -3]).sum()
    now = mass.sum(axis=0) @ [4, -3]
    assert_allclose([continuation, now+continuation-.2, .1*now+continuation-.2], [.92, .52, .70])


if __name__ == '__main__':
    for check in (measurement, exposures, paths, trading, capital):
        check()
    print('Sections 166-195 and exercises XXIX-XXXIII passed.')
