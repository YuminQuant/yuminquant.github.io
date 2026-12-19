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
    y = 5*f*e + np.sqrt(9975)*z
    check(np.corrcoef([f, e, f*e, y])[:-1, -1], [0, 0, .05])
    check(np.mean((y-5*d*e)**2-(y-5*f*e)**2), 2*np.var(5*f*e))
    check(np.mean([4]*3+[-9]*2), -1.2)
    check(.9*(3-(.9*3+.1)), .18)
    # OLS and minimum-norm solutions via unit noise impulses.
    X = np.array([[1., 2.], [3., 1.], [2., -1.]])
    for A in (X, X.T):
        B = np.linalg.lstsq(A, np.eye(len(A)), rcond=None)[0]
        check((B*B).sum(), np.trace(np.linalg.inv(X.T@X)))


def panel():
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
    check(.2*.01*1e4, 20)
    check(1e4*np.log(1.02)/30, 6.60, .005)
    check(101/100*105/106-1, 5/10600)
    check(5000*np.array([3,4])/5/[.01,.02]/[50000,40000], [6,5])
    check(1/np.sqrt(1.25), .894, .0005)
    check(np.array([1,-.8])@[[5,4],[4,5]]@[1,-.8], 1.8)
    a,b,c,u,v = np.array(list(product((-1., 1.), repeat=5))).T
    check(np.corrcoef(-(np.sqrt(18)*u+b-a), np.sqrt(18)*v+c-b)[0,1], .05)
    check((5*18+2)/25, 3.68)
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
