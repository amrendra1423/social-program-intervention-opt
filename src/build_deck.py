import json
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

A=json.load(open('outputs/analysis_results.json')); R=json.load(open('outputs/reallocation_results.json'))
LT={d['key']:d for d in R['league_table']}

NAVY=RGBColor(0x14,0x2A,0x3E); TEAL=RGBColor(0x0E,0x7C,0x86); SEA=RGBColor(0x00,0xA8,0x96)
CORAL=RGBColor(0xE2,0x6D,0x5B); INK=RGBColor(0x22,0x2B,0x33); GREY=RGBColor(0x6B,0x76,0x80)
LGREY=RGBColor(0xEE,0xF2,0xF4); WHITE=RGBColor(0xFF,0xFF,0xFF); GOLD=RGBColor(0xE9,0xC4,0x6A)
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
SW,SH=prs.slide_width,prs.slide_height
BLANK=prs.slide_layouts[6]
def slide(bg=WHITE):
    s=prs.slides.add_slide(BLANK)
    r=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,SW,SH); r.fill.solid(); r.fill.fore_color.rgb=bg
    r.line.fill.background(); r.shadow.inherit=False
    s.shapes._spTree.remove(r._element); s.shapes._spTree.insert(2,r._element)
    return s
def box(s,x,y,w,h,text,size,color=INK,bold=False,align=PP_ALIGN.LEFT,font='Calibri',italic=False,anchor=MSO_ANCHOR.TOP,line=1.05,shrink=False):
    tb=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=tb.text_frame
    tf.word_wrap=True; tf.vertical_anchor=anchor
    tf.margin_left=0;tf.margin_right=0;tf.margin_top=0;tf.margin_bottom=0
    lines=text.split('\n')
    for i,ln in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.alignment=align; p.line_spacing=line
        r=p.add_run(); r.text=ln; f=r.font; f.size=Pt(size); f.bold=bold; f.italic=italic; f.name=font; f.color.rgb=color
    return tb
def rect(s,x,y,w,h,color,shape=MSO_SHAPE.RECTANGLE,lcolor=None):
    sp=s.shapes.add_shape(shape,Inches(x),Inches(y),Inches(w),Inches(h)); sp.fill.solid(); sp.fill.fore_color.rgb=color
    if lcolor: sp.line.color.rgb=lcolor; sp.line.width=Pt(1)
    else: sp.line.fill.background()
    sp.shadow.inherit=False; return sp
def circle(s,x,y,d,color): return rect(s,x,y,d,d,color,MSO_SHAPE.OVAL)
def pic(s,path,x,y,w=None,h=None):
    s.shapes.add_picture(path,Inches(x),Inches(y),Inches(w) if w else None,Inches(h) if h else None)

# ---------- 1 TITLE ----------
s=slide(NAVY)
rect(s,0,0,SW/914400*1,7.5,NAVY)  # ensure bg
circle(s,-1.2,-1.2,3.0,TEAL); circle(s,11.9,5.6,3.2,RGBColor(0x1B,0x3B,0x52))
box(s,0.9,1.5,11.5,0.5,"CHALLENGE 5.3  ·  ANALYTICS & INSIGHTS",15,SEA,bold=True)
box(s,0.9,2.15,11.6,2.0,"Data-Driven Optimisation\nof a Social Program",44,WHITE,bold=True,line=1.0)
box(s,0.9,4.3,11.4,1.0,"Which parts of India's maternal & child-health programme actually drive immunisation — and how to reallocate the budget for maximum return per rupee.",19,RGBColor(0xCB,0xDD,0xE2))
box(s,0.9,6.35,11.5,0.5,"NFHS-5 (2019–21)  ·  117 districts, 17 states  ·  regression + first-difference design  ·  J-PAL/IPA playbook",13,SEA,bold=True)

