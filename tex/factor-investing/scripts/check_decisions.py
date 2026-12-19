"""Independent numerical checks for Parts X–XVIII. No network or data files."""
from itertools import permutations, product
from math import exp, factorial, sqrt

import numpy as np


def check(actual, expected, tol=1e-10):
    np.testing.assert_allclose(actual, expected, atol=tol, rtol=0)


def decisions():
    mu = np.array([3., 4.])
    V = np.diag([1e4, 4e4])
    # Enumerate the signed, equally weighted coordinate population in §51.
    population = [(sign*np.eye(2)[i], sign*(mu[i]+noise*sqrt(V[i, i])))
                  for sign, i, noise in product([-1, 1], [0, 1], [-1, 1])]
    x, y = map(np.array, zip(*population))
    check(np.corrcoef(x.T, y)[:2, 2], [.0134, .0179], 5e-5)
    check(mu/np.sqrt(V.diagonal()), [.03, .02])
    H = np.array([[4., 1.], [1., 2.]])
    h = np.linalg.solve(H, mu)
    error = np.array([.3, -.2])

    def utility(w):
        return w @ mu - .5*w @ H @ w

    check(utility(h)-utility(np.linalg.solve(H, mu+error)),
          .5*error @ np.linalg.solve(H, error))
    check(utility(2*h), 0)
    check((4*12 + 8*3)/(4+8), 6)
    A = np.ones((1, 2))
    K = np.block([[H, A.T], [A, np.zeros((1, 1))]])
    inv = np.linalg.inv(H)
    J = inv-inv @ A.T @ np.linalg.solve(A @ inv @ A.T, A @ inv)
    # Check the adjoint with a nonzero budget, to catch affine-map errors.
    def solve(s):
        return np.linalg.solve(K, np.r_[s, 1.])[:2]
    step = 1e-5
    got = (utility(solve(mu+error+step*error))-utility(solve(mu+error-step*error)))/(2*step)
    check(got, (mu-H @ solve(mu+error)) @ J @ error, 1e-8)
    check(J @ A.T, np.zeros((2, 1)))
    check(J.T @ H @ J, J)
    check(np.mean([max(3-c, 0) for c in [1, 6]]), 1)
    check(np.mean([m*np.clip(m, 0, 1)-.5*np.clip(m, 0, 1)**2 for m in [-2, 2]]), .75)
    v = [0, 4, 3, 5]
    phi = np.zeros(2)
    for order in permutations([0, 1]):
        mask = 0
        for i in order:
            new = mask | (1 << i)
            phi[i] += (v[new]-v[mask])/2
            mask = new
    check(phi, [3, 2])
    slopes = np.array([5, 4, 3, 1.9, 1.6, 1.2, .8, .4])
    risk = [4*j+slopes[j:] @ slopes[j:] for j in range(9)]
    check(np.argmin(risk), 3)
    check(risk[4]-risk[3], .39)


def risk_models():
    estimates = np.array(list(product([16., 56.], repeat=2)))
    fixed = np.mean(36/estimates[:, 0])
    selected = np.mean(36/estimates.min(axis=1))
    check([fixed, selected, selected-fixed], [1.446, 1.848, .402], .0005)
    for count, expected in [(2, 26), (3, 21)]:
        check(np.mean([min(x) for x in product([16, 56], repeat=count)]), expected)
    check(np.linalg.cond(.8*np.diag([.25, 2.25])+.2*np.eye(2)), 5)
    z = np.tile([-1., 1.], 200)
    base = 200**2*np.eye(400)
    full = base + 100*np.outer(z, z)
    check((z @ full @ z)/(z @ base @ z), 2)
    check((z @ (full-np.diag(full.diagonal())) @ z)/(z @ (full-base) @ z), 399/400)
    # Relative perturbation bound and exact inverse remainder.
    B = np.array([[.1, -.15], [-.15, -.2]])
    a = np.array([3., 4.])
    w = np.linalg.solve(np.eye(2)+B, a)
    b = np.linalg.norm(B, 2)
    check(w-a+B@a, np.linalg.solve(np.eye(2)+B, B@B@a))
    assert np.linalg.norm(w-a+B@a) <= b*b*np.linalg.norm(a)/(1-b)
    t = np.linspace(0, 5, 10001)
    check(t[np.argmax((5-2)*t-1.5*t*t)], 1)


def dynamics():
    # Solve a long deterministic conditional-mean path with a free terminal
    # position. Its first action converges to the stationary feedback rule.
    for beta, q, eta, rho in [(.8, .6, 1, .5), (.95, 1, 5, .9), (.5, 3, 2, -.4), (.99, 1, 12, .3)]:
        n = 150
        u, s = (2., 1.) if beta == .8 else (.6, 2.)
        m = q+(1+beta)*eta
        a = 2*eta/(m+sqrt(m*m-4*beta*eta*eta))
        w = a*u+a*s/(eta*(1-beta*rho*a))
        if beta == .8:
            check([a, w], [.5, 1.625])
        system = (m*np.eye(n) - np.diag(np.full(n-1, eta), -1)
                  - np.diag(np.full(n-1, beta*eta), 1))
        system[-1, -1] -= beta*eta
        rhs = s*rho**np.arange(n)
        rhs[0] += eta*u
        check(np.linalg.solve(system, rhs)[0], w)
    check(.848/.316, 2.68, .005)
    check(np.diff([0, 4, 7, 6]), [4, 3, -1])
    for exit_fee, target in [(0, 1), (1, 5/8)]:
        check(np.linalg.solve([[3, -1], [-1, 2+exit_fee]], [0, 5])[0], target)
    x = np.linspace(-5, 5, 10001)
    for b in [-4, -1, .5, 2., 3.]:
        check(x[np.argmax(b*x-x*x-2*np.abs(x))], np.sign(b)*max(0, abs(b)-2)/2)


