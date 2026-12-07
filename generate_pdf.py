# -*- coding: utf-8 -*-
"""
Generate a print-ready PDF for DMV Assignment hardcopy submission.
Roll No. 12413047
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Image, HRFlowable
)

W, H = A4

# ── Colours ────────────────────────────────────────────────────────────────
DARK_BLUE  = colors.HexColor("#1A3A5C")
MID_BLUE   = colors.HexColor("#2980B9")
LIGHT_BLUE = colors.HexColor("#D6EAF8")
ACCENT     = colors.HexColor("#E74C3C")
GREEN_DARK = colors.HexColor("#1A6B3C")
GREY_BG    = colors.HexColor("#F4F6F7")
GREY_LINE  = colors.HexColor("#BDC3C7")
WHITE      = colors.white
BLACK      = colors.black
YELLOW     = colors.HexColor("#F9E79F")

# ── Paths ──────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
P1_DIR = os.path.join(BASE, "project1_healthcare_readmission")
P2_DIR = os.path.join(BASE, "project2_air_quality_analysis")
P1_OUT = os.path.join(P1_DIR, "outputs")
P2_OUT = os.path.join(P2_DIR, "outputs")
P1_CODE = os.path.join(P1_DIR, "healthcare_readmission.py")
P2_CODE = os.path.join(P2_DIR, "air_quality_analysis.py")
P1_LOG  = os.path.join(P1_DIR, "output.txt")
P2_LOG  = os.path.join(P2_DIR, "output.txt")
OUT     = os.path.join(BASE, "DMV_Assignment_12413047.pdf")

# ── Styles ─────────────────────────────────────────────────────────────────
def S(name, **kw):
    return ParagraphStyle(name, **kw)

sub_head  = S("SubHead", fontSize=11, fontName="Helvetica-Bold",
               textColor=DARK_BLUE, spaceAfter=4, spaceBefore=10)
body      = S("Body",    fontSize=9,  fontName="Helvetica",
               textColor=BLACK, spaceAfter=3, leading=14, alignment=TA_JUSTIFY)
code_s    = S("Code",    fontSize=6.5, fontName="Courier",
               textColor=colors.HexColor("#2C3E50"),
               backColor=GREY_BG, spaceAfter=0, leading=9,
               leftIndent=4, rightIndent=4)
kv_key    = S("KVKey",  fontSize=9, fontName="Helvetica-Bold",  textColor=DARK_BLUE)
kv_val    = S("KVVal",  fontSize=9, fontName="Helvetica",       textColor=BLACK)
caption   = S("Cap",    fontSize=8, fontName="Helvetica-Oblique",
               textColor=colors.HexColor("#7F8C8D"), alignment=TA_CENTER,
               spaceBefore=3, spaceAfter=10)

# ── Helpers ────────────────────────────────────────────────────────────────
def hr():
    return HRFlowable(width="100%", thickness=0.5, color=GREY_LINE,
                      spaceAfter=5, spaceBefore=5)

def banner(text, color=DARK_BLUE):
    p = Paragraph(
        "<font color='white'><b>{}</b></font>".format(text),
        S("ban", fontSize=12, fontName="Helvetica-Bold",
          textColor=WHITE, alignment=TA_LEFT))
    t = Table([[p]], colWidths=[W - 4*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), color),
        ("TOPPADDING",    (0,0), (-1,-1), 9),
        ("BOTTOMPADDING", (0,0), (-1,-1), 9),
        ("LEFTPADDING",   (0,0), (-1,-1), 12),
        ("RIGHTPADDING",  (0,0), (-1,-1), 12),
    ]))
    return t

def kv_table(rows, col1=5*cm):
    col2 = W - 4*cm - col1 - 0.5*cm
    data = [[Paragraph("<b>{}</b>".format(k), kv_key),
             Paragraph(v, kv_val)] for k, v in rows]
    t = Table(data, colWidths=[col1, col2])
    t.setStyle(TableStyle([
        ("VALIGN",           (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",       (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",    (0,0), (-1,-1), 4),
        ("LEFTPADDING",      (0,0), (-1,-1), 6),
        ("RIGHTPADDING",     (0,0), (-1,-1), 6),
        ("ROWBACKGROUNDS",   (0,0), (-1,-1), [WHITE, GREY_BG]),
        ("GRID",             (0,0), (-1,-1), 0.3, GREY_LINE),
    ]))
    return t

def tech_table(rows):
    hdr = [Paragraph("<b>Category</b>", S("th", fontSize=9, fontName="Helvetica-Bold",
                                           textColor=WHITE)),
           Paragraph("<b>Technique Applied</b>", S("th2", fontSize=9,
                                                    fontName="Helvetica-Bold",
                                                    textColor=WHITE))]
    data = [hdr] + [[Paragraph(a, body), Paragraph(b, body)] for a, b in rows]
    col2 = W - 4*cm - 4.5*cm - 0.5*cm
    t = Table(data, colWidths=[4.5*cm, col2])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  DARK_BLUE),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, GREY_BG]),
        ("GRID",          (0,0), (-1,-1), 0.3, GREY_LINE),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
    ]))
    return t

def code_block(text):
    out = []
    for line in text.split("\n"):
        safe = (line.replace("&","&amp;")
                    .replace("<","&lt;")
                    .replace(">","&gt;"))
        out.append(Paragraph(safe or " ", code_s))
    return out

def insert_image(path, cap=""):
    items = []
    if os.path.exists(path):
        iw = W - 4*cm
        ih = iw * 0.63
        items.append(Image(path, width=iw, height=ih))
        if cap:
            items.append(Paragraph(cap, caption))
    return items

def read_txt(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    return "(file not found)"

# ── Footer callback ────────────────────────────────────────────────────────
_page_counter = [0]

def footer(canvas_obj, doc):
    _page_counter[0] += 1
    n = _page_counter[0]
    if n == 1:
        return   # no footer on cover
    canvas_obj.saveState()
    canvas_obj.setFont("Helvetica", 7.5)
    canvas_obj.setFillColor(colors.HexColor("#7F8C8D"))
    canvas_obj.drawString(2*cm, 1.2*cm, "DMV Assignment  |  Golu Nirban")
    canvas_obj.drawRightString(W - 2*cm, 1.2*cm,
                               "Roll No. 12413047   |   Page {}".format(n))
    canvas_obj.setStrokeColor(GREY_LINE)
    canvas_obj.setLineWidth(0.4)
    canvas_obj.line(2*cm, 1.6*cm, W - 2*cm, 1.6*cm)
    canvas_obj.restoreState()

# ══════════════════════════════════════════════════════════════════════════
# STORY
# ══════════════════════════════════════════════════════════════════════════
story = []

# ─────────────────────────────────────────────────────────────────────────
# COVER PAGE
# ─────────────────────────────────────────────────────────────────────────
story.append(Spacer(1, 2*cm))

# Title banner
t = Table([[Paragraph(
    "<font color='#1A3A5C'><b>DATA MINING &amp; VISUALIZATION</b></font>",
    S("tt", fontSize=22, fontName="Helvetica-Bold",
      textColor=DARK_BLUE, alignment=TA_CENTER))]],
    colWidths=[W - 4*cm])
t.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,-1), YELLOW),
    ("TOPPADDING",    (0,0), (-1,-1), 16),
    ("BOTTOMPADDING", (0,0), (-1,-1), 16),
]))
story.append(t)
story.append(Spacer(1, 0.2*cm))

t2 = Table([[Paragraph(
    "<font color='white'><b>MANDATORY ASSIGNMENT — HARDCOPY SUBMISSION</b></font>",
    S("st", fontSize=12, fontName="Helvetica-Bold",
      textColor=WHITE, alignment=TA_CENTER))]],
    colWidths=[W - 4*cm])
t2.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,-1), DARK_BLUE),
    ("TOPPADDING",    (0,0), (-1,-1), 10),
    ("BOTTOMPADDING", (0,0), (-1,-1), 10),
]))
story.append(t2)
story.append(Spacer(1, 0.7*cm))

# Student details
details = [
    ("Name",         "Golu Nirban"),
    ("Roll Number",  "12413047"),
    ("Course",       "Data Mining & Visualization (DMV)"),
    ("Faculty",      "Dr. Mukesh Mann — Faculty Incharge, Head of Department"),
    ("Submission",   "Mandatory Assignment (2 Topics chosen from Table 2)"),
]
story.append(kv_table(details, col1=4.5*cm))
story.append(Spacer(1, 0.6*cm))

# GitHub URL
gh = Table([[
    Paragraph("<b>GitHub Repository URL:</b>",
              S("gl", fontSize=10, fontName="Helvetica-Bold",
                textColor=WHITE, alignment=TA_CENTER)),
    Paragraph("https://github.com/Golu-Nirban/DMV-Assignment",
              S("gu", fontSize=11, fontName="Helvetica-Bold",
                textColor=YELLOW, alignment=TA_CENTER))
]], colWidths=[5.5*cm, W - 4*cm - 5.5*cm])
gh.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,-1), DARK_BLUE),
    ("TOPPADDING",    (0,0), (-1,-1), 12),
    ("BOTTOMPADDING", (0,0), (-1,-1), 12),
    ("LEFTPADDING",   (0,0), (-1,-1), 10),
    ("RIGHTPADDING",  (0,0), (-1,-1), 10),
    ("LINEBELOW",     (0,0), (-1,-1), 2, YELLOW),
    ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
]))
story.append(gh)
story.append(Spacer(1, 0.6*cm))

# Two project cards
pc = Table([[
    Paragraph("<b>PROJECT 1</b><br/>Healthcare Patient<br/>Readmission Analysis",
              S("p1", fontSize=11, fontName="Helvetica-Bold",
                textColor=WHITE, alignment=TA_CENTER, leading=18)),
    Paragraph("<b>PROJECT 2</b><br/>Air Quality &amp;<br/>Climate Data Analytics",
              S("p2", fontSize=11, fontName="Helvetica-Bold",
                textColor=WHITE, alignment=TA_CENTER, leading=18)),
]], colWidths=[(W - 4*cm - 0.4*cm)/2]*2, rowHeights=[2.5*cm])
pc.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (0,-1), MID_BLUE),
    ("BACKGROUND", (1,0), (1,-1), colors.HexColor("#27AE60")),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 10),
    ("BOTTOMPADDING", (0,0), (-1,-1), 10),
]))
story.append(pc)
story.append(Spacer(1, 0.8*cm))

# Signature block
sig = Table([
    [Paragraph("<b>Student Signature</b>",
               S("ss", fontSize=9, fontName="Helvetica-Bold",
                 textColor=DARK_BLUE, alignment=TA_CENTER)),
     Paragraph("<b>Faculty Signature / Stamp</b>",
               S("fs", fontSize=9, fontName="Helvetica-Bold",
                 textColor=DARK_BLUE, alignment=TA_CENTER))],
    [Paragraph("<br/><br/><br/>____________________________",
               S("sl", fontSize=9, alignment=TA_CENTER)),
     Paragraph("<br/><br/><br/>____________________________",
               S("fl", fontSize=9, alignment=TA_CENTER))],
    [Paragraph("Golu Nirban  |  12413047",
               S("sn", fontSize=8, textColor=colors.HexColor("#7F8C8D"),
                 alignment=TA_CENTER)),
     Paragraph("Dr. Mukesh Mann",
               S("fn", fontSize=8, textColor=colors.HexColor("#7F8C8D"),
                 alignment=TA_CENTER))],
], colWidths=[(W - 4*cm - 0.4*cm)/2]*2)
sig.setStyle(TableStyle([
    ("BOX",           (0,0), (0,-1), 0.5, GREY_LINE),
    ("BOX",           (1,0), (1,-1), 0.5, GREY_LINE),
    ("BACKGROUND",    (0,0), (-1,0), GREY_BG),
    ("TOPPADDING",    (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
]))
story.append(sig)
story.append(PageBreak())


# ─────────────────────────────────────────────────────────────────────────
# PROJECT SECTION BUILDER
# ─────────────────────────────────────────────────────────────────────────
def add_project(num, title, color, out_dir, code_path, log_path,
                figs, hypothesis, dataset, techniques, results):

    # Section banner
    story.append(banner("PROJECT {}  —  {}".format(num, title), color))
    story.append(Spacer(1, 0.3*cm))

    # 1. Problem Formulation
    story.append(Paragraph("1.  Problem Formulation & Hypothesis", sub_head))
    story.append(hr())
    for line in hypothesis:
        story.append(Paragraph(line, body))
    story.append(Spacer(1, 0.3*cm))

    # 2. Dataset
    story.append(Paragraph("2.  Dataset Information", sub_head))
    story.append(hr())
    story.append(kv_table(dataset))
    story.append(Spacer(1, 0.3*cm))

    # 3. Techniques
    story.append(Paragraph("3.  Techniques Applied", sub_head))
    story.append(hr())
    story.append(tech_table(techniques))
    story.append(Spacer(1, 0.3*cm))

    # 4. Results
    story.append(Paragraph("4.  Key Results & Statistical Findings", sub_head))
    story.append(hr())
    story.append(kv_table(results, col1=6.5*cm))
    story.append(PageBreak())

    # 5. Console Output
    story.append(banner("PROJECT {}  —  Console Output (Full Run)".format(num), color))
    story.append(Spacer(1, 0.2*cm))
    story.extend(code_block(read_txt(log_path)))
    story.append(PageBreak())

    # 6. Figures
    for path, cap in figs:
        story.append(banner("PROJECT {}  —  {}".format(num, cap), color))
        story.append(Spacer(1, 0.2*cm))
        story.extend(insert_image(path, cap))
        story.append(PageBreak())

    # 7. Source Code
    story.append(banner("PROJECT {}  —  Python Source Code".format(num), color))
    story.append(Spacer(1, 0.2*cm))
    story.extend(code_block(read_txt(code_path)))
    story.append(PageBreak())


# ══════════════════════════════════════════════════════════════════════════
# PROJECT 1
# ══════════════════════════════════════════════════════════════════════════
p1_hyp = [
    "<b>Problem Statement:</b>  Hospital readmissions within 30 days are a key "
    "quality indicator and significant cost driver. This study analyses patient "
    "demographics, clinical measurements, and admission history to identify "
    "patterns that predict readmission risk.",
    "",
    "<b>H0:</b>  Patient age, number of diagnoses, and length-of-stay have NO "
    "significant relationship with 30-day readmission.",
    "",
    "<b>H1:</b>  Patients with higher comorbidity scores, longer stays, and more "
    "prior admissions are significantly more likely to be readmitted within 30 days.",
    "",
    "<b>Universe:</b>  All adult in-patients (age >= 18) admitted to a 500-bed "
    "general hospital over one calendar year.",
    "",
    "<b>Sample:</b>  2000 synthetic patient records generated with "
    "np.random.seed(12413047), mirroring distributions from the HCUP "
    "Nationwide Readmissions Database.",
]

p1_dataset = [
    ("Type",             "Synthetic CSV — np.random.seed(12413047)"),
    ("Records",          "2,000 patient records"),
    ("Features",         "age, gender, length_of_stay, num_diagnoses, num_medications, "
                         "prior_admissions, hba1c, bmi, insurance, discharge_to"),
    ("Target",           "readmitted_30d  (0 = Not Readmitted, 1 = Readmitted)"),
    ("Missing Values",   "~5% in hba1c and bmi (realistic simulation)"),
    ("Readmission Rate", "17.3%"),
    ("File",             "project1_healthcare_readmission/outputs/healthcare_dataset.csv"),
]

p1_tech = [
    ("Data Exploration",          "Descriptive stats, Pearson r matrix, Chi-square "
                                  "(gender vs readmission), One-Way ANOVA (LOS across insurance)"),
    ("Missing Data",              "Mean imputation via sklearn SimpleImputer (hba1c, bmi)"),
    ("Outlier Detection",         "Z-Score (|z|>3): 39 rows; Tukey IQR fences on all numeric cols"),
    ("Noise Smoothing",           "Binning: age -> age_band (<30, 30-45, 45-60, 60-75, 75+)"),
    ("Encoding",                  "LabelEncoder for gender, insurance, discharge_to, age_band"),
    ("Redundancy Test",           "Pearson r: num_medications vs num_diagnoses"),
    ("Dimensionality Reduction",  "PCA — 95% variance threshold (10 features -> 10 components)"),
    ("Numerosity Reduction",      "K-Means clustering (k=4); Linear Regression summary"),
    ("Supervised Discretisation", "prior_admissions -> None / Low / Moderate / High"),
    ("Stratified Sampling",       "10% sample stratified by readmission label"),
    ("Classification",            "Leakage-free pipeline: StandardScaler + Logistic Regression "
                                  "(train/test 80/20, stratified split)"),
    ("OLAP",                      "Roll-Up, Drill-Down (insurance x age_band), "
                                  "Slice (Medicare only), Dice (Medicare + prior_adm>2), "
                                  "Pivot (LOS by insurance x discharge)"),
    ("Visualization",             "Histogram, ECDF, Violin, Bar, Heatmap, Scatter, Box plots, "
                                  "PCA scatter, K-Means scatter, Tufte-style dashboard"),
]

p1_results = [
    ("Readmission Rate",    "17.3%  (346 / 2000 patients)"),
    ("Mean Age",            "59.6 years"),
    ("Mean Length of Stay", "5.0 days"),
    ("Z-Score Outliers",    "39 rows flagged (|z| > 3)"),
    ("PCA",                 "10 features -> 10 components (near-uniform variance distribution)"),
    ("K-Means Clusters",    "4 clusters with distinct clinical profiles"),
    ("Chi-square",          "Gender vs Readmission: chi2=5.355, p=0.021 (significant)"),
    ("ANOVA (LOS)",         "F=0.32, p=0.809 (LOS not significantly different across insurance)"),
    ("Classifier",          "Logistic Regression — Accuracy: 81%, Precision (Not Readm.): 0.82"),
    ("H1 Verdict",          "PARTIALLY SUPPORTED — gender is significant predictor; "
                            "insurance group differences in LOS are not significant"),
]

p1_figs = [
    (os.path.join(P1_OUT, "fig1_eda_overview.png"),
     "Figure 1 — EDA Overview: Histograms, ECDF, Violin, Correlation Heatmap"),
    (os.path.join(P1_OUT, "fig2_preprocessing.png"),
     "Figure 2 — Preprocessing: Z-Score Outliers, Box Plots, Age Binning"),
    (os.path.join(P1_OUT, "fig3_pca_clustering.png"),
     "Figure 3 — Dimensionality Reduction (PCA) & K-Means Clustering"),
    (os.path.join(P1_OUT, "fig4_executive_dashboard.png"),
     "Figure 4 — Executive Analytics Dashboard (Tufte-style, KPI tiles)"),
]

add_project(1, "Healthcare Patient Readmission Analysis",
            DARK_BLUE, P1_OUT, P1_CODE, P1_LOG,
            p1_figs, p1_hyp, p1_dataset, p1_tech, p1_results)


# ══════════════════════════════════════════════════════════════════════════
# PROJECT 2
# ══════════════════════════════════════════════════════════════════════════
p2_hyp = [
    "<b>Problem Statement:</b>  Urban air pollution is a critical public health "
    "issue. This study analyses hourly air quality sensor readings (PM2.5, NO2, "
    "CO, O3, temperature, humidity) across four city zones over one year to: "
    "(a) identify temporal and spatial pollution patterns, "
    "(b) build a predictive model for PM2.5 levels, and "
    "(c) segment stations by pollution behaviour.",
    "",
    "<b>H0:</b>  Temperature, humidity, and traffic-proxy indicators have NO "
    "significant effect on PM2.5 concentration.",
    "",
    "<b>H1:</b>  PM2.5 is significantly correlated with NO2, CO, temperature, "
    "and humidity, and varies significantly across city zones and seasons.",
    "",
    "<b>Universe:</b>  All hourly readings from air quality monitoring stations "
    "in a mid-sized Indian city for calendar year 2023.",
    "",
    "<b>Sample:</b>  3650 synthetic hourly records (approx. 1 reading per 2.4 hours) "
    "across 4 zones (Industrial, Residential, Commercial, Green), "
    "seeded with np.random.seed(12413047).",
]

p2_dataset = [
    ("Type",           "Synthetic CSV — np.random.seed(12413047)"),
    ("Records",        "3,650 hourly records"),
    ("Date Range",     "2023-01-01  to  2023-12-31"),
    ("Zones",          "Industrial, Residential, Commercial, Green"),
    ("Seasons",        "Winter, Spring, Summer, Monsoon"),
    ("Features",       "datetime, zone, season, hour, temperature, humidity, "
                       "wind_speed, NO2, CO, O3"),
    ("Target",         "pm25 — PM2.5 concentration (ug/m3, continuous)"),
    ("Missing Values", "~4% in NO2 and O3 (realistic simulation)"),
    ("Mean PM2.5",     "60.7 ug/m3"),
    ("File",           "project2_air_quality_analysis/outputs/air_quality_dataset.csv"),
]

p2_tech = [
    ("Data Exploration",          "Descriptive stats, Pearson r matrix, "
                                  "One-Way ANOVA x2 (PM2.5 across zones and seasons), "
                                  "Chi-square (AQI vs Zone), Pearson r (NO2 vs PM2.5)"),
    ("Missing Data",              "Mean imputation via sklearn SimpleImputer (NO2, O3)"),
    ("Outlier Detection",         "Z-Score (|z|>3): 75 rows; Tukey IQR fences on all numeric cols"),
    ("Noise Smoothing",           "Binning: PM2.5 -> AQI tiers "
                                  "(Good / Satisfactory / Moderate / Poor / Very Poor)"),
    ("Encoding",                  "One-hot encoding for zone and season (drop_first=True)"),
    ("Redundancy Test",           "Pearson r: CO vs NO2 (r=0.711, p<0.0001)"),
    ("Robust Normalisation",      "RobustScaler on wind_speed (outlier-resistant scaling)"),
    ("Dimensionality Reduction",  "PCA — 95% variance threshold (12 features -> 9 components)"),
    ("Numerosity Reduction",      "K-Means clustering (k=4); Linear Regression baseline"),
    ("Supervised Discretisation", "PM2.5 -> 5 AQI numeric levels (1 = Good ... 5 = Very Poor)"),
    ("Stratified Sampling",       "10% sample stratified by zone"),
    ("Regression",                "Leakage-free pipeline: StandardScaler + Ridge Regression "
                                  "(alpha=1.0); train/test 80/20"),
    ("OLAP",                      "Roll-Up (PM2.5 by season), Drill-Down (season x zone), "
                                  "Slice (Industrial), Dice (Industrial + Summer), "
                                  "Pivot (PM2.5 by zone x season)"),
    ("Visualization",             "Histogram, ECDF, Violin, Box, Heatmap, Scatter, "
                                  "Time-series (hourly PM2.5), Pie (AQI distribution), "
                                  "Actual vs Predicted, Residuals, Tufte-style dashboard"),
]

p2_results = [
    ("Mean PM2.5",           "60.7 ug/m3  (Industrial highest: 72.1 ug/m3)"),
    ("Z-Score Outliers",     "75 rows flagged (|z| > 3)"),
    ("PCA",                  "12 features -> 9 components (95% variance retained)"),
    ("K-Means Clusters",     "4 clusters with distinct pollution profiles"),
    ("Ridge R2",             "0.639  (63.9% of PM2.5 variance explained)"),
    ("Ridge RMSE",           "8.72 ug/m3"),
    ("Top Predictor",        "NO2  (Ridge coefficient = 9.76)"),
    ("ANOVA — Zones",        "F=726.88, p<0.0001  (zones differ significantly)"),
    ("ANOVA — Seasons",      "F=86.77,  p<0.0001  (seasons differ significantly)"),
    ("Chi-square",           "AQI vs Zone: chi2=1169.6, p<0.0001  (highly significant)"),
    ("Pearson r NO2/PM2.5",  "r=0.727, p<0.0001  (strong positive correlation)"),
    ("H1 Verdict",           "SUPPORTED — PM2.5 varies significantly across zones and seasons; "
                             "NO2 and humidity are the strongest predictors"),
]

p2_figs = [
    (os.path.join(P2_OUT, "fig1_eda_overview.png"),
     "Figure 1 — EDA Overview: Histograms, ECDF, Violin, Box, Heatmap, AQI"),
    (os.path.join(P2_OUT, "fig2_preprocessing.png"),
     "Figure 2 — Preprocessing: Z-Score Outliers, Box Plots, PM2.5 AQI Binning"),
    (os.path.join(P2_OUT, "fig3_pca_clustering.png"),
     "Figure 3 — PCA Dimensionality Reduction & K-Means Clustering"),
    (os.path.join(P2_OUT, "fig4_regression_stratification.png"),
     "Figure 4 — Ridge Regression: Actual vs Predicted, Residuals, Stratification"),
    (os.path.join(P2_OUT, "fig5_executive_dashboard.png"),
     "Figure 5 — Executive Analytics Dashboard (Tufte-style, KPI tiles)"),
]

add_project(2, "Air Quality & Climate Data Analytics",
            GREEN_DARK, P2_OUT, P2_CODE, P2_LOG,
            p2_figs, p2_hyp, p2_dataset, p2_tech, p2_results)


# ══════════════════════════════════════════════════════════════════════════
# BUILD
# ══════════════════════════════════════════════════════════════════════════
doc = SimpleDocTemplate(
    OUT,
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm,  bottomMargin=2.2*cm,
    title="DMV Assignment - Roll No. 12413047",
    author="Golu-Nirban",
    subject="Data Mining & Visualization Mandatory Assignment",
)

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF saved  : {}".format(OUT))
print("File size  : {:.1f} MB".format(os.path.getsize(OUT) / 1024 / 1024))
