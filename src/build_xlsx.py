import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
import pandas as pd

R=json.load(open('outputs/reallocation_results.json'))
LT={d['key']:d for d in R['league_table']}
order=[d['key'] for d in R['league_table']]  # already ROI-sorted desc
fund=set(R['fund'])
panel=pd.read_csv('data/nfhs5_district_panel.csv')

NAVY="1F3A5F"; TEAL="2A9D8F"; LGREY="EEF2F6"; GOLD="E9C46A"; WHITE="FFFFFF"
BLUE="0000FF"; GREEN="008000"
hdr=Font(name='Arial',bold=True,color=WHITE,size=11)
titlef=Font(name='Arial',bold=True,size=15,color=NAVY)
subf=Font(name='Arial',italic=True,size=10,color="555555")
boldf=Font(name='Arial',bold=True,size=11)
normf=Font(name='Arial',size=10)
inpf=Font(name='Arial',size=10,color=BLUE)
calf=Font(name='Arial',size=10,color="000000")
linkf=Font(name='Arial',size=10,color=GREEN)
navyfill=PatternFill('solid',fgColor=NAVY); tealfill=PatternFill('solid',fgColor=TEAL)
greyfill=PatternFill('solid',fgColor=LGREY); goldfill=PatternFill('solid',fgColor=GOLD)
yellow=PatternFill('solid',fgColor="FFF3B0")
thin=Side(style='thin',color="CCCCCC"); box=Border(thin,thin,thin,thin)
ctr=Alignment(horizontal='center',vertical='center')
left=Alignment(horizontal='left',vertical='center',wrap_text=True)
rt=Alignment(horizontal='right',vertical='center')

wb=Workbook()

# ---------- README ----------
s=wb.active; s.title="README"; s.sheet_view.showGridLines=False
s.column_dimensions['A'].width=3; s.column_dimensions['B'].width=112
def blk(r,txt,f=normf,fill=None):
    c=s.cell(r,2,txt); c.font=f; c.alignment=left
    if fill:c.fill=fill
    return r+1
r=2
s.cell(r,2,"Data-Driven Optimisation of a Social Program").font=titlef; r+=1
s.cell(r,2,"Reallocation Model — India Maternal & Child Health / Immunisation (NFHS-5)").font=Font(name='Arial',bold=True,size=12,color=TEAL); r+=2
r=blk(r,"WHAT THIS MODEL DOES",boldf,greyfill)
r=blk(r,"Ranks the component interventions of India's RMNCH+A / immunisation programme by the child-immunisation return "
        "delivered per rupee, and projects the outcome gain from shifting ~18% of budget from the lowest-return line "
        "items to the highest-return contact levers — at constant total budget.")
r+=1
r=blk(r,"HOW TO USE IT  (reusable template for any NGO / State PMU)",boldf,greyfill)
r=blk(r,"1.  'Inputs & Assumptions'  — every editable number is BLUE. Replace with your own programme's figures.")
r=blk(r,"2.  'Cost-Effectiveness'    — auto-ranks levers by immunisation return per rupee (all formulas).")
r=blk(r,"3.  'Reallocation Model'    — toggle which levers to FUND (1/0); it recomputes projected gain, 95% CI and the ≥15% check.")
r=blk(r,"4.  'Data'                  — the 117-district NFHS-5 evidence base underpinning the default effect sizes.")
r=blk(r,"Colour key:  BLUE = input you can change   •   BLACK = formula   •   GREEN = link to another sheet.",subf)
r+=1
r=blk(r,"EVIDENCE BASE",boldf,greyfill)
r=blk(r,f"117 districts, 17 states (NFHS-5, 2019-21). Default effect sizes are first-difference (NFHS-4→NFHS-5 change) "
        f"OLS coefficients with HC1 robust SEs. Baseline mean full immunisation = {R['base_imm']:.1f}%  "
        f"(unimmunised share {R['unimm']:.1f} pp).")
r=blk(r,"Unit costs (NHM norms): JSY ₹1,400 mother + ₹600 ASHA per institutional delivery; HBNC ₹250/newborn; "
        "cost per fully-immunised child ≈ ₹1,440 (IJMR 2012); IFA course ₹20–40. Per-cell sources in 'Inputs'.")