def trading():
    check(5-2*sqrt(16/9), 3-.5*sqrt(16/9))
    x = np.linspace(0, 1, 10001)
    costs = x**1.5+2*(1-x)**1.5
    check(x[np.argmin(costs)], .8)
    check(np.min(costs), 2/sqrt(5))
    check(3*sqrt(.4)-1.5*sqrt(.6), .735, .0005)
    check(np.linalg.eigvalsh([[1, 1.2], [1.2, 1]])[0], -.2)
    profit = x*(1-np.sqrt(x))
    check(x[np.argmax(profit)], 4/9, 5e-5)
    assert 0 < np.argmax(profit/np.sqrt((20*x)**2+4**2)) < np.argmax(profit)
    check(np.average([12, -8], weights=[.2, .8]), -4)
    check(np.average([12, -8], weights=[.8, .2]), 8)
    check(100*.08-(60*.05+20*.02-.2), 80*.02+60*.01+20*.04+20*.08+.2)
    for k in [.2, .5]:
        r = 2*(np.cosh(k)-1)
        path = np.sinh(k*np.arange(10, -1, -1))/np.sinh(10*k)
        check(np.diff(path, n=2), r*path[1:-1])
    check(np.maximum(np.array([3, 1, 0])-1, 0)/2, [1, 0, 0])
    check((1-.6)*4-.6, 1)
    for q in range(4):
        def fill(z):
            return 1-exp(-z)*sum(z**j/factorial(j) for j in range(q+1))
        check((fill(2+1e-5)-fill(2-1e-5))/2e-5, exp(-2)*2**q/factorial(q))
    check(10*exp(-2), 1.35, .005)


def states():
    # Enumerate the report table in §87. Cross each count with both signs
    # of X and both noise realizations, giving the stated conditional moments.
    counts = np.array([[90, 10], [50, 50]])
    S, Z = np.repeat(np.array(list(product([1, -1], repeat=2))),
                     counts.ravel(), axis=0).T
    X, noise = np.tile(list(product([1., -1.], repeat=2)), (S.size, 1)).T
    S, Z = np.repeat(S, 4), np.repeat(Z, 4)
    y = 4*S*X + sqrt(9984)*noise
    pos, neg = [S[Z == z].mean() for z in (1, -1)]
    check([pos, neg, -neg/pos], [2/7, -2/3, 7/3])
    fitted = 4*X*np.where(Z == 1, pos, neg)
    check(np.corrcoef([X, X*Z, fitted, y])[:-1, -1],
          [0, .016, .04*sqrt(4/21)])
    check(np.var(fitted)/np.var(4*X*S), 4/21)
    check(-1.5/sqrt(50000), -.00671, 5e-6)
    # Enumerate the full factorial population rather than assuming a group effect.
    g, u, v = np.array(list(product([-1., 1.], repeat=3))).T
    x, y = u+g/2, 4*u+100*v-12*g
    check(np.corrcoef(x, y)[0, 1], -.0177, .00005)
    for mask in (g > 0, g < 0):
        check(np.cov(x[mask], y[mask], ddof=0)[0, 1], 4)
    # Posterior from direct integration of the product of two densities.
    b = np.linspace(-25, 25, 50001)
    post = np.exp(-.5*((b-3)**2/4+(b+1)**2/12))
    post /= post.sum()
    check([post @ b, post @ (b-2)**2], [2, 3])
    f = .1+.8*2*.7*.3
    check([f, 5*.4-2*f], [.436, 1.128])
    llr = 60*((-.005-.035)**2-.005**2)/.02
    check(llr, 4.725)
    check(exp(llr)/(99+exp(llr)), .532, .0005)


def tails_and_accounting():
    # Deterministic midpoint grid for the shared-sign copula.
    x = (np.arange(10000)+.5)/5000-1
    u = np.r_[x, x]
    v = np.r_[x, -x]
    check(np.corrcoef(u, v)[0, 1], 0.)
    check(np.mean((u < -.98) & (v < -.98)), .005)
    losses = np.repeat([0, 2, 10], [94, 5, 1])
    check(np.mean(np.sort(losses)[-5:]), 3.6)
    check(min(t+np.maximum(0, losses-t).mean()/.05 for t in losses), 3.6)
    for tie in [.015, .02, .025]:
        check(np.array([tie, .04-tie, .01]) @ [2, 2, 10]/.05, 3.6)
    for steps, target in [([.9, .9, 1.2], .19), ([.9, 1.2, .9], .10)]:
        wealth = 100*np.cumprod([1]+steps)
        check(np.max(1-wealth/np.maximum.accumulate(wealth)), target)
    Q = np.array([[1., -1.], [1., 1.]])
    G = Q.T @ np.diag([1., 9.]) @ Q
    check(G, [[10, 8], [8, 10]])
    check(np.array([1, -.8]) @ G @ [1, -.8]/2, 1.8)
    for feedback, total in [(.3+.5, 5), (.3+.5/2, 2.22)]:
        check(np.sum(feedback**np.arange(160)), total, .005)
    check(.04*np.array([150, 100])+[-1, -2]-np.array([1, 1.5]), [4, .5])
    check(np.array([1, 1.1]) @ [[12, -2], [-8, -2]], [3.2, -4.2])
    table = np.array([[3, 1], [5, 2]])
    check([np.diff(table, axis=i).mean() for i in [0, 1]], [1.5, -2.5])
    t = np.arange(1., 1001.)
    check(np.sum(1/(t*(t+1))), 1-1/1001)


if __name__ == '__main__':
    for test in (decisions, risk_models, dynamics, trading, states, tails_and_accounting):
        test()
        print(test.__name__, 'OK')
