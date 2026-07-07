import json, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans'})
NAVY='#1f3a5f'; TEAL='#2a9d8f'; ORANGE='#e76f51'; GREY='#8d99ae'; GOLD='#e9c46a'

res=json.load(open('outputs/analysis_results.json'))
real=json.load(open('outputs/reallocation_results.json'))
df=pd.read_csv('data/nfhs5_district_panel.csv')
LAB=res['interv_labels']

# ---------- FIG 1: forest plot standardized betas (immunization Model1) ----------
m1=res['model1_immun_std']['coefs']
items=[(LAB[k],m1[k]['coef'],m1[k]['ci_lo'],m1[k]['ci_hi'],m1[k]['p']) for k in LAB]
items.sort(key=lambda x:x[1])
fig,ax=plt.subplots(figsize=(8,5))
for i,(lab,b,lo,hi,p) in enumerate(items):
    c=TEAL if p<0.05 else (NAVY if p<0.10 else GREY)
    ax.plot([lo,hi],[i,i],color=c,lw=2.4,zorder=2)
    ax.scatter([b],[i],color=c,s=70,zorder=3)
    if p<0.05: ax.text(hi+0.02,i,'*',color=c,fontweight='bold',va='center')
ax.axvline(0,color='#333',lw=1,ls='--')
ax.set_yticks(range(len(items))); ax.set_yticklabels([x[0] for x in items])
ax.set_xlabel('Standardized effect on full immunization (SD units, 95% CI)')
ax.set_title('Which intervention components predict higher immunization?\nMultivariable OLS, region fixed effects, HC1 robust CIs (n=103 districts)',
             fontsize=11,loc='left')
ax.text(0.02,0.02,'* p<0.05  (teal=sig, navy=p<0.10, grey=ns)',transform=ax.transAxes,ha='left',fontsize=9,color='#555')
plt.tight_layout(); plt.savefig('figures/fig1_forest_immun.png',dpi=150); plt.close()

# ---------- FIG 2: bivariate correlations dumbbell ----------
biv=res['bivariate']
ks=sorted(biv,key=lambda k:biv[k]['imm_r'])
fig,ax=plt.subplots(figsize=(8,5))
for i,k in enumerate(ks):
    d=biv[k]
    ax.plot([d['stunt_r'],d['imm_r']],[i,i],color='#ccc',lw=1.5,zorder=1)
    ax.scatter(d['imm_r'],i,color=TEAL,s=60,zorder=3,label='vs immunization' if i==0 else '')
    ax.scatter(d['stunt_r'],i,color=ORANGE,s=60,zorder=3,label='vs stunting' if i==0 else '')
ax.axvline(0,color='#333',lw=1,ls='--')
ax.set_yticks(range(len(ks))); ax.set_yticklabels([biv[k]['label'] for k in ks])
ax.set_xlabel('Unadjusted correlation (Pearson r)')
ax.set_title('Bivariate associations of intervention coverage with outcomes\nNFHS-5, 117 districts (immunization: higher=better; stunting: lower=better)',fontsize=11,loc='left')
ax.legend(loc='lower right',frameon=False)
plt.tight_layout(); plt.savefig('figures/fig2_bivariate.png',dpi=150); plt.close()

# ---------- FIG 3: cost-effectiveness league table ----------
lt=pd.DataFrame(real['league_table']).sort_values('roi')
fig,ax=plt.subplots(figsize=(8,4.6))
cols=[TEAL if r>0.00005 else (GOLD if r>0 else GREY) for r in lt['roi']]
ax.barh(lt['lever'],lt['roi']*1e5,color=cols)
for y,(v,p) in enumerate(zip(lt['roi']*1e5,lt['p'])):
    ax.text(v+0.4,y,f"{v:.1f}"+('*' if p<0.05 else ''),va='center',fontsize=9)
ax.set_xlabel('Immunization return per rupee  (pp per ₹, ×10⁻⁵)')
ax.set_title('Cost-effectiveness league table: immunization gain per rupee\nEffect (first-difference model) ÷ unit cost (NHM norms)',fontsize=11,loc='left')
plt.tight_layout(); plt.savefig('figures/fig3_league.png',dpi=150); plt.close()

# ---------- FIG 4: reallocation before/after with CI ----------
base=real['base_imm']; new=real['newimm']; lo=base+real['ci_lo']; hi=base+real['ci_hi']
fig,ax=plt.subplots(figsize=(6.6,4.6))
ax.bar([0],[base],width=0.5,color=GREY,label='Status quo')
ax.bar([1],[new],width=0.5,color=TEAL,label='After reallocation')
ax.errorbar([1],[new],yerr=[[new-lo],[hi-new]],fmt='none',ecolor=NAVY,capsize=6,lw=2)
ax.axhline(base,color=GREY,ls='--',lw=1)
for x,v in [(0,base),(1,new)]:
    ax.text(x,v+0.4,f"{v:.1f}%",ha='center',fontweight='bold')
ax.set_xticks([0,1]); ax.set_xticklabels(['Status quo\nbudget','Reallocated\n(constant budget)'])
ax.set_ylabel('Full immunization coverage (%)'); ax.set_ylim(60,95)
ax.set_title(f'Projected impact of an 18% budget reallocation\n+{real["imm_gain"]:.1f} pp  ({real["rel_unimm_red"]:.0f}% cut in unimmunized share); 95% CI shown',fontsize=11,loc='left')
plt.tight_layout(); plt.savefig('figures/fig4_reallocation.png',dpi=150); plt.close()

# ---------- FIG 5: change-model scatter (institutional delivery -> immunization) ----------
for b in ['full_immun','inst_birth_pub']: df['d_'+b]=df[b+'_5']-df[b+'_4']
d=df.dropna(subset=['d_full_immun','d_inst_birth_pub'])
x=d['d_inst_birth_pub'].values; y=d['d_full_immun'].values
fig,ax=plt.subplots(figsize=(6.6,4.8))
ax.scatter(x,y,color=NAVY,alpha=0.6,s=32)
b1,b0=np.polyfit(x,y,1); xs=np.linspace(x.min(),x.max(),50)
ax.plot(xs,b0+b1*xs,color=ORANGE,lw=2.4)
ax.axhline(0,color='#ccc',lw=1); ax.axvline(0,color='#ccc',lw=1)
ax.set_xlabel('Change in public institutional delivery, NFHS-4→5 (pp)')
ax.set_ylabel('Change in full immunization, NFHS-4→5 (pp)')
ax.set_title('First-difference evidence: districts that expanded public\ninstitutional delivery saw larger immunization gains\n(slope=+0.46 pp, p=0.017, HC1)',fontsize=10.5,loc='left')
plt.tight_layout(); plt.savefig('figures/fig5_change_scatter.png',dpi=150); plt.close()
print("Figures written:",[f"fig{i}" for i in range(1,6)])