r+=1
r=blk(r,"⚠  INTERPRETATION — READ BEFORE CITING",boldf,goldfill)
r=blk(r,"These are ASSOCIATIONS from observational data, not proven causal effects. The first-difference design nets out "
        "time-invariant district confounders but not time-varying ones. Tetanus/ANC-contact partly overlaps immunisation "
        "definitionally and is discounted 50%. Use the projection to PRIORITISE and to design a confirmatory pilot/RCT — "
        "not as a guaranteed return.",subf)
for rr in range(2,r): s.row_dimensions[rr].height=15.5

# ---------- INPUTS & ASSUMPTIONS ----------
si=wb.create_sheet("Inputs & Assumptions"); si.sheet_view.showGridLines=False
widths=[34,26,14,13,13,12,12]
for i,w in enumerate(widths,1): si.column_dimensions[chr(64+i)].width=w
si.cell(1,1,"Inputs & Assumptions").font=titlef
si.cell(2,1,"Edit any BLUE cell. All downstream sheets update automatically.").font=subf
hrow=4
heads=["Intervention lever","Programme vehicle","Baseline cov %","Target cov %","Effect (pp immun / pp cov)","Effect SE","Unit cost ₹"]
for j,h in enumerate(heads,1):
    c=si.cell(hrow,j,h); c.font=hdr; c.fill=navyfill; c.alignment=ctr; c.border=box
src={'tt':"NHM immunisation ₹~1,440/child (IJMR 2012); TT via ANC/VHND. Effect discounted 50% (mechanical overlap).",
 'delivery':"JSY: ₹1,400 mother + ₹600 ASHA (NHM). Effect = first-difference OLS, p=0.017.",
 'pnc':"HBNC ₹250/newborn, 5-6 ASHA visits (NHM Operational Guidelines 2014).",
 'vita':"Vitamin A / VHND campaign delivery cost (order-of-magnitude).",
 'anc':"ANC 4+ via ANM camps/PMSMA; ~₹400/woman package (order-of-magnitude).",
 'ifa':"IFA 180-tablet course ₹20-40 (NHM). Marginal effect ~0 (near-saturated/standalone).",
 'register':"MCP card/registration ~₹60; near-universal, ~0 marginal effect."}
rr=hrow+1; row_of={}
for k in order:
    d=LT[k]; row_of[k]=rr
    si.cell(rr,1,d['lever']).font=normf; si.cell(rr,1).alignment=left
    si.cell(rr,2,d['program']).font=normf; si.cell(rr,2).alignment=left
    for col,val in [(3,round(d['mean'],1)),(4,round(d['p75'],1)),(5,round(d['eff'],3)),(6,round(d['effse'],3)),(7,d['cost'])]:
        c=si.cell(rr,col,val); c.font=inpf; c.alignment=rt; c.border=box
        c.number_format='0.0' if col in(3,4) else ('0.000' if col in(5,6) else '₹#,##0')
    si.cell(rr,7).comment=Comment(src[k],"Model"); rr+=1
# global inputs
g=rr+1
si.cell(g,1,"Global inputs").font=boldf
gi={}
for i,(lab,val,fmt) in enumerate([("Baseline mean full immunisation (%)",round(R['base_imm'],1),'0.0'),
                                  ("Success target: reduction in unimmunised share",0.15,'0.0%'),
                                  ("CI z-value (95%)",1.96,'0.00')]):
    si.cell(g+1+i,1,lab).font=normf
    c=si.cell(g+1+i,3,val); c.font=inpf; c.alignment=rt; c.number_format=fmt; c.fill=yellow; c.border=box
    gi[lab]=g+1+i
si.cell(g+5,1,"BLUE = editable input.  Sources in cell comments on unit-cost column.").font=subf
IN="'Inputs & Assumptions'"

