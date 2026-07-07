"""OLS with HC1 robust SEs and exact Student-t inference, numpy-only.
Regularized incomplete beta -> t p-values & CIs, matching statsmodels without scipy."""
import numpy as np
from math import lgamma, log, exp

def _betacf(a,b,x,itmax=300,eps=3e-12):
    qab=a+b;qap=a+1.0;qam=a-1.0
    c=1.0;d=1.0-qab*x/qap
    if abs(d)<1e-30:d=1e-30
    d=1.0/d;h=d
    for m in range(1,itmax+1):
        m2=2*m
        aa=m*(b-m)*x/((qam+m2)*(a+m2))
        d=1.0+aa*d
        if abs(d)<1e-30:d=1e-30
        c=1.0+aa/c
        if abs(c)<1e-30:c=1e-30
        d=1.0/d;h*=d*c
        aa=-(a+m)*(qab+m)*x/((a+m2)*(qap+m2))
        d=1.0+aa*d
        if abs(d)<1e-30:d=1e-30
        c=1.0+aa/c
        if abs(c)<1e-30:c=1e-30
        d=1.0/d;delta=d*c;h*=delta
        if abs(delta-1.0)<eps:break
    return h

def betai(a,b,x):
    if x<=0.0:return 0.0
    if x>=1.0:return 1.0
    bt=exp(lgamma(a+b)-lgamma(a)-lgamma(b)+a*log(x)+b*log(1.0-x))
    if x<(a+1.0)/(a+b+2.0):
        return bt*_betacf(a,b,x)/a
    return 1.0-bt*_betacf(b,a,1.0-x)/b

def t_sf(t,df):  # two-sided p
    t=abs(float(t));x=df/(df+t*t)
    return betai(df/2.0,0.5,x)

def t_cdf(q,df):
    if q==0:return 0.5
    up=t_sf(q,df)/2.0
    return 1.0-up if q>0 else up

def t_ppf(p,df):
    lo,hi=0.0,1e4
    for _ in range(300):
        mid=(lo+hi)/2.0
        if t_cdf(mid,df)<p:lo=mid
        else:hi=mid
    return (lo+hi)/2.0

def ols(y,X,colnames,robust=True):
    y=np.asarray(y,float);X=np.asarray(X,float)
    n,k=X.shape
    XtX_inv=np.linalg.inv(X.T@X)
    beta=XtX_inv@(X.T@y)
    resid=y-X@beta;dof=n-k
    ss_res=float(resid@resid);ss_tot=float(((y-y.mean())**2).sum())
    r2=1-ss_res/ss_tot;adj_r2=1-(1-r2)*(n-1)/dof
    if robust:
        u2=resid**2
        meat=X.T@(X*u2[:,None])
        cov=XtX_inv@meat@XtX_inv*(n/dof)
    else:
        cov=XtX_inv*(ss_res/dof)
    se=np.sqrt(np.diag(cov));tvals=beta/se
    pvals=np.array([t_sf(t,dof) for t in tvals])
    tcrit=t_ppf(0.975,dof)
    return dict(colnames=colnames,beta=beta,se=se,t=tvals,p=pvals,
                ci_lo=beta-tcrit*se,ci_hi=beta+tcrit*se,n=n,k=k,dof=dof,
                r2=r2,adj_r2=adj_r2,tcrit=tcrit,resid=resid,fitted=X@beta,cov=cov)

def summary(res,title=""):
    L=[f"=== {title} ===",
       f"n={res['n']} params={res['k']} df={res['dof']} R2={res['r2']:.3f} adjR2={res['adj_r2']:.3f}",
       f"{'variable':<20}{'coef':>9}{'robSE':>8}{'t':>7}{'p':>9}   95% CI"]
    for i,nm in enumerate(res['colnames']):
        L.append(f"{nm:<20}{res['beta'][i]:>9.3f}{res['se'][i]:>8.3f}{res['t'][i]:>7.2f}"
                 f"{res['p'][i]:>9.4f}  [{res['ci_lo'][i]:>7.3f},{res['ci_hi'][i]:>7.3f}]")
    return "\n".join(L)
