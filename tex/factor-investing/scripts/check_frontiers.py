"""Deterministic checks for Parts XXVII–XXVIII. Run with NumPy and SciPy."""
from pathlib import Path
import numpy as np
from numpy.testing import assert_allclose as close
from scipy.integrate import quad
from scipy.optimize import brentq, linprog
from scipy.stats import norm, chi2, nct

# 153–154. Integrate the winning density and posterior independently.
close(norm.pdf(2)/norm.sf(2), 2.373216, atol=1e-6)
close(1-norm.cdf(2)**20, .368879, atol=1e-6)
assert norm.cdf(2)**31 < .5 < norm.cdf(2)**30
mean = quad(lambda u: 20*u*norm.cdf(u)**19*norm.pdf(u), -10, 10)[0]
close(mean, 1.867475, atol=1e-6)
def post(t):
    return norm.pdf(t, .01, .01)*norm.pdf(.04, t, .02)
def moment(k):
    return quad(lambda x: post(x)*x**k, -.3, .3)[0]/quad(post, -.3, .3)[0]
b = moment(1)
sd = np.sqrt(moment(2)-b*b)
close([b, sd], [.016, np.sqrt(.00008)])
close(np.tanh(b+sd*np.array([-1.96,1.96])), [-.0015,.0335], atol=.00005)
close(np.tanh(.025-1.96*.01/np.sqrt(2)), .0111, atol=.00005)

# 155. Duplicate a score and whiten on the positive eigenspace.
x = np.array([[1.,0],[1,0],[0,1]])
v, u = np.linalg.eigh(x@x.T)
white = (u[:,v>0]/np.sqrt(v[v>0])).T@x
d = np.linalg.svd(white@np.diag([.04,.02]), compute_uv=False)
close(d, [.04,.02])
close(sum(d**2)**2/sum(d**4), 25/17)

# 156–158. Exclusion, second-order bias and all possible future ranks.
close([(.12-.04)/.20, (.4*.02+.04)/.02], [.4,2.4])
V = np.array([1,-1,1,-1.])
u = np.array([1,1,-1,-1.])
a, e, beta = .1,.04,.3
close(np.mean((V-a)*(u-e+beta*a)), a*e-beta*a*a)
for n, coverage in [(99,.90),(9,.95)]:
    k = int(np.ceil((n+1)*coverage))
    ranks = np.arange(n+1)
    included = sum(i <= np.append(np.delete(ranks,i),np.inf)[k-1] for i in ranks)
    assert included == k
    assert included/(n+1) >= coverage

# 159. Integrate the likelihood mixture exactly at its reported boundary.
t,h,alpha = 252,20,.05
limit = np.sqrt(2*(t+h)*np.log(np.sqrt(1+t/h)/alpha))
close(limit*.06/t, .0115, atol=.00005)
integral = quad(lambda z: np.exp(z*limit-(t+h)*z*z/2)*np.sqrt(h/(2*np.pi)), -4, 4)[0]
close(integral, 1/alpha)
# 160–162. Simplex projection, confidence indices and lagged flow.
z = .5+5*np.array([.006,-.002])
close(z-(z.sum()-1)/2, [.52,.48])
close(np.sqrt(2)*.01/20*1e4, 7.1, atol=.05)
close([.52,.49]+np.sqrt(np.log(80000)/(2*np.array([400,100]))), [.639,.728], atol=.0005)
q = 0
for j in range(9):
    close(4-q, 2+2*(-.5)**j)
    q = .25*q+.75*(4-q)
# 163–164. Solve the stress problem as a linear program, then search block sizes.
for eps in [0,.02,1/30,.05]:
    for gains in [[5,-25],[3,-12]]:
        result = linprog(gains, A_eq=[[1,1]], b_eq=[1], bounds=[(0,1),(.1-eps,.1+eps)])
        assert result.success
        close(result.fun, np.dot(gains,[.9-eps,.1+eps]))
n = np.arange(1,50)
close(np.diff(-24/np.array([1,2,4])), [12,6])
assert n[np.argmax(-24/n-n)] == 5

# 165. Recover the book table directly from the TeX source.
# Condition on chi-square V and integrate its density in standardized coordinates.
# This avoids using the noncentral-t implementation on both sides of the check.
def tail(years, hurdle, observed):
    df = 252*years-1
    scale = np.sqrt(2*df)
    def density(z):
        v = df+z*scale
        return norm.cdf(np.sqrt(years)*(observed*np.sqrt(v/df)-hurdle))*chi2.pdf(v,df)*scale
    return quad(density, -min(12,df/scale), 15, epsabs=1e-12)[0]