# ---------- COST-EFFECTIVENESS ----------
sc=wb.create_sheet("Cost-Effectiveness"); sc.sheet_view.showGridLines=False
for i,w in enumerate([34,14,16,16,20],1): sc.column_dimensions[chr(64+i)].width=w
sc.cell(1,1,"Cost-Effectiveness League Table").font=titlef
sc.cell(2,1,"Immunisation return per rupee = Effect ÷ (₹ to raise coverage 1pp per 1,000 children). All formulas.").font=subf
heads=["Intervention lever","Effect (pp/pp)","₹ per +1pp / 1,000","Return per ₹ (×10⁻⁵)","Statistical signal"]
for j,h in enumerate(heads,1):
    c=sc.cell(4,j,h); c.font=hdr; c.fill=navyfill; c.alignment=ctr; c.border=box
cr=5
for k in order:
    ir=row_of[k]; d=LT[k]
    sc.cell(cr,1,f"={IN}!A{ir}").font=linkf; sc.cell(cr,1).alignment=left
    sc.cell(cr,2,f"={IN}!E{ir}").font=linkf; sc.cell(cr,2).number_format='0.000'; sc.cell(cr,2).alignment=rt
    sc.cell(cr,3,f"=10*{IN}!G{ir}").font=calf; sc.cell(cr,3).number_format='₹#,##0'; sc.cell(cr,3).alignment=rt
    sc.cell(cr,4,f"={IN}!E{ir}/(10*{IN}!G{ir})*100000").font=calf; sc.cell(cr,4).number_format='0.0'; sc.cell(cr,4).alignment=rt
    sig="significant (p<0.05)" if d['p']<0.05 else ("borderline" if d['p']<0.10 else "not significant")
    sc.cell(cr,5,f"p = {d['p']:.3f}  ({sig})").font=normf; sc.cell(cr,5).alignment=left
    for j in range(1,6): sc.cell(cr,j).border=box
    if k in fund: 
        for j in range(1,6): sc.cell(cr,j).fill=PatternFill('solid',fgColor="E8F5F2")
    cr+=1
sc.cell(cr+1,1,"Shaded = top-return contact levers selected for the reallocation.").font=subf

# ---------- REALLOCATION MODEL ----------
sm=wb.create_sheet("Reallocation Model"); sm.sheet_view.showGridLines=False
for i,w in enumerate([34,10,13,13,18,16,16],1): sm.column_dimensions[chr(64+i)].width=w
sm.cell(1,1,"Reallocation Model — projected outcome gain at constant budget").font=titlef
sm.cell(2,1,"Set FUND=1 to raise a lever's coverage from baseline to target (upper-quartile). Constant-budget: funded gains "
            "are paid for by defunding the FUND=0 low-return levers.").font=subf
heads=["Intervention lever","FUND (1/0)","Δ cov (pp)","Effect pp/pp","Immun gain (pp)","Cost ₹/1,000","Variance term"]
for j,h in enumerate(heads,1):
    c=sm.cell(4,j,h); c.font=hdr; c.fill=navyfill; c.alignment=ctr; c.border=box
mr=5; first=mr
for k in order:
    ir=row_of[k]
    sm.cell(mr,1,f"={IN}!A{ir}").font=linkf; sm.cell(mr,1).alignment=left
    f=sm.cell(mr,2,1 if k in fund else 0); f.font=inpf; f.alignment=ctr; f.fill=yellow; f.border=box
    sm.cell(mr,3,f"=B{mr}*MAX({IN}!D{ir}-{IN}!C{ir},0)").font=calf; sm.cell(mr,3).number_format='0.0'; sm.cell(mr,3).alignment=rt
    sm.cell(mr,4,f"={IN}!E{ir}").font=linkf; sm.cell(mr,4).number_format='0.000'; sm.cell(mr,4).alignment=rt
    sm.cell(mr,5,f"=C{mr}*D{mr}").font=calf; sm.cell(mr,5).number_format='0.00'; sm.cell(mr,5).alignment=rt
    sm.cell(mr,6,f"=C{mr}*10*{IN}!G{ir}").font=calf; sm.cell(mr,6).number_format='₹#,##0'; sm.cell(mr,6).alignment=rt
    sm.cell(mr,7,f"=(C{mr}*{IN}!F{ir})^2").font=calf; sm.cell(mr,7).number_format='0.000'; sm.cell(mr,7).alignment=rt
    for j in range(1,8): sm.cell(mr,j).border=box
    mr+=1