# ---------- 2 THE PROBLEM ----------
s=slide(WHITE)
box(s,0.9,0.55,11.5,0.8,"The problem: budgets set by tradition, not evidence",30,NAVY,bold=True)
box(s,0.9,1.5,7.2,3.4,"India's health programmes bundle many interventions through one front line — antenatal care, IFA supplementation, JSY delivery incentives, ASHA home visits, immunisation camps.\n\nThey are funded by habit, and rarely tested to see which component is actually doing the work.\n\nThis project asks a single question with real data:",17,INK)
box(s,0.9,4.75,7.2,1.4,"“Which intervention components drive the strongest outcomes — and where should the next rupee go?”",20,TEAL,bold=True,italic=True)
# right stat cards
cards=[("117","districts, 17 states"),("104","NFHS-5 indicators/district"),("2","survey rounds (DiD)")]
x=8.5
for i,(n,l) in enumerate(cards):
    y=1.5+i*1.55
    rect(s,x,y,3.9,1.35,LGREY,MSO_SHAPE.ROUNDED_RECTANGLE)
    box(s,x+0.35,y+0.18,1.7,1.0,n,40,TEAL,bold=True,anchor=MSO_ANCHOR.MIDDLE)
    box(s,x+1.95,y+0.18,1.8,1.0,l,14,INK,anchor=MSO_ANCHOR.MIDDLE)

# ---------- 3 METHOD ----------
s=slide(WHITE)
box(s,0.9,0.55,11.5,0.8,"How we tested it — three designs, read together",30,NAVY,bold=True)
steps=[("1","Adjusted regression","All 9 components + wealth, schooling, sanitation & region held constant. Standardised effect sizes, robust CIs."),
       ("2","State fixed effects","Compares districts within the same state — nets out state programme & admin differences."),
       ("3","First-difference (DiD)","Links the NFHS-4→5 change in each component to the change in immunisation. Removes fixed district confounders — closest to causal.")]
