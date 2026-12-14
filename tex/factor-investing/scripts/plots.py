"""Rebuild all numbered charts. Figure 6 lives in sections/17.tex."""
from math import pi, sqrt
from statistics import NormalDist
import numpy as np
from matplotlib.patches import Wedge
from early import canvas, save, sea, ink, rust, guide, arrow
blue = '#416F9D'

f, ax = canvas()
z = np.linspace(0, 3, 121)
n = NormalDist()
J = lambda t: 2*(n.pdf(t)-n.cdf(-t))
ax.plot(z, [J(t) for t in z], color=sea, lw=2)
ax.axhline(0, color=ink, lw=.8)
ax.scatter([1],[J(1)],color=rust,zorder=5)
ax.annotate('0.167 bp', (1,J(1)), (1.6,.17),arrowprops={'arrowstyle':'->','color':rust})
ax.set(xlabel=r'$z$',ylabel=r'$J(z)$  (bp)', ylim=(-.22,.21))
save(f,9)

f, ax = canvas()
x = np.linspace(-2,4,121)
ax.axvspan(0,2,color=guide,alpha=.7)
ax.plot(x,x/2,'--',color=blue)
ax.plot(x,np.clip(.5,(x-1)/2,(x+1)/2),color=sea,lw=2.3)
for a,label in [(-1,'Sell'),(1,'Hold'),(3,'Buy')]:
    ax.text(a,1.8,label,ha='center',color=ink,weight='bold')
ax.set(xlabel=r'$\alpha$',ylabel=r'$w$',xlim=(-2,4),ylim=(-1,2.2))
save(f,10)

def strategy(L):
    v=3.25*L+2*sum((L-j)*.9**j for j in range(1,L))
    return (1-.9**L)/.1/sqrt(v), 2*sqrt((3.25-.9**L)/(pi*v))

f, ax = canvas()
c = np.linspace(0,2.5,51)
for L,color,ls in [(5,rust,'-'),(8,blue,'--'),(15,sea,'-')]:
    g,d=strategy(L)
    ax.plot(c,g-c*d,color=color,ls=ls,lw=1.8)
    ax.text(2.55,g-2.5*d,f'L = {L}',va='center',color=color)
g,d=strategy(5)
h,b=strategy(15)
c0=(g-h)/(d-b)
ax.scatter([c0],[g-c0*d],color=ink,zorder=4)
ax.set(xlim=(0,3),ylim=(-.14,.8),xticks=c,xlabel='$c$  (bp)',ylabel=r'$J_L(c)$  (bp)')
ax.set_xticks(np.arange(0,2.6,.5))
save(f,11)

f,ax=canvas(1.37)
ax.grid(False)
for j in range(3):
    for t in range(1,10):
        ax.barh(j,.92,left=t-.46,color=(rust if t==5 else sea) if 2*j<t<=2*j+5 else '#EFF3F3',height=.72)
ax.set_yticks([0,1,2],[r'$Y_t^{(5)}$',r'$Y_{t+2}^{(5)}$',r'$Y_{t+4}^{(5)}$'])
ax.set_xticks(range(1,10),[rf'$r_{{t+{i}}}$' for i in range(1,10)])
ax.xaxis.tick_top()
ax.invert_yaxis()
ax.margins(x=0)
save(f,12)

f,ax=canvas(1.6)
ax.grid(False)
for j in range(3):
    s=101+j*20
    for l,r,color,label in [(51,s-5,sea,'Train'),(s-5,s,rust,''),(s,s+20,blue,'Test')]:
        ax.barh(j,r-l,left=l,color=color,height=.68)
        ax.text((l+r)/2,j,label,color='white',ha='center',va='center')
ax.set_yticks(range(3),['1','2','3'])
ax.set_xticks([51,76,101,121,141,161])
ax.set(xlim=(51,161),ylabel='Fold')
ax.invert_yaxis()
save(f,13)

f,ax=canvas(1.75)
for j,(a,b) in enumerate([(34.5,6.25),(18,8.5),(0,6.125)]):
    ax.barh(j,a,color=sea,height=.57)
    ax.barh(j,b,left=a,color=rust,height=.57)
    ax.text(a+b+.5,j,str(a+b),va='center')
ax.set_yticks(range(3),['Long only','Market neutral','Fully neutral'])
ax.set(xlim=(0,46),xlabel=r'$\mathrm{bp}^2$')
ax.invert_yaxis()
ax.grid(False)
save(f,14)

f,axes=canvas(1.98,3)
for ax,(title,y) in zip(axes,[('SD  (bp)',[200,160]),('IC',[.04,.05]),('IC × SD  (bp)',[8,8])]):
    ax.set_title(title,fontsize=9,color=ink)
    ax.bar([0,1],y,color=[blue,sea],width=.65)
    ax.set_xticks([0,1],['Total','Residual'])
    ax.set(ylim=(0,max(y)*1.24),yticks=[])
    for x,v in enumerate(y):ax.text(x,v*1.03,str(v),ha='center')
save(f,15)

f,ax=canvas(1.55)
values=[7.68/16.08,.8,1]
ax.barh(range(3),values,color=[rust,blue,sea],height=.6)
ax.set_yticks(range(3),[r'$\mathrm{Cov}(x,\cdot)$',r'$\mathrm{SD}(\cdot)$',r'$\mathrm{Cov}(z,\cdot)$'])
for j,v in enumerate(values):ax.text(v+.013,j,f'{100*v:g}%' if j else '47.8%',va='center')
ax.set(xlim=(0,1.15),xticks=[])
ax.invert_yaxis()
ax.grid(False)
save(f,16)

f,axes=canvas(2.22,3)
for ax,b,y in zip(axes,['0.0560','0.0300','0.0040'],[.3,0,-.3]):
    ax.axis('off')
    ax.set_aspect('equal')
    ax.set(xlim=(-.17,1.25),ylim=(-.46,1.19))
    ax.add_patch(Wedge((0,0),1,0,60,color=guide))
    ax.plot([0,0],[0,1],ls=':',color=blue)
    ax.text(-.08,1.02,'U')
    arrow(ax,(0,0),(1,0),ink)
    arrow(ax,(0,0),(.5,sqrt(.75)),sea)
    arrow(ax,(0,0),(.6,y),rust)
    ax.text(1.02,0,r'$X_1$',va='center')
    ax.text(.47,.91,r'$X_2$')
    ax.set_title('b = '+b,fontsize=9)
save(f,17)

f,ax=canvas(2.45)
rho=np.linspace(0,.98,200)
boundary=np.sqrt(2+2*rho)-1
ax.fill_between(rho,boundary,1,color=guide)
ax.fill_between(rho,rho,boundary,color='#E8EFF8')
ax.fill_between(rho,0,rho,color='#FCEDDF')
ax.plot(rho,boundary,color=sea)
ax.plot(rho,rho,'--',color=rust)
ax.set(xlim=(0,.98),ylim=(0,1),xlabel=r'$\rho$',ylabel=r'$b/a$')
ax.text(.09,.83,'Equal weights',color=sea)
ax.text(.055,.34,'Small positive weight',color=ink)
ax.text(.59,.21,'Negative weight',color=rust)
save(f,18)
