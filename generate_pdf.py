# -*- coding: utf-8 -*-
"""
Print-ready PDF — DMV Assignment | Roll No. 12413047 | Purav
Space-optimised: minimum pages, tight layout, 2 figures per page,
dense code blocks, no blank page breaks between sections.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Image, HRFlowable, KeepTogether
)

W, H = A4   # 595.27 x 841.89 pts

# ── Colours ────────────────────────────────────────────────────────────────
DARK_BLUE  = colors.HexColor("#1A3A5C")
MID_BLUE   = colors.HexColor("#2980B9")
GREEN_DARK = colors.HexColor("#1A6B3C")
GREY_BG    = colors.HexColor("#F4F6F7")
GREY_LINE  = colors.HexColor("#BDC3C7")
WHITE      = colors.white
BLACK      = colors.black
YELLOW     = colors.HexColor("#F9E79F")

# ── Paths ──────────────────────────────────────────────────────────────────
BASE    = os.path.dirname(os.path.abspath(__file__))
P1_DIR  = os.path.join(BASE, "project1_healthcare_readmission")
P2_DIR  = os.path.join(BASE, "project2_air_quality_analysis")
P1_OUT  = os.path.join(P1_DIR, "outputs")
P2_OUT  = os.path.join(P2_DIR, "outputs")
P1_CODE = os.path.join(P1_DIR, "healthcare_readmission.py")
P2_CODE = os.path.join(P2_DIR, "air_quality_analysis.py")
P1_LOG  = os.path.join(P1_DIR, "output.txt")
P2_LOG  = os.path.join(P2_DIR, "output.txt")
OUT     = os.path.join(BASE, "DMV_Assignment_12413047.pdf")

# ── Margins (tighter than default) ─────────────────────────────────────────
LM = RM = 1.5*cm
TM = 1.5*cm
BM = 1.8*cm
CW = W - LM - RM   # usable column width  ~  540 pts

# ── Styles (compact sizes) ─────────────────────────────────────────────────
def S(name, **kw):
    return ParagraphStyle(name, **kw)

sub_head = S("SH", fontSize=9,  fontName="Helvetica-Bold",
              textColor=DARK_BLUE, spaceAfter=2, spaceBefore=5)
body     = S("BD", fontSize=8,  fontName="Helvetica",
              textColor=BLACK, spaceAfter=2, leading=11, alignment=TA_JUSTIFY)
code_s   = S("CS", fontSize=5.8, fontName="Courier",
              textColor=colors.HexColor("#1a1a1a"),
              backColor=GREY_BG, spaceAfter=0, leading=7.5,
              leftIndent=3, rightIndent=3)
kv_key   = S("KK", fontSize=8, fontName="Helvetica-Bold", textColor=DARK_BLUE)
kv_val   = S("KV", fontSize=8, fontName="Helvetica",      textColor=BLACK)
cap_s    = S("CP", fontSize=7, fontName="Helvetica-Oblique",
              textColor=colors.HexColor("#555"), alignment=TA_CENTER,
              spaceBefore=1, spaceAfter=4)

# ── Helpers ────────────────────────────────────────────────────────────────
def hr():
    return HRFlowable(width="100%", thickness=0.4, color=GREY_LINE,
                      spaceAfter=3, spaceBefore=3)

def banner(text, color=DARK_BLUE):
    p = Paragraph("<font color='white'><b>{}</b></font>".format(text),
                  S("bn", fontSize=10, fontName="Helvetica-Bold",
                    textColor=WHITE, alignment=TA_LEFT))
    t = Table([[p]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), color),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ]))
    return t

def kv_table(rows, col1=4.5*cm):
    col2 = CW - col1
    data = [[Paragraph("<b>{}</b>".format(k), kv_key),
             Paragraph(v, kv_val)] for k, v in rows]
    t = Table(data, colWidths=[col1, col2])
    t.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",    (0,0), (-1,-1), 2),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("RIGHTPADDING",  (0,0), (-1,-1), 4),
        ("ROWBACKGROUNDS",(0,0), (-1,-1), [WHITE, GREY_BG]),
        ("GRID",          (0,0), (-1,-1), 0.3, GREY_LINE),
    ]))
    return t

def tech_table(rows):
    hdr = [Paragraph("<b>Category</b>",
                     S("th1", fontSize=8, fontName="Helvetica-Bold", textColor=WHITE)),
           Paragraph("<b>Technique Applied</b>",
                     S("th2", fontSize=8, fontName="Helvetica-Bold", textColor=WHITE))]
    data = [hdr] + [[Paragraph(a, body), Paragraph(b, body)] for a, b in rows]
    c1, c2 = 4*cm, CW - 4*cm
    t = Table(data, colWidths=[c1, c2])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  DARK_BLUE),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, GREY_BG]),
        ("GRID",          (0,0), (-1,-1), 0.3, GREY_LINE),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",    (0,0), (-1,-1), 2),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
    ]))
    return t

def code_block(text):
    """3-column code layout to maximise density."""
    lines = text.split("\n")
    # strip consecutive blank lines down to 1
    cleaned = []
    prev_blank = False
    for ln in lines:
        is_blank = ln.strip() == ""
        if is_blank and prev_blank:
            continue
        cleaned.append(ln)
        prev_blank = is_blank

    def make_para(ln):
        safe = (ln.replace("&","&amp;")
                  .replace("<","&lt;")
                  .replace(">","&gt;"))
        return Paragraph(safe or " ", code_s)

    # Split into 3 equal columns
    n = len(cleaned)
    chunk = (n + 2) // 3
    col1 = cleaned[:chunk]
    col2 = cleaned[chunk:2*chunk]
    col3 = cleaned[2*chunk:]

    # Pad shorter cols
    max_len = max(len(col1), len(col2), len(col3))
    col1 += [""] * (max_len - len(col1))
    col2 += [""] * (max_len - len(col2))
    col3 += [""] * (max_len - len(col3))

    rows = [[make_para(a), make_para(b), make_para(c)]
            for a, b, c in zip(col1, col2, col3)]

    cw = CW / 3
    t = Table(rows, colWidths=[cw, cw, cw])
    t.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",    (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
        ("LEFTPADDING",   (0,0), (-1,-1), 2),
        ("RIGHTPADDING",  (0,0), (-1,-1), 2),
        ("BACKGROUND",    (0,0), (-1,-1), GREY_BG),
        ("LINEAFTER",     (0,0), (1,-1),  0.3, GREY_LINE),
    ]))
    return [t]

def two_images(path1, cap1, path2=None, cap2=None):
    """Place two figures side-by-side on one row to halve page usage."""
    iw = (CW - 0.4*cm) / 2
    ih = iw * 0.65

    def cell(path, cap):
        items = []
        if path and os.path.exists(path):
            items.append(Image(path, width=iw, height=ih))
        items.append(Paragraph(cap, cap_s))
        return items

    if path2:
        data = [[cell(path1, cap1), cell(path2, cap2)]]
        t = Table(data, colWidths=[iw + 0.2*cm, iw + 0.2*cm])
        t.setStyle(TableStyle([
            ("VALIGN",  (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING",  (0,0), (-1,-1), 0),
            ("RIGHTPADDING", (0,0), (-1,-1), 0),
            ("TOPPADDING",   (0,0), (-1,-1), 0),
            ("BOTTOMPADDING",(0,0), (-1,-1), 0),
        ]))
        return [t]
    else:
        # single wide image
        items = []
        if os.path.exists(path1):
            fw = CW
            fh = fw * 0.52
            items.append(Image(path1, width=fw, height=fh))
        items.append(Paragraph(cap1, cap_s))
        return items

def read_txt(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    return "(file not found)"

# ── Footer ──────────────────────────────────────────────────────────────────
_pg = [0]
def footer(c, doc):
    _pg[0] += 1
    n = _pg[0]
    if n == 1:
        return
    c.saveState()
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor("#888"))
    c.drawString(LM, 1.0*cm, "DMV Assignment  |  Purav  |  12413047")
    c.drawRightString(W - RM, 1.0*cm, "Page {}".format(n))
    c.setStrokeColor(GREY_LINE)
    c.setLineWidth(0.3)
    c.line(LM, 1.3*cm, W - RM, 1.3*cm)
    c.restoreState()

# ══════════════════════════════════════════════════════════════════════════
# STORY
# ══════════════════════════════════════════════════════════════════════════
story = []

# ─────────────────────────────────────────────────────────────────────────
# COVER PAGE  (compact — everything on one page)
# ─────────────────────────────────────────────────────────────────────────
story.append(Spacer(1, 1.2*cm))

# Title
t_title = Table([[Paragraph(
    "<b>DATA MINING &amp; VISUALIZATION</b>",
    S("tt", fontSize=20, fontName="Helvetica-Bold",
      textColor=DARK_BLUE, alignment=TA_CENTER))]], colWidths=[CW])
t_title.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,-1), YELLOW),
    ("TOPPADDING",    (0,0), (-1,-1), 12),
    ("BOTTOMPADDING", (0,0), (-1,-1), 12),
]))
story.append(t_title)
story.append(Spacer(1, 0.15*cm))

t_sub = Table([[Paragraph(
    "<font color='white'><b>MANDATORY ASSIGNMENT — HARDCOPY SUBMISSION</b></font>",
    S("st", fontSize=11, fontName="Helvetica-Bold",
      textColor=WHITE, alignment=TA_CENTER))]], colWidths=[CW])
t_sub.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,-1), DARK_BLUE),
    ("TOPPADDING",    (0,0), (-1,-1), 7),
    ("BOTTOMPADDING", (0,0), (-1,-1), 7),
]))
story.append(t_sub)
story.append(Spacer(1, 0.4*cm))

# Details
details = [
    ("Name",        "Purav"),
    ("Roll Number", "12413047"),
    ("Course",      "Data Mining & Visualization (DMV)"),
    ("Faculty",     "Dr. Mukesh Mann — Faculty Incharge, Head of Department"),
    ("Submission",  "Mandatory Assignment — 2 Topics from Table 2"),
]
story.append(kv_table(details, col1=3.8*cm))
story.append(Spacer(1, 0.4*cm))

# GitHub URL box
gh = Table([[
    Paragraph("<b>GitHub URL:</b>",
              S("gl", fontSize=9, fontName="Helvetica-Bold",
                textColor=WHITE, alignment=TA_CENTER)),
    Paragraph("https://github.com/Golu-Nirban/DMV-Assignment",
              S("gu", fontSize=10, fontName="Helvetica-Bold",
                textColor=YELLOW, alignment=TA_CENTER))
]], colWidths=[3.5*cm, CW - 3.5*cm])
gh.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,-1), DARK_BLUE),
    ("TOPPADDING",    (0,0), (-1,-1), 8),
    ("BOTTOMPADDING", (0,0), (-1,-1), 8),
    ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ("LINEBELOW",     (0,0), (-1,-1), 1.5, YELLOW),
]))
story.append(gh)
story.append(Spacer(1, 0.4*cm))

# Project cards
pc = Table([[
    Paragraph("<b>PROJECT 1</b><br/>Healthcare Patient Readmission Analysis",
              S("p1", fontSize=10, fontName="Helvetica-Bold",
                textColor=WHITE, alignment=TA_CENTER, leading=15)),
    Paragraph("<b>PROJECT 2</b><br/>Air Quality &amp; Climate Data Analytics",
              S("p2", fontSize=10, fontName="Helvetica-Bold",
                textColor=WHITE, alignment=TA_CENTER, leading=15)),
]], colWidths=[(CW - 0.3*cm)/2]*2, rowHeights=[1.8*cm])
pc.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (0,-1), MID_BLUE),
    ("BACKGROUND", (1,0), (1,-1), colors.HexColor("#27AE60")),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
]))
story.append(pc)
story.append(Spacer(1, 0.5*cm))

# Signature
sig = Table([
    [Paragraph("<b>Student Signature</b>",
               S("ss", fontSize=8, fontName="Helvetica-Bold",
                 textColor=DARK_BLUE, alignment=TA_CENTER)),
     Paragraph("<b>Faculty Signature / Stamp</b>",
               S("fs", fontSize=8, fontName="Helvetica-Bold",
                 textColor=DARK_BLUE, alignment=TA_CENTER))],
    [Paragraph("<br/><br/>_________________________",
               S("sl", fontSize=8, alignment=TA_CENTER)),
     Paragraph("<br/><br/>_________________________",
               S("fl", fontSize=8, alignment=TA_CENTER))],
    [Paragraph("Purav  |  12413047",
               S("sn", fontSize=7, textColor=colors.HexColor("#888"),
                 alignment=TA_CENTER)),
     Paragraph("Dr. Mukesh Mann",
               S("fn", fontSize=7, textColor=colors.HexColor("#888"),
                 alignment=TA_CENTER))],
], colWidths=[(CW - 0.3*cm)/2]*2)
sig.setStyle(TableStyle([
    ("BOX",           (0,0), (0,-1), 0.4, GREY_LINE),
    ("BOX",           (1,0), (1,-1), 0.4, GREY_LINE),
    ("BACKGROUND",    (0,0), (-1,0), GREY_BG),
    ("TOPPADDING",    (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
]))
story.append(sig)
story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────
# PROJECT BUILDER  (space-optimised)
# ─────────────────────────────────────────────────────────────────────────
def add_project(num, title, color, log_path, code_path, figs,
                hyp, dataset, techniques, results):

    # ── Overview page: hypothesis + dataset + techniques + results all together
    story.append(banner("PROJECT {}  —  {}".format(num, title), color))
    story.append(Spacer(1, 0.2*cm))

    story.append(Paragraph("Problem Formulation & Hypothesis", sub_head))
    story.append(hr())
    for line in hyp:
        if line:
            story.append(Paragraph(line, body))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("Dataset Information", sub_head))
    story.append(hr())
    story.append(kv_table(dataset, col1=3.8*cm))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("Techniques Applied", sub_head))
    story.append(hr())
    story.append(tech_table(techniques))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("Key Results & Statistical Findings", sub_head))
    story.append(hr())
    story.append(kv_table(results, col1=5.5*cm))

    # ── Console output on next page
    story.append(PageBreak())
    story.append(banner("PROJECT {}  —  Console Output".format(num), color))
    story.append(Spacer(1, 0.1*cm))
    story.extend(code_block(read_txt(log_path)))

    # ── Figures: 2 per page
    story.append(PageBreak())
    story.append(banner("PROJECT {}  —  Visualizations".format(num), color))
    story.append(Spacer(1, 0.2*cm))

    fig_pairs = []
    for i in range(0, len(figs), 2):
        fig_pairs.append(figs[i:i+2])

    for pair in fig_pairs:
        if len(pair) == 2:
            story.extend(two_images(pair[0][0], pair[0][1],
                                     pair[1][0], pair[1][1]))
        else:
            story.extend(two_images(pair[0][0], pair[0][1]))
        story.append(Spacer(1, 0.3*cm))

    # ── Source code on next page
    story.append(PageBreak())
    story.append(banner("PROJECT {}  —  Python Source Code".format(num), color))
    story.append(Spacer(1, 0.1*cm))
    story.extend(code_block(read_txt(code_path)))
    story.append(PageBreak())


# ══════════════════════════════════════════════════════════════════════════
# PROJECT 1  DATA
# ══════════════════════════════════════════════════════════════════════════
p1_hyp = [
    "<b>Problem Statement:</b> Hospital readmissions within 30 days are a key "
    "quality indicator and cost driver. This study analyses patient demographics, "
    "clinical measurements, and admission history to identify readmission risk patterns.",
    "<b>H0:</b> Patient age, diagnoses, and length-of-stay have NO significant "
    "relationship with 30-day readmission.",
    "<b>H1:</b> Higher comorbidity scores, longer stays, and more prior admissions "
    "significantly increase readmission likelihood.",
    "<b>Universe:</b> Adult in-patients (age >= 18) at a 500-bed hospital over one year. "
    "<b>Sample:</b> 2000 synthetic records — np.random.seed(12413047).",
]
p1_dataset = [
    ("Type",             "Synthetic CSV — np.random.seed(12413047)"),
    ("Records",          "2,000 patient records"),
    ("Features",         "age, gender, LOS, num_diagnoses, num_medications, prior_admissions, hba1c, bmi, insurance, discharge_to"),
    ("Target",           "readmitted_30d  (0=No, 1=Yes)"),
    ("Missing",          "~5% in hba1c, bmi"),
    ("Readmission Rate", "17.3%"),
]
p1_tech = [
    ("EDA",                       "Descriptive stats, Pearson r, Chi-square, One-Way ANOVA"),
    ("Missing Data",              "Mean imputation — SimpleImputer (hba1c, bmi)"),
    ("Outlier Detection",         "Z-Score |z|>3: 39 rows; Tukey IQR fences"),
    ("Noise Smoothing",           "Binning: age -> 5 bands (<30, 30-45, 45-60, 60-75, 75+)"),
    ("Encoding",                  "LabelEncoder — gender, insurance, discharge_to, age_band"),
    ("Redundancy",                "Pearson r: medications vs diagnoses"),
    ("Dimensionality Reduction",  "PCA 95% variance (10 -> 10 components)"),
    ("Numerosity Reduction",      "K-Means k=4; Linear Regression baseline"),
    ("Discretisation",            "prior_admissions -> None/Low/Moderate/High"),
    ("Stratified Sampling",       "10% sample balanced by readmission label"),
    ("Classification",            "Leakage-free: StandardScaler + Logistic Regression (80/20 split)"),
    ("OLAP",                      "Roll-Up, Drill-Down, Slice, Dice, Pivot"),
    ("Visualization",             "Histogram, ECDF, Violin, Heatmap, Box, PCA/K-Means scatter, Dashboard"),
]
p1_results = [
    ("Readmission Rate",    "17.3%  (346 / 2000 patients)"),
    ("Z-Score Outliers",    "39 rows  (|z| > 3)"),
    ("PCA",                 "10 -> 10 components (uniform variance)"),
    ("K-Means",             "4 clusters with distinct clinical profiles"),
    ("Chi-square",          "Gender vs Readmission: chi2=5.355, p=0.021 (significant)"),
    ("ANOVA (LOS)",         "F=0.32, p=0.809 (not significant across insurance groups)"),
    ("Classifier Accuracy", "81%  |  Precision (Not Readmitted): 0.82"),
    ("H1 Verdict",          "PARTIALLY SUPPORTED — gender significant; LOS/insurance not"),
]
p1_figs = [
    (os.path.join(P1_OUT, "fig1_eda_overview.png"),       "Fig 1 — EDA: Histograms, ECDF, Violin, Heatmap"),
    (os.path.join(P1_OUT, "fig2_preprocessing.png"),      "Fig 2 — Preprocessing: Outliers, Box Plots, Binning"),
    (os.path.join(P1_OUT, "fig3_pca_clustering.png"),     "Fig 3 — PCA & K-Means Clustering"),
    (os.path.join(P1_OUT, "fig4_executive_dashboard.png"),"Fig 4 — Executive Dashboard (Tufte-style)"),
]

add_project(1, "Healthcare Patient Readmission Analysis",
            DARK_BLUE, P1_LOG, P1_CODE, p1_figs,
            p1_hyp, p1_dataset, p1_tech, p1_results)


# ══════════════════════════════════════════════════════════════════════════
# PROJECT 2  DATA
# ══════════════════════════════════════════════════════════════════════════
p2_hyp = [
    "<b>Problem Statement:</b> This study analyses hourly air quality readings "
    "(PM2.5, NO2, CO, O3, temperature, humidity) across four city zones over one year "
    "to identify pollution patterns, build a PM2.5 prediction model, and segment stations.",
    "<b>H0:</b> Temperature, humidity, and traffic proxies have NO significant effect on PM2.5.",
    "<b>H1:</b> PM2.5 is significantly correlated with NO2, CO, temperature, humidity "
    "and varies across zones and seasons.",
    "<b>Universe:</b> Hourly AQ station readings in a mid-sized Indian city, 2023. "
    "<b>Sample:</b> 3650 synthetic records — np.random.seed(12413047).",
]
p2_dataset = [
    ("Type",        "Synthetic CSV — np.random.seed(12413047)"),
    ("Records",     "3,650 hourly records"),
    ("Date Range",  "2023-01-01 to 2023-12-31"),
    ("Zones",       "Industrial, Residential, Commercial, Green"),
    ("Features",    "datetime, zone, season, hour, temp, humidity, wind, NO2, CO, O3"),
    ("Target",      "pm25 — PM2.5 concentration (ug/m3)"),
    ("Missing",     "~4% in NO2, O3"),
    ("Mean PM2.5",  "60.7 ug/m3"),
]
p2_tech = [
    ("EDA",                       "Descriptive stats, Pearson r, Chi-square, One-Way ANOVA x2"),
    ("Missing Data",              "Mean imputation — SimpleImputer (NO2, O3)"),
    ("Outlier Detection",         "Z-Score |z|>3: 75 rows; Tukey IQR fences"),
    ("Noise Smoothing",           "Binning: PM2.5 -> 5 AQI tiers (Good/Satisfac/Moderate/Poor/V.Poor)"),
    ("Encoding",                  "One-hot — zone and season (drop_first=True)"),
    ("Redundancy",                "Pearson r: CO vs NO2 (r=0.711)"),
    ("Robust Normalisation",      "RobustScaler on wind_speed"),
    ("Dimensionality Reduction",  "PCA 95% variance (12 -> 9 components)"),
    ("Numerosity Reduction",      "K-Means k=4; Linear Regression baseline"),
    ("Discretisation",            "PM2.5 -> 5 AQI numeric levels (1-5)"),
    ("Stratified Sampling",       "10% sample balanced by zone"),
    ("Regression",                "Leakage-free: StandardScaler + Ridge (alpha=1.0, 80/20 split)"),
    ("OLAP",                      "Roll-Up, Drill-Down, Slice, Dice, Pivot"),
    ("Visualization",             "Histogram, ECDF, Violin, Box, Heatmap, Time-series, Pie, "
                                  "Scatter, Actual vs Predicted, Residuals, Dashboard"),
]
p2_results = [
    ("Mean PM2.5",          "60.7 ug/m3  (Industrial: 72.1 ug/m3)"),
    ("Z-Score Outliers",    "75 rows  (|z| > 3)"),
    ("PCA",                 "12 -> 9 components (95% variance retained)"),
    ("K-Means",             "4 clusters with distinct pollution profiles"),
    ("Ridge R2",            "0.639  (63.9% variance explained)"),
    ("Ridge RMSE",          "8.72 ug/m3  |  Top predictor: NO2 (coef=9.76)"),
    ("ANOVA — Zones",       "F=726.88, p<0.0001  (highly significant)"),
    ("ANOVA — Seasons",     "F=86.77,  p<0.0001  (highly significant)"),
    ("Chi-square",          "AQI vs Zone: chi2=1169.6, p<0.0001"),
    ("Pearson r NO2/PM2.5", "r=0.727, p<0.0001  (strong positive)"),
    ("H1 Verdict",          "SUPPORTED — zones, seasons, NO2 all significant"),
]
p2_figs = [
    (os.path.join(P2_OUT, "fig1_eda_overview.png"),              "Fig 1 — EDA: Histograms, ECDF, Violin, Box, Heatmap, AQI"),
    (os.path.join(P2_OUT, "fig2_preprocessing.png"),             "Fig 2 — Preprocessing: Outliers, Box Plots, PM2.5 Binning"),
    (os.path.join(P2_OUT, "fig3_pca_clustering.png"),            "Fig 3 — PCA & K-Means Clustering"),
    (os.path.join(P2_OUT, "fig4_regression_stratification.png"), "Fig 4 — Ridge Regression & Stratification"),
    (os.path.join(P2_OUT, "fig5_executive_dashboard.png"),       "Fig 5 — Executive Dashboard (Tufte-style)"),
]

add_project(2, "Air Quality & Climate Data Analytics",
            GREEN_DARK, P2_LOG, P2_CODE, p2_figs,
            p2_hyp, p2_dataset, p2_tech, p2_results)


# ══════════════════════════════════════════════════════════════════════════
# BUILD
# ══════════════════════════════════════════════════════════════════════════
doc = SimpleDocTemplate(
    OUT,
    pagesize=A4,
    leftMargin=LM, rightMargin=RM,
    topMargin=TM,  bottomMargin=BM,
    title="DMV Assignment - Roll No. 12413047",
    author="Purav",
    subject="Data Mining & Visualization Mandatory Assignment",
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
size_mb = os.path.getsize(OUT) / 1024 / 1024
print("PDF saved  : {}".format(OUT))
print("File size  : {:.1f} MB".format(size_mb))