for i,(n,t,d) in enumerate(steps):
    x=0.9+i*4.05
    rect(s,x,1.7,3.8,3.7,LGREY,MSO_SHAPE.ROUNDED_RECTANGLE)
    circle(s,x+0.3,2.0,0.9,TEAL); box(s,x+0.3,2.0,0.9,0.9,n,30,WHITE,bold=True,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
    box(s,x+0.3,3.05,3.2,0.7,t,18,NAVY,bold=True)
    box(s,x+0.3,3.8,3.25,1.5,d,13.5,INK)
box(s,0.9,5.75,11.5,1.2,"Because none is randomised, we read the coefficients as associations, not proven causes — and state the smallest claim the data support. Tetanus/immunisation contact is flagged as partly mechanical and discounted 50%.",14,GREY,italic=True)

# ---------- 4 KEY FINDING ----------
s=slide(WHITE)
box(s,0.9,0.55,11.5,0.8,"Finding: repeated skilled contact is the active ingredient",30,NAVY,bold=True)
pic(s,'figures/fig1_forest_immun.png',0.7,1.55,w=7.6)
box(s,8.5,1.7,4.2,0.5,"What moves immunisation",18,TEAL,bold=True)
pts=[("Tetanus / ANC-immunisation contact","the one component significant after full adjustment"),
     ("Public institutional delivery","strongest in the change design (+0.46 pp, p=0.017)"),
     ("Postnatal home visits (HBNC)","significant within-state (+0.37, p=0.006)"),
     ("IFA & MCP-card registration","≈ zero marginal association")]
for i,(h,d) in enumerate(pts):
    y=2.25+i*1.05
    circle(s,8.5,y+0.05,0.18, CORAL if i==3 else SEA)
    box(s,8.85,y-0.05,3.9,0.5,h,14.5,NAVY,bold=True)
    box(s,8.85,y+0.38,3.9,0.6,d,12.5,GREY)

# ---------- 5 LEAGUE TABLE ----------
s=slide(WHITE)
box(s,0.9,0.55,11.5,0.8,"Return per rupee: not all components are equal",30,NAVY,bold=True)
pic(s,'figures/fig3_league.png',0.7,1.5,w=7.7)
box(s,8.6,1.7,4.1,0.6,"The reallocation logic",18,TEAL,bold=True)
box(s,8.6,2.35,4.15,3.6,"Effect size ÷ NHM unit cost = immunisation gained per rupee.\n\nThe cheap contact levers (tetanus/ANC contact, VHND/Vitamin-A, postnatal visits) deliver the most per rupee.\n\nThe biggest current budget lines with the least marginal return: standalone IFA and near-universal registration.",15,INK)
box(s,8.6,5.95,4.15,0.9,"So: move money from low-return line items to high-return contact.",15,CORAL,bold=True)

# ---------- 6 REALLOCATION HEADLINE ----------
s=slide(NAVY)
circle(s,10.8,-1.0,3.0,RGBColor(0x1B,0x3B,0x52))
box(s,0.9,0.55,11.5,0.8,"The payoff: +5 points of immunisation, same budget",30,WHITE,bold=True)
# big stat block
rect(s,0.9,1.7,5.6,4.7,RGBColor(0x1B,0x3B,0x52),MSO_SHAPE.ROUNDED_RECTANGLE)
box(s,1.3,2.0,4.8,0.6,"Shift ~18% of budget →",17,SEA,bold=True)
box(s,1.3,2.65,4.8,1.4,f"{R['base_imm']:.0f}%  →  {R['newimm']:.0f}%",46,WHITE,bold=True)
box(s,1.3,3.95,4.8,0.5,"full child immunisation",15,RGBColor(0xCB,0xDD,0xE2))
box(s,1.3,4.7,4.9,1.4,f"+{R['imm_gain']:.1f} pp   (95% CI +{R['ci_lo']:.1f} to +{R['ci_hi']:.1f})\n{R['rel_unimm_red']:.0f}% fewer un-immunised children",16,GOLD,bold=True)
pic(s,'figures/fig4_reallocation.png',6.8,1.7,w=5.7)
box(s,6.8,6.35,5.7,0.7,"Clears the challenge's ≥15% improvement target at constant budget.",15,SEA,bold=True)

# ---------- 7 WHAT TO DO ----------
s=slide(WHITE)
box(s,0.9,0.55,11.5,0.8,"What a programme manager can do on Monday",30,NAVY,bold=True)
acts=[("Fund","Protect & expand ASHA postnatal home visits and VHND/Vitamin-A outreach — cheap, high-return contact.",SEA),
      ("Reinforce","Keep strengthening public institutional delivery — the change-design winner.",TEAL),
      ("Trim","Cap spend on near-saturated MCP-card registration and standalone IFA drives; redirect the savings.",CORAL),
      ("Test","Roll out the shift in a few districts first, with monitoring, before scaling — treat +5pp as a target to verify.",NAVY)]
for i,(h,d,c) in enumerate(acts):
    y=1.7+i*1.28
    rect(s,0.9,y,11.5,1.12,LGREY,MSO_SHAPE.ROUNDED_RECTANGLE)
    circle(s,1.15,y+0.24,0.66,c); box(s,1.15,y+0.24,0.66,0.66,h[0],22,WHITE,bold=True,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
    box(s,2.1,y+0.14,1.7,0.9,h,17,c,bold=True,anchor=MSO_ANCHOR.MIDDLE)
    box(s,3.9,y+0.14,8.2,0.9,d,14.5,INK,anchor=MSO_ANCHOR.MIDDLE)

# ---------- 8 CAVEATS + TEMPLATE ----------
s=slide(WHITE)
box(s,0.9,0.55,11.5,0.8,"Honest limits & a reusable template",30,NAVY,bold=True)
box(s,0.9,1.6,5.7,0.5,"Read before citing",18,CORAL,bold=True)
box(s,0.9,2.2,5.7,4.4,"• Associations, not proven causal effects.\n\n• 117-district purposive sample; north-east over-represented.\n\n• Unit costs are national NHM norms, not district actuals.\n\n• Wide CI — central estimate clears 15%, lower bound is modest. Confirm with a pilot/RCT.",15.5,INK,line=1.1)
box(s,7.0,1.6,5.4,0.5,"Built to be reused",18,TEAL,bold=True)
box(s,7.0,2.2,5.4,4.4,"• Scripted parser: district factsheets → tidy panel.\n\n• numpy-only regression engine (OLS + robust CIs, no statsmodels needed).\n\n• Excel model: drop in your own effect sizes & costs (blue cells) — reallocation and CI recompute automatically.\n\n• Any NGO or State PMU can run it on the full district file or their own MIS.",15.5,INK,line=1.1)

# ---------- 9 CLOSING ----------
s=slide(NAVY)
circle(s,-1.1,5.4,3.2,TEAL)
box(s,0.9,2.4,11.5,1.4,"Spend on contact, not on paperwork.",36,WHITE,bold=True)
box(s,0.9,3.9,11.5,1.2,"Reallocating ~18% of budget toward the highest return-per-rupee contact levers projects a 21% cut in un-immunised children — at no extra cost.",18,RGBColor(0xCB,0xDD,0xE2))
box(s,0.9,6.3,11.5,0.5,"Evaluation report · Reallocation model (Excel) · Analysis code — all reproducible.",13,SEA,bold=True)

prs.save('reports/Presentation_Summary.pptx')
print("Deck saved:",len(prs.slides.__iter__.__self__._sldIdLst),"slides")
