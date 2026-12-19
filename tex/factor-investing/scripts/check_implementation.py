"""Deterministic checks for Parts XIX–XXVI. No market data are required."""
from itertools import product
import numpy as np


def check(x, y, tol=1e-10):
    np.testing.assert_allclose(x, y, atol=tol, rtol=0)


def observations():
    f, e, d, z = np.asarray(list(product((-1., 1.), repeat=4))).T
    y = 5*f + np.sqrt(9975)*z
    check(np.corrcoef([f+e, f+(e+d)/2, y])[:2, 2], [.0354, .0408], .00005)
    check(np.mean([3]*4+[-7]), 1)
    check((1-.8*.5)*.001*1e4, 6)
    check(.05/np.sqrt(1.01), .0498, .00005)
    check(2*49+2, 100)
    check(np.sum(.8*.2**np.arange(40)), 1)
    # §§105–110. Same vendor agreement, different signal reliability.
    for r, c, retained in [(.25, 0, np.sqrt(.8)), (1, .6, np.sqrt(.5))]:
        x1 = f + np.sqrt(r)*e
        x2 = f + np.sqrt(r)*(c*e+np.sqrt(1-c*c)*d)
        check(np.corrcoef(x1, x2)[0, 1], .8)
        check(np.corrcoef(x1, y)[0, 1], retained*.05)
    original = .03*z+np.sqrt(1-.03**2)*f
    # Construct a revision orthogonal to the original score.
    revision = .02*(z-.03*original)/(1-.03**2) + np.sqrt(.01-.02**2/(1-.03**2))*d
    check(np.cov([original, revision, z], ddof=0)[1], [0, .01, .02])
    check(np.corrcoef(original+revision, z)[0, 1], .0498, .00005)
    check([.8*.2**j for j in range(3)]+[.2**3], [.8,.16,.032,.008])
    # §§111–112. Gaussian quadrature integrates all polynomial moments here.
    nodes, weights = np.polynomial.hermite_e.hermegauss(4)
    weights /= np.sqrt(2*np.pi)
    x, z, xp, eps = [v.ravel() for v in np.meshgrid(*([nodes]*4), indexing="ij")]
    w = np.prod(np.meshgrid(*([weights]*4), indexing="ij"), axis=0).ravel()
    u = (z*z-1)/np.sqrt(2)
    y = 5*x*u+np.sqrt(9975)*eps
    check([w@(v*y)/np.sqrt((w@(v*v))*(w@(y*y))) for v in (x,z,x*z,x*u)],
          [0, 0, 0, .05])
    check([w@((y-v)**2) for v in (5*x*u, 0, 5*xp*u)], [9975, 10000, 10025])
    diff = np.repeat([48, -52], [51, 49])
    check([np.mean(diff>0), diff.mean(), np.maximum(-diff,0).mean(),
           np.maximum(diff,0).mean()], [.51, -1, 25.48, 24.48])
    check(.9*(3-(.9*3+.1)), .18)
    # OLS and minimum-norm solutions via unit noise impulses.
    X = np.array([[1., 2.], [3., 1.], [2., -1.]])
    for A in (X, X.T):
        B = np.linalg.lstsq(A, np.eye(len(A)), rcond=None)[0]
        check((B*B).sum(), np.trace(np.linalg.inv(X.T@X)))


def panel():
    # Compare the two-way sum with direct enumeration of ordered pairs.
    t = np.array([[1., 3., 2.], [-3., -1., -2.]])
    cells = list(np.ndindex(t.shape))
    direct = sum(t[i]*t[j] for i in cells for j in cells if i[0]==j[0] or i[1]==j[1])
    check(direct, sum((t.sum(k)**2).sum() for k in (0, 1))-(t*t).sum())
    check(10025-np.average([10020, 10025], weights=[.6, .4]), 3)
    check(1/(.05/5000+.10/2000+.85/1e7), 16643, .5)
    U = np.array([[1, -1], [-1, 1]])
    check(sum((U.sum(i)**2).sum() for i in (0, 1))-(U**2).sum(), -4)
    check(10000*(1+1/500), 10020)
    check(np.average([5, 1], weights=[.1*4, .9*2/3]), 2.6)
    # Sum squared responses to unit measurement and drift innovations.
    loss = []
    for L in range(1, 121):
        drift = np.tril(np.ones((L, L)), -1).mean(axis=0)
        loss.append(300/L + drift@drift)
        check(loss[-1], 300/L+(L-1)*(2*L-1)/(6*L))
    check(np.argmin(loss)+1, 30)
    check([loss[29], loss[59]], [19.51, 24.50], .005)
    costs = [np.mean(np.arange(K))+10/K for K in range(1, 10)]
    check(np.flatnonzero(costs == np.min(costs))+1, [4, 5])


def economics():
    M = np.array([1.04, .96])
    check(M @ [[-96, -48], [104, 54]]/2, [0, .96])
    V = np.diag([1., 4.])
    w = np.linalg.solve(V, [.3, .4])
    check(w@V@w, .13)
    check(150/np.sqrt(1000*.1**2), 47.4, .05)
    for n in (2, 4):
        # Solve simultaneous best responses.
        sizes = np.linalg.solve(2*np.eye(n)+np.ones((n, n)), np.full(n, 6.))
        check(6-sizes.sum(), 12/(n+2))


