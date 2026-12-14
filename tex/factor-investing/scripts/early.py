"""Rebuild the vector figures for Parts I–IV. Figure 6 is typeset in 17.tex."""
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt

out = Path(__file__).resolve().parents[1] / 'figures'
out.mkdir(exist_ok=True)
sea, rust, ink, guide = '#006D69', '#B44D2A', '#172F45', '#D2E8E4'
mpl.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 9, 'pdf.fonttype': 42,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.spines.left': False, 'axes.spines.bottom': False,
    'axes.labelcolor': ink, 'xtick.color': ink, 'ytick.color': ink,
    'text.color': ink, 'xtick.major.size': 0, 'ytick.major.size': 0,
    'axes.grid': True, 'axes.grid.axis': 'y', 'grid.color': guide,
    'axes.axisbelow': True, 'grid.linewidth': .7,
})

def canvas(height=2.12, n=1):
    return plt.subplots(1, n, figsize=(5.6, height), constrained_layout=True)

def save(f, i):
    f.savefig(out / f'{i}.pdf', metadata={'CreationDate': None})
    # Keep mathematical ticks shared, translate the verbal labels in the Chinese edition.
    labels = {
        'Linear fit':'线性拟合', 'Short':'做空','Long':'做多','Half level':'半衰水平',
        'Sell':'卖出','Hold':'持有','Buy':'买入','Train':'训练','Test':'测试','Fold':'折次',
        'Long only':'纯多头','Market neutral':'市场中性','Fully neutral':'完全中性',
        'Total':'总收益','Residual':'残差','Equal weights':'等权有效',
        'Small positive weight':'小幅正权重有效','Negative weight':'需要负权重'
    }
    if i in (2,5,10,13,14,15,18):
        from matplotlib.text import Text
        from matplotlib.font_manager import FontProperties
        from subprocess import check_output
        font = check_output(['kpsewhich','FandolHei-Regular.otf'],text=True).strip()
        for ax in f.axes:
            if i == 5:
                ax.set_xlabel(r'$k$')
            # Install fixed formatters so a new layout pass keeps translated ticks.
            if i == 14:
                ax.set_yticks(range(3),['纯多头','市场中性','完全中性'])
            if i == 15:
                ax.set_xticks([0,1],['总收益','残差'])
        for t in f.findobj(Text):
            word = t.get_text()
            if word in labels or word in labels.values():
                t.set_text(labels.get(word,word))
                t.set_fontproperties(FontProperties(fname=font,size=t.get_fontsize()))
        with mpl.rc_context({'pdf.fonttype':3}):
            f.savefig(out / f'{i}-zh.pdf', metadata={'CreationDate': None})
    plt.close(f)

def arrow(ax, start, end, color):
    ax.annotate('', xy=end, xytext=start,
                arrowprops=dict(arrowstyle='-|>', color=color, lw=1.75,
                                shrinkA=0, shrinkB=0, mutation_scale=12))

def block(xmax=5.6):
    f, ax = canvas(1.87)
    ax.set(xlim=(-.1,xmax), ylim=(-.22,1.53), aspect='equal')
    ax.axis('off')
    return f, ax

f, ax = block()
arrow(ax, (0,0), (1.95,0), sea)
arrow(ax, (1.95,0), (1.95,1.26), rust)
arrow(ax, (0,0), (1.95,1.26), ink)
ax.plot([1.84,1.84,1.95],[0,.11,.11],color=ink,lw=.8)
ax.text(.95,-.16,r'$Mx$',ha='center',color=sea,fontsize=11)
ax.text(2.02,.60,r'$\bar{x}\mathbf{1}$',color=rust,fontsize=11)
ax.text(.77,.69,r'$x$',fontsize=12)
ax.text(2.84,.92,r'$\Vert x\Vert^2=\Vert Mx\Vert^2+n\bar{x}^2$',fontsize=11)
ax.text(2.84,.48,r'$\mathrm{RMS}(x)^2=\sigma_x^2+\bar{x}^2$',fontsize=11)
save(f,1)

f, ax = canvas()
x = np.linspace(-1,1,601)
y = x*x-1/3
ax.fill_between(x, y, 0, where=y>0, color=sea, alpha=.14)
ax.fill_between(x, y, 0, where=y<0, color=rust, alpha=.12)
ax.plot(x,y,color=sea,lw=1.9)
ax.axhline(0,color=ink,ls='--',lw=1)
a=1/np.sqrt(3)
ax.set_xticks([-1,-a,0,a,1], ['−1',r'$-1/\sqrt{3}$','0',r'$1/\sqrt{3}$','1'])
ax.set(ylim=(-.45,.8), xlim=(-1.03,1.03), yticks=[-.25,0,.25,.5,.75],xlabel=r'$x$')
ax.text(0,.58,r'$m(x)=x^2-1/3$',ha='center',color=sea,fontsize=10)
ax.text(0,.045,'Linear fit',ha='center')
ax.text(0,-.20,'Short',ha='center',color=rust)
for sign in (-1,1):
    ax.text(.88*sign,.14,'Long',ha='center',color=sea)
save(f,2)

