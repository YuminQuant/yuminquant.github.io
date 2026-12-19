"""Deterministic checks for Parts XXVII–XXVIII. Run with NumPy and SciPy."""
from pathlib import Path
import numpy as np
from numpy.testing import assert_allclose as close
from scipy.integrate import quad
from scipy.optimize import linprog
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
print('Sections 153–165 and fixed-review Sharpe table verified.')