src = (Path(__file__).resolve().parents[1]/'sections/165.tex').read_text('utf8')
for T in [1,3,5]:
    df = T*252-1
    cuts = [nct.ppf(.05,df,hurdle*np.sqrt(T))/np.sqrt(T) for hurdle in (0,1)]
    for hurdle, cut in enumerate(cuts):
        close(tail(T,hurdle,cut), .05, atol=1e-10, rtol=0)
    p = tail(T,1,.5)
    close(p, nct.cdf(.5*np.sqrt(T),df,np.sqrt(T)), atol=1e-10, rtol=0)
    row = f'{T} &{df+1} & ' + ' & '.join(f'{cut:.3f}' for cut in cuts) + f' & {p:.3f}'
    assert row in src.replace('$','')
    print('T, n, S0=0 cutoff, S0=1 cutoff, p:', row)
for years, c, expected in [(1,1,-1.37),(3,1,-2.05),(3,.5,-.81)]:
    se = np.sqrt(252.125/(252*years)+c*c*254/1260)
    close((.5-2*c)/se, expected, atol=.005)
close((norm.ppf(.95)+norm.ppf(.8))**2, 6.18, atol=.005)
# Checks linking the earlier chapters to the selection and monitoring examples.
# 1, 7, 9. Recover exposures and compare pooled and date-weighted slopes.
weights = np.repeat([.1,.4,.5],2)/2
score = np.repeat([-1.,0,1],2)
y = np.repeat([0.,40,10],2)+np.tile([-100,100],3)
f = score-weights@score
f /= np.sqrt(weights@(f*f))
w = weights*f
close(w@y,-5.13,atol=.005)
close(w@y/np.sqrt(weights@((y-weights@y)**2)),-.0506,atol=.00005)
q = np.array([500,1500])
slopes = np.array([4,-2])
close(q@slopes/q.sum(),-.5)
close(np.cov(q,slopes,ddof=0)[0,1]/q.mean(),-.5-slopes.mean())
controls = np.array([[1,0],[1,0],[1,1],[1,1.]])
x = np.array([0.,1,2,5])
W = np.diag([.1,.2,.4,.3])
u = x-controls@np.linalg.solve(controls.T@W@controls,controls.T@W@x)
h = W@u/(u@W@u)
close(controls.T@h,0,atol=1e-14)
close(x@h,1)

# 17–19 and 40. Check signs on either side of the break-even values.
for cost, expected in [(2,.0485),(2.97,0),(4,-.0515)]:
    close((4.41-cost)/10-(5.85-cost)/20, expected, atol=1e-14)
p = 500
rho_min = .25/499
close((1+(p-1)*rho_min)/p,.05**2)
close(np.ones(2)@np.array([[1,.5],[.5,1]])@np.ones(2), 3)
a, rho = .05, .99
resid = (a-rho*a)/np.sqrt(1-rho**2)
def test_ic(b_hat):
    estimate = (b_hat-rho*a)/np.sqrt(1-rho**2)
    return (a*a+resid*estimate)/np.hypot(a,estimate)
close([test_ic(.0495),test_ic(.05/.99)],[a,a])
assert test_ic(.049)<a<test_ic(.05) and test_ic(.051)<a

# 116. The inverse diagonal is the reciprocal of the squared residual length.
design = np.array([[3.,1,0],[2,2,1],[1,0,1],[0,1,2],[1,1,1]])
a1, others = design[:,0], design[:,1:]
residual = a1-others@np.linalg.lstsq(others,a1,rcond=None)[0]
close(np.linalg.inv(design.T@design)[0,0], 1/(residual@residual))
# 148. End-point variance vs new-shock variance.
close([(5*18+2)/25,(18+1)/25],[3.68,.76])
# 154, 157 and 159. Integrate the posterior and check one-sided residualization.
close(quad(post,0,.3)[0]/quad(post,-.3,.3)[0],.963,atol=.0005)
m = np.array([1.,1.,-1.,-1.])
raw = V+m
close((raw@(beta*V))/(raw@raw),beta/2)
assert .006 < limit*.06/t < .02-.006
assert 1+2*np.log(80000)/.03**2 > 25000
# 165. Invert the lower-tail test, then cross-check power by integration.
upper = brentq(lambda s: tail(3,s,.5)-.05,0,3)
close(upper,1.450,atol=.0005)
assert tail(3,1,.5) > .05 > tail(3,2,.5)
for years, truth, expected in [(7,0,.841),(25,.5,.803)]:
    cutoff = nct.ppf(.05,252*years-1,np.sqrt(years))/np.sqrt(years)
    close(tail(years,truth,cutoff),expected,atol=.0005)
for c, expected in [(1,.020),(.5,.210)]:
    se = np.sqrt(252.125/756+c*c*254/1260)
    close(norm.cdf((.5-2*c)/se),expected,atol=.0005)
# Long-run variance of the annualized Sharpe influence function under iid normality.
for ratio in (0.,.5,2.):
    integrand = lambda z: (np.sqrt(252)*z-ratio*(z*z-1)/2)**2*norm.pdf(z)
    close(quad(integrand,-12,12)[0],252+ratio**2/2)
print('Sections 153–165 and fixed-review Sharpe table verified.')