def deciles(values, i, digits):
    f,ax=canvas(1.98)
    pos=np.arange(1,11)
    ax.bar(pos,values,width=.68,color=[rust if v<0 else sea for v in values])
    ax.axhline(0,color=ink,lw=.75)
    step=4 if i==3 else 2
    ax.set(xticks=pos, xticklabels=['D'+str(j) for j in pos], ylabel='bp',
           xlim=(.45,10.55),ylim=(-11.9,10.1) if i==3 else (-5.8,8.25),
           yticks=np.arange(-8,9,4) if i==3 else np.arange(-4,7,2))
    for j,v in enumerate(values):
        ax.annotate(f'{v:.{digits}f}',(j+1,v),xytext=(0,3 if v>=0 else -3),
                    textcoords='offset points',ha='center',
                    va='bottom' if v>=0 else 'top',fontsize=8.5)
    save(f,i)

# Same draws and calibration period as factor_examples.py
rng=np.random.default_rng(1973)
rows=[]
for _ in range(120):
    c,u,noise=rng.standard_normal((3,200))
    x=.6*c+.8*u
    score=(x-x.mean())/x.std()
    ret=2*score+3*c+100*noise
    rows.append(ret[score.argsort()].reshape(10,20).mean(axis=1))
panel=np.mean(rows,axis=0)
assert abs(panel[-1]-panel[0]-16.13)<.005
deciles(panel,3,1)

n=22032
innov,noise,shocks=np.random.default_rng(2026).standard_normal((3,n))
s=np.empty(n)
s[0]=innov[0]
for j in range(1,n):
    s[j]=.9*s[j-1]+np.sqrt(.19)*innov[j]
ret=.3+s+10*shocks
score=np.convolve(.6+s+1.5*noise,np.ones(5)/5)[:n]
t=np.arange(2000,22000)
x=score[t]
y=sum(ret[t+j] for j in range(5))
bounds=np.quantile(score[30:2000],np.arange(1,10)/10)
index=np.searchsorted(bounds,x,side='right')
means=[y[index==j].mean() for j in range(10)]
assert abs(means[-1]-means[0]-10.05)<.005
deciles(means,4,2)

def corr(v):
    return np.corrcoef(x,v)[0,1]

lag=np.arange(21)
acf=np.array([corr(score[t+k]) for k in lag])
delay=np.array([corr(ret[t+k]) for k in lag])
cumul=[corr(sum(ret[t+j] for j in range(k+1))) for k in lag]
assert np.where(acf<.5)[0][0]==5 and np.where(delay<delay[0]/2)[0][0]==6
f,(a,b)=canvas(2.16,2)
for ax in (a,b):
    ax.set(xlim=(-.4,20.4),xticks=[0,5,10,15,20],xlabel=r'$k$ (bars)')
a.set(ylim=(-.03,1.08),yticks=[0,.25,.5,.75,1])
a.plot(lag,acf,color=sea,lw=1.7)
a.axhline(.5,color=rust,ls='--',lw=1)
a.scatter(5,acf[5],s=13,color=rust,zorder=5)
a.text(14,.86,r'$A(k)$',color=sea)
a.text(12,.54,'Half level',color=rust)
b.set(ylim=(-.01,.168),yticks=[0,.05,.10,.15])
b.plot(lag,delay,color=rust,lw=1.7)
b.plot(lag,cumul,color=sea,lw=1.7)
b.scatter(6,delay[6],s=13,color=rust,zorder=5)
b.axhline(delay[0]/2,color=rust,ls='--',lw=.8)
b.text(8,.145,r'$C(k+1)$',color=sea)
b.text(10,.05,r'$D(k)$',color=rust)
save(f,5)

f,ax=canvas()
p=np.arange(1,26)
for rho,color,dy in [(0,sea,0),(.1,ink,0),(.5,rust,0)]:
    ic=.03*np.sqrt(p/(1+(p-1)*rho))
    ax.plot(p,ic,marker='o',ms=2.5,color=color,lw=1.5)
    ax.text(25.8,ic[-1]+dy,r'$\rho='+str(rho)+'$',color=color,va='center')
ax.set(xlim=(.5,30),ylim=(.024,.162),xticks=[1,5,10,15,20,25],
       yticks=[.03,.06,.09,.12,.15],xlabel=r'$p$',ylabel='IC')
save(f,7)

f,ax=block()
ax.plot([.3,.3],[0,1.44],lw=.8,color=ink)
ax.plot([.3,1.55],[0,0],lw=.8,color=ink)
ax.plot([1.2,1.2],[0,1.2],ls='--',lw=.85,color=ink)
ax.plot([.3,1.2],[1.2,1.2],ls='--',lw=1.25,color=rust)
ax.plot([.3,.4,.4],[1.1,1.1,1.2],color=ink,lw=.7)
arrow(ax,(.3,0),(1.2,1.2),ink)
arrow(ax,(.3,0),(.3,1.2),sea)
ax.text(.08,1.42,r'$F_2$')
ax.text(1.52,-.14,r'$F_1$')
ax.text(.75,1.29,'0.06',ha='center',color=rust)
ax.text(.21,.62,'0.08',ha='right',color=sea)
ax.text(.91,.49,'0.10')
ax.text(2.03,1.05,r'$\mathrm{IC}_*=0.10$',fontsize=11)
ax.text(2.03,.66,r'$\mathrm{IC}_{\mathrm{c}}=0.08$',color=sea,fontsize=11)
ax.text(2.03,.27,r'$\mathrm{IC}_*^2-\mathrm{IC}_{\mathrm{c}}^2=0.0036$',color=rust,fontsize=11)
save(f,8)