def portfolios():
    # §10: passive drift without a change in targets.
    marked = np.array([.51, .5])
    check(abs(marked/marked.sum()-.5).sum(), 1/101)
    # §49: solve a budget-neutral trade with and without the style term.
    # Both constrained optima are projections of the scalar unconstrained fit.
    v = np.array([[5., 1.], [1., 3.]])
    direction = np.array([1., -1.])
    for beta, gamma, cap in product([-.4, 0., .3], [-1., .5], [0., .05, .3]):
        lam = .5
        curvature = lam*direction@v@direction
        pos = np.clip(np.array([beta+gamma,beta])/curvature, -cap, cap)
        dist = (pos[0]-pos[1])*direction
        assert lam*dist@v@dist <= 2*cap*abs(gamma)+1e-12
    # §131: direct constrained minimum using the full KKT system.
    A = np.array([[1., 1., 1.], [1., 0., 0.]])
    V = .04*np.eye(3)
    rhs = np.array([0., -.03])
    system = np.block([[V, A.T], [A, np.zeros((2,2))]])
    h = np.linalg.solve(system, np.r_[np.zeros(3), rhs])[:3]
    check(h, [-.03,.015,.015])
    check(h@V@h, rhs@np.linalg.solve(A@np.linalg.solve(V,A.T), rhs))
    check(.001*(20-8), .012)
    check(100*(.009-.008)/(9-8), .1)
    # §138: contributions net of external cash.
    wealth, cash, pnl = 100., 0., 0.
    for flow, ret in [(20., .02), (-40., -.01)]:
        cash += flow
        pnl += (wealth+flow)*ret
        wealth = (wealth+flow)*(1+ret)
    check(wealth-100-cash, pnl)
    check(min(.0012/.6, .002/.4), .002)
    check(.001*50, .05)
    check(np.linalg.norm([-.03,.015,.015])*.2*100, .735, .0005)
    check(40*(1-3/4), 10)
    check(1/np.sum(np.square([.7,.1,.1,.1])), 1.92, .005)
    for rho, te in [(.98, .002), (.5, .01)]:
        h = np.array([.05, -.05])
        check(np.sqrt(h@np.array([[1,rho],[rho,1]])@h)*.2, te)
    check(20*.005-500*.005**2, .0875)
    check(50*100/1e6*1e4, 50)
    check(.6-.4, .2)
    check(.02*30*np.sum(.4**np.arange(1, 100)), .4)
    check(120*np.array([.5,.5])-[60,40], [0,20])
    check(2-.05*50, -.5)
    x = np.arange(0., 4.001, .001)
    gain = 5*x+3*(4-x)-(x*x+(4-x)**2)/2
    check(x[np.argmax(gain)], 3)
    x = x[1:]
    check(x[np.argmin(.25/x**2+np.sqrt(x))], 1)


def market():
    # §145: a common constant cancels, independent fitted centers do not.
    x, e, *training = np.asarray(list(product((-1., 1.), repeat=6))).T
    y = .04*x + np.sqrt(1-.04**2)*e
    check(np.corrcoef(x-.5, y)[0,1], .04)
    check(np.corrcoef(x-np.mean(training, axis=0), y)[0,1], .04/np.sqrt(1.25))
    check(np.sqrt(np.array([3000,4000])@[[1.,.5],[.5,1.]]@[3000,4000]),6083,.5)
    check((5*18+1+1)/25, 3.68)
    check(np.mean(1.5*2**(-np.array([0.,20.])/10))-1, -.0625)
    check(1.5*2**(-1)-1, -.25)
    check(.2*.01*1e4, 20)
    check(1e4*np.log(1.02)/30, 6.60, .005)
    check(101/100*105/106-1, 5/10600)
    score = np.array([.03, .04])
    vol = np.array([.01, .02])
    check(1e4*score*vol, [3, 8])
    qty = 5000*score/np.linalg.norm(score)/vol/[50000,40000]
    check(qty, [6,5])
    check(1/np.sqrt(1.25), .894, .0005)
    check(np.array([1,-.8])@[[5,4],[4,5]]@[1,-.8], 1.8)
    a,b,c,u,v = np.array(list(product((-1., 1.), repeat=5))).T
    check(np.corrcoef(-(np.sqrt(18)*u+b-a), np.sqrt(18)*v+c-b)[0,1], .05)
    check(np.mean([20/100,20/400]), .125)
    check(np.average([.3,-.1], weights=[10,90]), -.06)
    check(4*np.sum(.6**np.arange(100)), 10)
    check(10*np.log2(1.5), 5.85, .005)
    check(1.5*(2**(-.4)-2**(-.6)), .147, .0005)
    x = np.linspace(0,10,10001)
    check(x[np.argmax(2*np.sqrt(x)+np.sqrt(10-x))], 8)


if __name__ == "__main__":
    for test in (observations, panel, economics, portfolios, market):
        test()
        print(test.__name__, 'OK')
