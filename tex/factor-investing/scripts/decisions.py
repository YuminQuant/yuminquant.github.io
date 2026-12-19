"""Vector figures 21–65. Math labels are shared by both languages."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import numpy as np
from scipy.stats import norm, nct, chi2

out = Path(__file__).resolve().parents[1] / 'figures'
sea, rust, ink, pale = '#006D69', '#B44D2A', '#172F45', '#D2E8E4'
plt.rcParams.update({
    'pdf.fonttype': 42, 'font.family': 'DejaVu Sans', 'font.size': 9,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False,
    'axes.spines.bottom': False, 'axes.labelcolor': ink, 'xtick.color': ink,
    'ytick.color': ink, 'text.color': ink, 'xtick.major.size': 0, 'ytick.major.size': 0,
    'axes.grid': True, 'grid.color': pale, 'axes.axisbelow': True,
    'grid.linewidth': .7, 'lines.linewidth': 2,
    'axes.prop_cycle': plt.cycler(color=[sea, rust, ink], linestyle=['-', '--', ':'])
})


def axes(xlabel, ylabel, height=2.03):
    _, a = plt.subplots(figsize=(5.6, height), constrained_layout=True)
    a.set(xlabel=xlabel, ylabel=ylabel)
    return a


def save(a, n, legend=0):
    if legend:
        a.legend(frameon=False, ncol=legend, fontsize=8, handlelength=2.2)
    a.figure.savefig(out / f'{n}.pdf', metadata={'CreationDate': None})
    plt.close(a.figure)


x = np.linspace(0, 90, 181)
a = axes(r'$\theta\ (^{\circ})$', r'$10^4\, e^\top V^{-1}e$')
a.plot(x, 1 + 3*np.cos(np.deg2rad(x))**2)
a.set_xticks(range(0, 91, 15))
a.text(43, 3.4, r'$e=2(\cos\theta,\ \sin\theta)$')
save(a, 21)

a = axes('$s$', r'$h,\ d\ell/ds$')
a.plot([-.6, 0, 1, 1.6], [0, 0, 1, 1], label='$h$')
a.plot([-.6, 0, np.nan, 0, 1, np.nan, 1, 1.6], [0, 0, np.nan, -.6, .4, np.nan, 0, 0],
       label=r'$d\ell/ds$')
a.scatter([0, 0, 1, 1], [0, -.6, 0, .4], facecolor='white', edgecolor=rust, zorder=5)
save(a, 22, 2)

x = np.linspace(0, 8, 161)
a = axes('$m$ (bp)', '$v$ (bp)')
y = (.5*np.maximum(x-1, 0) + .5*np.maximum(x-6, 0))
z = np.maximum(x-3.5, 0)
a.fill_between(x, z, y, color=pale)
a.plot(x, y, label='$v_1$')
a.plot(x, z, label='$v_0$')
save(a, 23, 2)

slopes = np.array([5, 4, 3, 1.9, 1.6, 1.2, .8, .4])
x = np.arange(9)
bias = np.r_[np.cumsum(slopes[::-1]**2)[::-1], 0.]
a = axes('$|S|$', r'$\mathrm{bp}^2$')
a.axvspan(2.85, 3.15, color=pale)
a.plot(x, bias, label=r'$\sum_{j\notin S}b_j^2$')
a.plot(x, 4*x, label=r'$4|S|$')
a.plot(x, 4*x+bias, marker='o', ms=3, label='$R(S)$')
save(a, 24, 3)

x = np.linspace(-.8, 1, 160)
a = axes('$u$', r'$\hat h/h_*$')
a.plot(x, 1/(1+x), label='$1/(1+u)$')
a.plot(x, 1-x, label='$1-u$')
save(a, 25, 2)

x = np.linspace(0, 1, 121)
a = axes('$r$', r'$\kappa_2$')
a.plot(x, (2.25-1.25*x)/(.25+.75*x))
a.scatter([.2], [5], color=rust, zorder=4)
a.text(.235, 5.2, '$(0.2, 5)$', color=rust)
save(a, 26)

x = np.linspace(.01, 12, 181)
a = axes(r'$\eta/q$', '$a$')
for beta in [.95, .5]:
    m = 1+(1+beta)*x
    a.plot(x, 2*x/(m+np.sqrt(m*m-4*beta*x*x)), label=fr'$\beta={beta}$')
save(a, 27, 2)

x = np.linspace(-5, 5, 81)
a = axes('$g_1$', '$g_2$')
a.fill_between(x, x-2, x+2, color=pale)
a.plot(x, x-2, color=sea)
a.plot(x, x+2, color=sea, ls='-')
a.plot([-1, 1, 1, -1, -1], [-1, -1, 1, 1, -1], color=rust, ls='--')
a.set(xlim=(-5, 5), ylim=(-5, 5))
a.text(-4.4, 2, '$d_1<0$')
a.text(2.1, -2.3, '$d_1>0$')
a.text(1.7, 1.4, '$d=0$', color=sea)
save(a, 28)

x = np.arange(1, 26)
a = axes('$n$', r'$C/(bD^{3/2})$')
a.plot(x, 1/np.sqrt(x), marker='o', ms=3, label=r'$1/\sqrt{n}$')
a.plot(x, np.ones(25), label='$1$')
a.set_xticks([1, 4, 9, 16, 25])
a.set_ylim(0, 1.12)
save(a, 29)

x = np.linspace(0, 1, 1601)
r = 1-np.sqrt(x)
p = x*r
s = p/np.sqrt((20*x)**2+4**2)
a = axes('$A/A_0$', r'$y/\sup y$')
for y, label, col in zip([r, p, s], ['$r$', '$P$', '$S$'], [sea, rust, ink]):
    a.plot(x, y/max(y), label=label)
    a.scatter([x[np.argmax(y)]], [1], color=col, zorder=4, s=18)
a.set_ylim(-.03, 1.12)
save(a, 30, 3)

x = np.arange(11)
a = axes('$j$', '$x_j/X$')
for k in [0, .2, .5]:
    a.plot(x, np.sinh(k*(10-x))/np.sinh(10*k) if k else 1-x/10,
           label=f'$k={k}$', marker='o', ms=3)
save(a, 31, 3)

x = np.linspace(0, 1, 121)
a = axes('$p$', '$C$ (bp)')
for m in [2, 4, 6]:
    a.plot(x, (1-x)*m-x, label=f'$m={m}$')
a.axhline(1, color=ink, lw=1)
a.scatter([1/3, .6, 5/7], [1]*3, color=ink, zorder=3, s=18)
save(a, 32, 3)

a = axes('$X$', r'$E[Y\mid X,G]$ (bp)')
for g in [-1, 1]:
    x = np.linspace(-2, 2, 51)
    a.plot(x+g/2, 4*x-12*g, color=sea, ls='-')
    a.text(1+g/2, 4-12*g+2.5, f'$G={g}$', color=sea)
a.plot([-.5, .5], [12, -12], color=rust, ls='--', marker='o')
a.set_ylim(-22, 23)
save(a, 33)

x = np.linspace(0, 12, 201)
a = axes('$R$', '$K$')
a.plot(x, 1/(1+x), label='$1/(1+R)$')
a.scatter([3], [.25], color=rust, zorder=4)
a.text(3.4, .29, '$(3, 0.25)$', color=rust)
save(a, 34, 1)

x = np.linspace(0, .15, 101)
a = axes('$u$', '$C(u,u)/u$')
for p in [0, .4, 1]:
    a.plot(x, (1-p)*x+p/2, label=f'$p={p}$')
a.set_ylim(-.02, .71)
save(a, 35, 3)

x = np.arange(16)
a = axes('$K$', '$X_K/x_0$')
for m in [.4, .8, 1]:
    a.plot(x, np.cumsum(m**x), marker='o', ms=3, label=f'$m={m}$')
save(a, 36, 3)

a = axes('', 'bp')
a.grid(axis='x', visible=False)
a.bar(range(5), [4, 2, 1, .5, .5], bottom=[0, 2, 1, .5, 0],
      color=[sea, rust, rust, rust, ink], width=.63)
a.set_xticks(range(5), ['$R_A$', r'$I\Delta s$', r'$\Delta(a^\top r)$',
                       r'$-\Delta c$', '$R_B$'])
for j, (h, txt) in enumerate(zip([4, 4, 2, 1, .5], ['4', '−2', '−1', '−0.5', '0.5'])):
    a.text(j, h+.08, txt, ha='center')
    if j < 4:
        a.plot([j+.315, j+.685], [[4, 2, 1, .5][j]]*2, color=ink, lw=.9)
a.set_ylim(0, 4.65)
save(a, 37)

x = np.arange(1, 21)
a = axes('$T$', r'$\sum_{t\leq T}\sum_{j} a_{jt}/\alpha$')
a.plot(x, x/(x+1), marker='o', ms=3)
a.fill_between(x, x/(x+1), 1, color=pale)
a.set(ylim=(.45, 1.05), xticks=[1, 5, 10, 15, 20])
a.text(2.8, .925, '$1/(T+1)$', color=sea)
save(a, 38)

# Factor diagnostics and implementation, Parts XIX–XXVI.
x = np.linspace(0, 9, 240)
a = axes('$r$', r'$IC_X/IC_F$')
for c in (1, 0, -.5):
    a.plot(x, (1+x*(1+c)/2)**(-.5), label=f'$c={c}$')
save(a, 39, 3)

a = axes('$p$', r'$E\|\hat b\|^2/\sigma^2$')
for x in (np.arange(5, 99), np.arange(102, 221)):
    a.semilogy(x, np.minimum(x, 100)/(abs(x-100)-1), color=sea, ls='-')
a.axvline(100, color=rust, ls=':', lw=1)
save(a, 40)

x = np.arange(6, 91)
a = axes('$L$', '$M(L)$')
m = 300/x
d = (x-1)*(2*x-1)/(6*x)
for y, label in [(m+d, '$M$'), (m, '$r/L$'), (d, '$M-r/L$')]:
    a.plot(x, y, label=label)
a.scatter(30, (m+d)[24], color=rust, zorder=4)
save(a, 41, 3)

x = np.arange(1, 16)
a = axes('$n$', '$a-bnx$ (bp)')
for c in (1, 3):
    a.plot(x, 6*(1+c)/(x+1+c), marker='.', label=f'$c={c}$')
save(a, 42, 2)

x = np.linspace(-10, 40, 201)
a = axes('$s$ (bp)', '$100x^*$ (%)')
for b in (1, 2):
    a.plot(x, np.clip(x/10, 0, b), label=fr'$b_i={b}\%$')
save(a, 43, 2)

x = np.linspace(.33, 4, 200)
a = axes('$x$', '$D$ (bp)')
for y, label in [(.25/x**2+np.sqrt(x), '$D$'), (.25/x**2, '$0.25/x^2$'), (np.sqrt(x), r'$\sqrt{x}$')]:
    a.plot(x, y, label=label)
save(a, 44, 3)

a = axes('$t$', '$P, W$')
a.plot([0,1,1,2], [100,101,106,105], label='$P$', marker='o')
a.plot([0,1,2], [100,101,101*105/106], label='$W$', marker='.')
a.set_xticks([0,1,2], ['$t-1$', '$t$', '$t+1$'])
save(a, 45, 2)

x = np.linspace(0, 25, 160)
a = axes('$t$ (ms)', '$g$')
y = 1.5*2**(-x/10)
a.plot(x, y, label='$g(t)$')
a.plot(x, y-1, label='$g(t)-1$')
a.axhline(0, color=ink, lw=.7)
a.scatter(10*np.log2(1.5), 0, color=rust, zorder=4)
save(a, 46, 2)

r = np.linspace(-.04, .065, 200)
a = axes('$r$', r'$\mathrm{med}(\rho\mid x)$', 1.74)
for s in (.01, .02):
    a.plot(r, np.tanh(.01+(.01**2/(s**2+.01**2))*(np.arctanh(r)-.01)), label=f'$s={s}$')
a.plot(r, r, lw=1.2)
save(a, 47, 2)

i = np.arange(1,100)
a = axes('$i$', '$R_{(i)}$ (bp)', 1.83)
a.plot(i, 24*norm.ppf(.5+i/200)/norm.ppf(.95))
a.plot([90,90,0],[0,24,24], lw=1.3)
a.scatter(90,24,color=rust,zorder=4)
a.set_xticks([1,25,50,75,90,99])
a.set_yticks([0,12,24,36])
save(a, 48)

m = np.arange(1, 101)
a = axes('$m$', '$P(M>0.03)$')
for s in (.01, .008):
    a.plot(m, -np.expm1(m*norm.logcdf(.02/s)), label=f'$s={s}$')
a.axhline(.5, color=ink, lw=.7)
a.scatter(31, 1-norm.cdf(2)**31, color=sea, zorder=4)
a.set_ylim(0,1)
save(a, 49, 2)

t = np.arange(20, 505)
a = axes('$t$', r'$|\overline{X}_t-\mu|$')
a.plot(t, .06*np.sqrt(2*(t+20)*np.log(np.sqrt(1+t/20)/.05))/t, label=r'$\forall\,t$')
a.plot(t, norm.ppf(.975)*.06/np.sqrt(t), label=r'$t=t_0$')
a.set_xticks([20,126,252,378,504])
save(a, 50, 2)

k = np.arange(2, 11)
a = axes('$n$', r'$V(n+1)-V(n)$', 1.96)
a.bar(k, 24/(k*(k+1)), color=[sea if j<5 else pale for j in k])
a.axhline(1, color=rust, label='$c=1$')
a.set_xticks(k)
save(a, 51, 1)

n = np.arange(126, 2521, 7)
years = n/252
a = axes('$T=n/252$', r'$\widehat S_{\mathrm{crit}}$')
for s in (1, 0):
    a.plot(years, nct.ppf(.05,n-1,np.sqrt(years)*s)/np.sqrt(years), label=f'$S_0={s}$')
a.scatter(3, .5, color=ink, zorder=4)
a.annotate('$(3,0.5)$',(3,.5), xytext=(7,-3), textcoords='offset points', fontsize=8)
a.set_xticks([1,3,5,7,10])
a.set_ylim(-2.5,.92)
save(a, 52, 2)

years = np.linspace(.05,30,240)
a = axes('$T$', r'$1-\beta$', 1.72)
for gap in (1, .5):
    a.plot(years,norm.cdf(gap*np.sqrt(years)-norm.ppf(.95)), label=f'$d={gap}$')
a.axhline(.8,color=ink,lw=.7)
a.set_yticks([0,.4,.8,1])
save(a, 53, 2)

t = np.arange(9)
a = axes('$t$', r'$a-\kappa q_t$ (bp)', 1.79)
for speed in (.25, .75):
    a.plot(t, 2+2*(1-2*speed)**t, marker='.', label=rf'$\lambda={speed}$')
a.set_xticks(t)
save(a, 54, 2)

eps = np.linspace(0,.08,81)
a = axes(r'$\varepsilon$', r'$\min_q\ \mathrm{E}_q[g]$ (bp)', 1.79)
a.plot(eps, 2-30*eps, label='A')
a.plot(eps, 1.5-15*eps, label='B')
a.scatter(1/30, 1, color=ink, zorder=4)
save(a, 55, 2)
# Measurement and live mandates (Parts XXIX–XXXIII).
g = np.array([1,2,4,5,8,10,20,25,40,50,100,125,200,250,500,1000])
a = axes('$g$', r'$N_{\mathrm{eff}}$')
a.plot(g, 1000/(1+.06*(g-1)), marker='.', markersize=6)
a.set_xscale('log')
a.set_xticks([1,5,10,25,50,100,250,500,1000], [1,5,10,25,50,100,250,500,1000])
a.scatter(50,1000/3.94,color=rust,zorder=4)
save(a, 57)

mu = np.linspace(0,.18,200)
def coverage(x):
    return norm.cdf((.30-x)/.12)-norm.cdf((-.30-x)/.12)
a = axes(r'$|\mu|$', r'$P(|B|\leq 0.30)$')
a.plot(mu,coverage(mu))
a.axhline(.95,color=ink,lw=1)
a.axvline(.30-.12*norm.ppf(.975),color=rust,ls='--',lw=1.2)
a.scatter(.10,coverage(.10),color=rust,zorder=4)
a.set_yticks([.85,.90,.95,1.0])
save(a, 59)

s = np.linspace(.018,.04,350)
a = axes('$s$ (%)', r'$P(\mathrm{RMS}\leq 6\%)$',1.85)
a.plot(100*s, chi2.cdf(252*.0004/s**2,126))
a.axhline(.95,color=ink,lw=.8)
a.scatter(100*np.sqrt(252*.0004/chi2.ppf(.95,126)),.95,color=rust,zorder=4)
a.set_yticks([0,.25,.5,.75,.95])
save(a, 61)

a = axes('$t$', r'$\sum_i R_i(t)$')
t = np.arange(11)
for rate in [1,.5]:
    residual = np.maximum(np.array([6,3,1])-rate*t[:,None]*np.array([3,1,.2]),0)
    a.plot(t,residual.sum(axis=1), marker='.',label=rf'$c_t={rate:g}c$')
a.set_xticks(t)
save(a, 63,2)

p = np.linspace(0,1,501)
future = np.maximum(0,3.2*p-.6*(1-p))+np.maximum(0,.8*p-2.4*(1-p))
a = axes('$p$', r'$V_2$',1.91)
for scale in (1,.1):
    a.plot(p,scale*(7*p-3)-.2+future,label=rf'$A={scale:g}$')
a.plot(p,np.zeros_like(p),label='$A=0$')
a.scatter(.4,.70,color=rust,zorder=4)
save(a, 65,3)
# Companion figures for the five decisions in Parts XXIX–XXXIII.
w = np.linspace(0, 1, 501)
a = axes(r'$w$', r'$L(w)-10\,000$  (bp$^2$)', 1.85)
a.plot(w, 9*w**2 + 16*(1-w)**2)
a.scatter(.64, 5.76, color=rust, zorder=3)
a.annotate('(0.64, 5.76)', (.64, 5.76), (0.52, 9), arrowprops={'color': ink, 'arrowstyle': '->'})
save(a, 56)

a = axes(r'$x$', r'$v$  (%$^2$)', 1.85)
a.plot(w, 16*w**2 + 64*(1-w)**2, label=r'$v_A$')
a.plot(w, 64*w**2 + 16*(1-w)**2, label=r'$v_B$')
a.axhline(25, ls=':', color=ink, lw=1.4)
a.scatter(.5, 20, color=ink, zorder=3)
a.set_yticks([15, 25, 40, 55])
save(a, 58, 2)

a = axes(r'$k$', r'$\sigma / \sqrt{E[v_k]}$', 1.85)
k = np.arange(61)
for lam in (.94, .80):
    a.plot(k, 2/np.sqrt(4-3*lam**k), label=fr'$\lambda={lam:.2f}$')
save(a, 60, 2)

a = axes(r'$t$', '', 1.78)
a.grid(False)
a.axvspan(2, 3, color=pale)
for y, grid, symbol in [(1, [0, 2, 5], 'X'), (0, [0, 3, 5], 'Y')]:
    for j, (l, r) in enumerate(zip(grid, grid[1:]), 1):
        color = sea if j == 1 else rust
        a.hlines(y, l+.025, r-.025, color=color, lw=5)
        a.text((l+r)/2, y+.16, fr'$\Delta {symbol}_{j}$', ha='center', color=ink)
    a.vlines(grid, y-.1, y+.1, color=ink)
a.set(ylim=(-.3, 1.65), yticks=[0, 1], yticklabels=['Y', 'X'], xticks=range(6))
save(a, 62)

a = axes(r'$\theta$', r'$h$', 1.85)
a.plot(w, np.minimum(1, .2+1.2*w), label=r'$h_A$')
a.plot(w, .2+.8*w, label=r'$h_B$')
a.scatter([.5, .5], [.8, .6], color=[sea, rust], zorder=3)
save(a, 64, 2)