last=mr-1
tr=mr
sm.cell(tr,1,"TOTAL (funded)").font=boldf
sm.cell(tr,5,f"=SUM(E{first}:E{last})").font=boldf; sm.cell(tr,5).number_format='0.00'
sm.cell(tr,6,f"=SUM(F{first}:F{last})").font=boldf; sm.cell(tr,6).number_format='₹#,##0'
sm.cell(tr,7,f"=SUM(G{first}:G{last})").font=calf; sm.cell(tr,7).number_format='0.000'
for j in range(1,8): sm.cell(tr,j).fill=greyfill

# results panel
p=tr+2
def put(row,lab,formula,fmt,fill=None,bold=False):
    sm.cell(row,1,lab).font=boldf if bold else normf
    c=sm.cell(row,3,formula); c.font=calf; c.number_format=fmt; c.alignment=rt; c.border=box
    if fill:c.fill=fill
    return row
bi=gi["Baseline mean full immunisation (%)"]; zc=gi["CI z-value (95%)"]; tg=gi["Success target: reduction in unimmunised share"]
sm.cell(p,1,"PROJECTED IMPACT").font=Font(name='Arial',bold=True,size=12,color=NAVY); p+=1
put(p,"Projected immunisation gain (pp)",f"=E{tr}",'0.00 "pp"',tealfill); sm.cell(p,3).font=Font(name='Arial',bold=True,color=WHITE); p+=1
put(p,"Standard error of gain (pp)",f"=SQRT(G{tr})",'0.00'); p+=1
put(p,"95% CI lower (pp)",f"=E{tr}-{IN}!C{zc}*SQRT(G{tr})",'0.00'); p+=1
put(p,"95% CI upper (pp)",f"=E{tr}+{IN}!C{zc}*SQRT(G{tr})",'0.00'); p+=1
put(p,"Baseline full immunisation (%)",f"={IN}!C{bi}",'0.0"%"'); p+=1
put(p,"Projected full immunisation (%)",f"={IN}!C{bi}+E{tr}",'0.0"%"',goldfill); p+=1
put(p,"Baseline unimmunised share (pp)",f"=100-{IN}!C{bi}",'0.0'); p+=1
put(p,"Reduction in unimmunised share",f"=E{tr}/(100-{IN}!C{bi})",'0.0%',goldfill); p+=1
put(p,"Reallocation cost (₹/1,000 children)",f"=F{tr}",'₹#,##0'); p+=1
red_row=p-2
sm.cell(p,1,"Success metric (≥15% reduction?)").font=boldf
c=sm.cell(p,3,f'=IF(E{tr}/(100-{IN}!C{bi})>={IN}!C{tg},"✓ MEETS TARGET","below target")')
c.font=Font(name='Arial',bold=True,color=WHITE); c.alignment=ctr; c.border=box
c.fill=tealfill
sm.cell(p,4,f'=IF(E{tr}/(100-{IN}!C{bi})>={IN}!C{tg},"","raise funded levers")').font=subf

# ---------- DATA ----------
sd=wb.create_sheet("Data")
cols=['state','district','full_immun_5','stunted_5','anc4_5','ifa100_5','inst_birth_pub_5',
      'mcp_card_5','pnc_mother_5','vit_a_5','tt_protect_5','wom_school10_5','sanitation_5']
pl=panel[cols].copy()
sd.append(["NFHS-5 district panel (%). Source: pratapvardhan/NFHS-5 CSVs from rchiips.org NFHS-5 factsheets."])
sd.append(cols)
for _,row in pl.iterrows(): sd.append([row[c] if pd.notna(row[c]) else None for c in cols])
for j in range(1,len(cols)+1): sd.cell(2,j).font=hdr; sd.cell(2,j).fill=navyfill
sd.column_dimensions['A'].width=16; sd.column_dimensions['B'].width=18
sd.freeze_panes="A3"

wb.save('reports/reallocation_model.xlsx')
print("Workbook built. Reduction-in-unimmunised cell at row",red_row)
