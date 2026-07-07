import numpy as np, pandas as pd, json
import stats_engine as se

df = pd.read_csv('data/nfhs5_district_panel.csv')

REGION = {
 'Andhra Pradesh':'South','Telangana':'South','Karnataka':'South','Kerala':'South',
 'Gujarat':'West','Maharashtra':'West','Goa':'West',
 'Bihar':'East','West Bengal':'East',
 'Himachal Pradesh':'North','Jammu and Kashmir':'North',
 'Assam':'Northeast','Meghalaya':'Northeast','Tripura':'Northeast','Nagaland':'Northeast',
 'Manipur':'Northeast','Mizoram':'Northeast','Sikkim':'Northeast'}
df['region']=df['state'].map(REGION)

INTERV = {
 'anc4_5':'ANC 4+ visits','anc_1tri_5':'Early ANC (1st tri)','ifa100_5':'IFA 100+ days',
 'inst_birth_pub_5':'Public institutional delivery','mcp_card_5':'MCP card / registration',
 'pnc_mother_5':'Postnatal care (mother)','tt_protect_5':'Tetanus protection',
 'vit_a_5':'Vitamin A','adeq_diet_5':'Adequate infant diet'}
CONF = {'wom_school10_5':'Female schooling 10+ yr','sanitation_5':'Improved sanitation',
        'clean_fuel_5':'Clean cooking fuel','pop_under15_5':'Population under 15'}

def zscore(s): return (s-s.mean())/s.std(ddof=0)

def build(outcome, predictors, fe=None, standardize=True, data=None):
    d = (data if data is not None else df).copy()
    cols = predictors + ([outcome])
    d = d.dropna(subset=[c for c in cols if c in d.columns])
    if fe:
        d = d.dropna(subset=[fe])
    y = d[outcome].values.astype(float)
    Xparts=[np.ones(len(d))]; names=['const']
    for p in predictors:
        col = zscore(d[p]) if standardize else d[p]
        Xparts.append(col.values); names.append(p)
    if fe:
        dums = pd.get_dummies(d[fe], prefix=fe, drop_first=True).astype(float)
        for c in dums.columns:
            Xparts.append(dums[c].values); names.append(c)
    if standardize:
        y = (y-y.mean())/y.std(ddof=0)
    X=np.column_stack(Xparts)
    res = se.ols(y, X, names, robust=True)
    res['_n']=len(d)
    return res, d

OUT={}
report_txt=[]

# ---------- MODEL 1: IMMUNIZATION (standardized, region FE) ----------
preds = list(INTERV.keys()) + list(CONF.keys())
r1,d1 = build('full_immun_5', preds, fe='region', standardize=True)
report_txt.append(se.summary(r1,"MODEL 1  Full immunization (standardized betas, region FE, HC1)"))

# ---------- MODEL 2: STUNTING (standardized, region FE) ----------
r2,d2 = build('stunted_5', preds, fe='region', standardize=True)
report_txt.append(se.summary(r2,"MODEL 2  Child stunting (standardized betas, region FE, HC1)"))

# ---------- MODEL 3: IMMUNIZATION unstandardized (for pp interpretation) + state FE robustness
r3,d3 = build('full_immun_5', preds, fe='region', standardize=False)
report_txt.append(se.summary(r3,"MODEL 3  Full immunization (raw pp coefficients, region FE, HC1)"))

r3b,_ = build('full_immun_5', preds, fe='state', standardize=False)
report_txt.append(se.summary(r3b,"MODEL 3b  Immunization robustness: STATE fixed effects"))

# ---------- Bivariate correlations (unadjusted) ----------
report_txt.append("\n=== Unadjusted bivariate correlations with outcomes (Pearson r) ===")
def corr_ci(x,y):
    m=~(np.isnan(x)|np.isnan(y)); x,y=x[m],y[m]; n=m.sum()
    r=np.corrcoef(x,y)[0,1]
    z=0.5*np.log((1+r)/(1-r)); sez=1/np.sqrt(n-3)
    lo=np.tanh(z-1.96*sez); hi=np.tanh(z+1.96*sez)
    return r,lo,hi,n
biv={}
for k,lab in INTERV.items():
    r_i,lo,hi,n = corr_ci(df[k].values, df['full_immun_5'].values)
    r_s,los,his,ns = corr_ci(df[k].values, df['stunted_5'].values)
    biv[k]={'label':lab,'imm_r':r_i,'imm_lo':lo,'imm_hi':hi,'imm_n':int(n),
            'stunt_r':r_s,'stunt_lo':los,'stunt_hi':his,'stunt_n':int(ns)}
    report_txt.append(f"{lab:<30} immun r={r_i:+.2f} [{lo:+.2f},{hi:+.2f}]  stunting r={r_s:+.2f} [{los:+.2f},{his:+.2f}]")

# ---------- MODEL 4: FIRST-DIFFERENCE (change NFHS4->NFHS5) robustness ----------
# delta = NFHS5 - NFHS4 ; differences out time-invariant district confounders
dd = df.copy()
for base in ['full_immun','stunted','anc4','ifa100','inst_birth_pub','mcp_card','pnc_mother','vit_a','tt_protect']:
    dd['d_'+base] = dd[base+'_5'] - dd[base+'_4']
dpred=['d_anc4','d_ifa100','d_inst_birth_pub','d_mcp_card','d_pnc_mother','d_vit_a','d_tt_protect']
dd4 = dd.dropna(subset=['d_full_immun']+dpred)
y=dd4['d_full_immun'].values
X=np.column_stack([np.ones(len(dd4))]+[dd4[p].values for p in dpred])
r4=se.ols(y,X,['const']+dpred,robust=True)
report_txt.append(se.summary(r4,"MODEL 4  Change model: Delta immunization ~ Delta interventions (first-difference, HC1)"))

# ---------- Save structured results ----------
def pack(res):
    return {nm:{'coef':float(res['beta'][i]),'se':float(res['se'][i]),
                't':float(res['t'][i]),'p':float(res['p'][i]),
                'ci_lo':float(res['ci_lo'][i]),'ci_hi':float(res['ci_hi'][i])}
            for i,nm in enumerate(res['colnames'])}
OUT['model1_immun_std']={'n':r1['n'],'r2':r1['r2'],'adj_r2':r1['adj_r2'],'coefs':pack(r1)}
OUT['model2_stunt_std']={'n':r2['n'],'r2':r2['r2'],'adj_r2':r2['adj_r2'],'coefs':pack(r2)}
OUT['model3_immun_raw']={'n':r3['n'],'r2':r3['r2'],'adj_r2':r3['adj_r2'],'coefs':pack(r3)}
OUT['model3b_immun_stateFE']={'n':r3b['n'],'r2':r3b['r2'],'adj_r2':r3b['adj_r2'],'coefs':pack(r3b)}
OUT['model4_change_immun']={'n':r4['n'],'r2':r4['r2'],'adj_r2':r4['adj_r2'],'coefs':pack(r4)}
OUT['bivariate']=biv
OUT['interv_labels']=INTERV
OUT['descriptives']={c:{'mean':float(df[c].mean()),'sd':float(df[c].std()),
                        'min':float(df[c].min()),'max':float(df[c].max()),
                        'n':int(df[c].notna().sum())}
                     for c in list(INTERV.keys())+list(CONF.keys())+['full_immun_5','stunted_5']}
json.dump(OUT, open('outputs/analysis_results.json','w'), indent=2)
open('outputs/regression_output.txt','w').write("\n\n".join(report_txt))
print("\n\n".join(report_txt))
print("\n\nSaved analysis_results.json and regression_output.txt")
