import csv, glob, re, os, json
import pandas as pd

# Directory of raw NFHS-5 district factsheet CSVs (one file per state, long format).
# The tidy output (data/nfhs5_district_panel.csv) is already provided in this repo;
# re-run this only if you have the raw state factsheets. Point RAW_DIR at them, e.g.
# the CSVs from https://github.com/pratapvardhan/NFHS-5/tree/master/district-level
import os
TR = os.environ.get("RAW_DIR", "raw_factsheets")

IND = {
 2:'pop_under15', 8:'water', 9:'sanitation', 10:'clean_fuel', 12:'insurance',
 14:'wom_literate', 15:'wom_school10', 16:'married_u18',
 32:'anc_1tri', 33:'anc4', 34:'tt_protect', 35:'ifa100', 37:'mcp_card',
 38:'pnc_mother', 41:'pnc_child', 42:'inst_birth', 43:'inst_birth_pub',
 49:'full_immun', 58:'vit_a', 61:'diarrhea', 72:'adeq_diet',
 73:'stunted', 76:'underweight'
}
VALID_STATES={'Bihar','West Bengal','Assam','Gujarat','Maharashtra','Karnataka','Kerala',
 'Andhra Pradesh','Telangana','Himachal Pradesh','Jammu and Kashmir','Meghalaya','Tripura',
 'Nagaland','Manipur','Mizoram','Sikkim','Goa'}

def get_text(fp):
    with open(fp,encoding='utf-8') as f: raw=f.read()
    s=raw.lstrip()
    if s[:1] in '[{':
        try:
            j=json.loads(raw)
            if isinstance(j,list):
                return "\n".join(x.get('text','') for x in j if isinstance(x,dict))
            if isinstance(j,dict):
                return j.get('text','') or raw
        except Exception:
            return raw
    return raw

rows={}
num_re=re.compile(r'^\s*(\d+)\.')
if not os.path.isdir(TR):
    raise SystemExit(f"Raw factsheet dir '{TR}' not found. The tidy panel is already at "
                     "data/nfhs5_district_panel.csv; set RAW_DIR to rebuild from raw CSVs.")
files=[f for f in glob.glob(os.path.join(TR,'*')) if os.path.isfile(f)]
for fp in files:
    text=get_text(fp)
    for parts in csv.reader(text.splitlines()):
        if len(parts)<6: continue
        state,scode,dist,ind=parts[0].strip(),parts[1].strip(),parts[2].strip(),parts[3]
        if state not in VALID_STATES: continue
        m=num_re.match(ind)
        if not m: continue
        n=int(m.group(1))
        if n not in IND: continue
        key=(state,dist)
        d=rows.setdefault(key,{'state':state,'scode':scode,'district':dist})
        def num(x):
            try: return float(x.strip())
            except: return None
        d[IND[n]+'_5']=num(parts[4]); d[IND[n]+'_4']=num(parts[5])

df=pd.DataFrame(list(rows.values()))
df=df[df['district'].str.len()>1].sort_values(['state','district']).reset_index(drop=True)
df.to_csv('data/nfhs5_district_panel.csv', index=False)
print("Districts:", len(df), "| States:", df['state'].nunique())
print(df.groupby('state').size().to_string())
key5=['anc4_5','ifa100_5','inst_birth_pub_5','full_immun_5','stunted_5','wom_school10_5']
print("\nKey NFHS-5 missingness:"); print(df[key5].isna().sum().to_string())
print("\nOutcome ranges (real data):")
for c in ['full_immun_5','stunted_5','anc4_5','ifa100_5','inst_birth_pub_5']:
    print(f"  {c}: {df[c].min():.1f} - {df[c].max():.1f}  mean {df[c].mean():.1f}")
