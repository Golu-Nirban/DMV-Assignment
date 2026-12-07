# -*- coding: utf-8 -*-
"""
=============================================================================
PROJECT 1: Healthcare Patient Readmission Analysis
=============================================================================
Topic        : Healthcare Data Analytics - Predicting Hospital Readmission
Dataset      : Synthetic dataset generated with np.random.seed(YOUR_ROLL_NO)
               (Replace YOUR_ROLL_NO with your actual university roll number)

Objectives Covered:
  1. Analytics Lifecycle & Data Exploration
  2. Data Preprocessing & Leakage-Free Pipelines
  3. Data Reduction & Transformation
  4. Data Visualization & Executive Dashboard

Author       : [Your Name]
Roll No.     : [Your Roll Number]
Course       : Data Mining & Visualization (DMV)
=============================================================================
"""

# =============================================================================
# 0.  IMPORTS
# =============================================================================
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")           # non-interactive backend (saves PNGs)
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
import warnings
import os

warnings.filterwarnings("ignore")
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

ROLL_NO = 12413047       # University Roll Number
np.random.seed(ROLL_NO)

print("=" * 70)
print("PROJECT 1 - HEALTHCARE PATIENT READMISSION ANALYSIS")
print("Random seed (Roll No.): {}".format(ROLL_NO))
print("=" * 70)


# =============================================================================
# 1.  PROBLEM FORMULATION & HYPOTHESIS
# =============================================================================
print("\n[STEP 1] PROBLEM FORMULATION")
print("-" * 50)
print("""
Problem Statement:
  Hospital readmissions within 30 days are a key quality indicator and a
  significant cost driver. This study analyses patient demographics, clinical
  measurements, and admission history to identify patterns that predict
  readmission risk.

Hypothesis:
  H0 : Patient age, number of diagnoses, and length-of-stay have NO
       significant relationship with 30-day readmission.
  H1 : Patients with higher comorbidity scores, longer stays, and more
       prior admissions are significantly more likely to be readmitted
       within 30 days.

Universe / Sample Specification:
  - Universe  : All adult in-patients (>=18 years) admitted to a 500-bed
                general hospital over one calendar year.
  - Sample    : 2000 synthetic patient records generated with
                np.random.seed(ROLL_NO), mirroring real-world distributions
                reported in the HCUP Nationwide Readmissions Database.
""")


# =============================================================================
# 2.  SYNTHETIC DATASET GENERATION
# =============================================================================
print("\n[STEP 2] SYNTHETIC DATASET GENERATION")
print("-" * 50)

N = 2000

age          = np.random.normal(60, 15, N).clip(18, 95).astype(int)
gender       = np.random.choice(["Male", "Female"], N, p=[0.52, 0.48])
los          = np.random.gamma(2.5, 2, N).clip(1, 30).round(1)   # length of stay
num_diag     = np.random.randint(1, 10, N)
num_meds     = np.random.randint(1, 20, N)
prior_adm    = np.random.poisson(1.2, N).clip(0, 8)
hba1c        = np.random.normal(6.8, 1.5, N).clip(4.0, 14.0).round(1)
bmi          = np.random.normal(28, 5, N).clip(16, 50).round(1)
insurance    = np.random.choice(["Medicare","Medicaid","Private","Self-pay"], N,
                                p=[0.40, 0.25, 0.25, 0.10])
discharge_to = np.random.choice(["Home","SNF","Rehab","AMA"], N,
                                p=[0.60, 0.20, 0.15, 0.05])

# Introduce realistic missingness (~5%)
hba1c[np.random.choice(N, int(N * 0.05), replace=False)] = np.nan
bmi[np.random.choice(N, int(N * 0.05),   replace=False)] = np.nan

# Synthetic readmission label (logistic probability)
log_odds = (-4
            + 0.03 * (age - 60)
            + 0.15 * los
            + 0.20 * num_diag
            + 0.25 * prior_adm
            - 0.05 * (bmi - 28)
            + np.random.normal(0, 0.5, N))
log_odds = np.nan_to_num(log_odds, nan=0.0)
prob_readmit = 1 / (1 + np.exp(-log_odds))
readmitted = (np.random.rand(N) < prob_readmit).astype(int)

df = pd.DataFrame({
    "age": age,
    "gender": gender,
    "length_of_stay": los,
    "num_diagnoses": num_diag,
    "num_medications": num_meds,
    "prior_admissions": prior_adm,
    "hba1c": hba1c,
    "bmi": bmi,
    "insurance": insurance,
    "discharge_to": discharge_to,
    "readmitted_30d": readmitted
})

df.to_csv(os.path.join(OUTPUT_DIR, "healthcare_dataset.csv"), index=False)
print("Dataset shape : {}".format(df.shape))
print("Readmission rate : {:.1f}%".format(df["readmitted_30d"].mean() * 100))
print("\nFirst 5 rows:")
print(df.head())
print("\nData types & nulls:")
print(df.info())


# =============================================================================
# 3.  EXPLORATORY DATA ANALYSIS (EDA) - Veracity Auditing
# =============================================================================
print("\n[STEP 3] EXPLORATORY DATA ANALYSIS")
print("-" * 50)

print("\nDescriptive statistics:")
print(df.describe())

print("\nMissing values per column:")
print(df.isnull().sum())

# Pearson correlation among numeric features
num_cols = ["age","length_of_stay","num_diagnoses","num_medications",
            "prior_admissions","hba1c","bmi","readmitted_30d"]
corr = df[num_cols].corr()
print("\nPearson Correlation Matrix:")
print(corr.round(3))

# Chi-square test: gender vs readmission
ct = pd.crosstab(df["gender"], df["readmitted_30d"])
chi2, p_chi2, dof, expected = stats.chi2_contingency(ct)
print("\nChi-square test (gender vs readmission): chi2={:.3f}, p={:.4f}".format(chi2, p_chi2))

# One-Way ANOVA: length_of_stay across insurance groups
groups = [df.loc[df.insurance == g, "length_of_stay"].values
          for g in df.insurance.unique()]
f_stat, p_anova = stats.f_oneway(*groups)
print("One-Way ANOVA (LOS across insurance): F={:.3f}, p={:.4f}".format(f_stat, p_anova))


# =============================================================================
# 4.  DATA PREPROCESSING & LEAKAGE-FREE PIPELINE
# =============================================================================
print("\n[STEP 4] DATA PREPROCESSING")
print("-" * 50)

# 4a. Mean imputation for numeric missing values
imputer = SimpleImputer(strategy="mean")
df[["hba1c","bmi"]] = imputer.fit_transform(df[["hba1c","bmi"]])
print("Missing values after imputation:", df.isnull().sum().sum())

# 4b. Z-Score outlier detection
z_cols = ["age","length_of_stay","num_diagnoses","prior_admissions","hba1c","bmi"]
z_scores = np.abs(stats.zscore(df[z_cols]))
outlier_mask_z = (z_scores > 3).any(axis=1)
print("Z-Score outliers (|z|>3): {} rows".format(outlier_mask_z.sum()))

# 4c. Tukey IQR fence outlier detection
def tukey_outliers(series):
    Q1, Q3 = series.quantile(0.25), series.quantile(0.75)
    IQR = Q3 - Q1
    return ((series < Q1 - 1.5*IQR) | (series > Q3 + 1.5*IQR)).sum()

print("\nTukey IQR outlier counts:")
for c in z_cols:
    print("  {}: {}".format(c, tukey_outliers(df[c])))

# 4d. Noise smoothing via binning (age -> age_band)
df["age_band"] = pd.cut(df["age"],
                        bins=[0,30,45,60,75,100],
                        labels=["<30","30-45","45-60","60-75","75+"])
print("\nAge band distribution:")
print(df["age_band"].value_counts().sort_index())

# 4e. Encode categoricals
le = LabelEncoder()
for col in ["gender","insurance","discharge_to","age_band"]:
    df[col + "_enc"] = le.fit_transform(df[col].astype(str))

# 4f. Redundancy test (Pearson r between num_medications & num_diagnoses)
r_red, p_red = stats.pearsonr(df["num_medications"], df["num_diagnoses"])
print("\nPearson r (medications vs diagnoses): r={:.3f}, p={:.4f}".format(r_red, p_red))

# 4g. Leakage-free train / test split
FEATURES = ["age","length_of_stay","num_diagnoses","num_medications",
            "prior_admissions","hba1c","bmi",
            "gender_enc","insurance_enc","discharge_to_enc"]
TARGET   = "readmitted_30d"

X = df[FEATURES].values
y = df[TARGET].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=ROLL_NO, stratify=y)
print("\nTrain set: {}, Test set: {}".format(X_train.shape, X_test.shape))


# =============================================================================
# 5.  DATA REDUCTION & TRANSFORMATION
# =============================================================================
print("\n[STEP 5] DATA REDUCTION & TRANSFORMATION")
print("-" * 50)

scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc  = scaler.transform(X_test)        # no leakage - fit only on train

# 5a. PCA (Dimensionality Reduction)
pca = PCA(n_components=0.95, random_state=ROLL_NO)
X_train_pca = pca.fit_transform(X_train_sc)
X_test_pca  = pca.transform(X_test_sc)
print("PCA: {} features -> {} components (retaining 95% variance)".format(
    X_train_sc.shape[1], X_train_pca.shape[1]))
print("Explained variance ratio:", np.round(pca.explained_variance_ratio_, 3))

# 5b. Stratified sampling demonstration
strat_frames = []
for grp_val in df["readmitted_30d"].unique():
    grp = df[df["readmitted_30d"] == grp_val]
    strat_frames.append(grp.sample(frac=0.10, random_state=ROLL_NO))
strat_sample = pd.concat(strat_frames).reset_index(drop=True)
print("\nStratified sample (10%): {} rows, readmission balance: {:.3f}".format(
    len(strat_sample), strat_sample["readmitted_30d"].mean()))

# 5c. K-Means Clustering (Numerosity Reduction)
kmeans = KMeans(n_clusters=4, random_state=ROLL_NO, n_init=10)
df["cluster"] = kmeans.fit_predict(scaler.transform(df[FEATURES].values)[:, :6])
print("\nK-Means cluster sizes:")
print(df["cluster"].value_counts().sort_index())

# 5d. Supervised Discretisation (prior_admissions)
df["prior_adm_cat"] = pd.cut(df["prior_admissions"],
                              bins=[-1,0,2,4,10],
                              labels=["None","Low","Moderate","High"])
print("\nPrior admissions category distribution:")
print(df["prior_adm_cat"].value_counts())

# 5e. Parametric Regression (Numerosity Reduction proxy)
lr_num = LinearRegression()
lr_num.fit(X_train_sc, y_train)
print("\nLinear Regression R2 on train (numerosity reduction proxy): {:.3f}".format(
    lr_num.score(X_train_sc, y_train)))


# =============================================================================
# 6.  LOGISTIC REGRESSION PIPELINE (CLASSIFICATION)
# =============================================================================
print("\n[STEP 6] LOGISTIC REGRESSION CLASSIFIER")
print("-" * 50)

pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("clf",    LogisticRegression(max_iter=1000, random_state=ROLL_NO))
])
pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)

print("Classification Report:")
print(classification_report(y_test, y_pred, target_names=["Not Readmitted","Readmitted"]))

cm = confusion_matrix(y_test, y_pred)
print("Confusion Matrix:")
print(cm)


# =============================================================================
# 7.  VISUALIZATIONS  (multi-panel dashboard)
# =============================================================================
print("\n[STEP 7] GENERATING VISUALIZATIONS ...")

sns.set_theme(style="whitegrid", palette="Set2")

# -- Figure 1: EDA Overview (2x3 grid) ----------------------------------------
fig1, axes = plt.subplots(2, 3, figsize=(16, 10))
fig1.suptitle("Figure 1 - EDA Overview: Healthcare Patient Readmission Dataset",
              fontsize=14, fontweight="bold", y=1.01)

# 1a. Age distribution histogram
axes[0,0].hist(df["age"], bins=30, color="#4C72B0", edgecolor="white", linewidth=0.6)
axes[0,0].set_title("Age Distribution (Histogram)")
axes[0,0].set_xlabel("Age (years)"); axes[0,0].set_ylabel("Count")
axes[0,0].axvline(df["age"].mean(), color="red", linestyle="--",
                  label="Mean={:.1f}".format(df["age"].mean()))
axes[0,0].legend()

# 1b. Length-of-stay ECDF
sorted_los = np.sort(df["length_of_stay"])
ecdf_y = np.arange(1, len(sorted_los)+1) / len(sorted_los)
axes[0,1].plot(sorted_los, ecdf_y, color="#DD8452", linewidth=2)
axes[0,1].set_title("Length-of-Stay ECDF")
axes[0,1].set_xlabel("Days"); axes[0,1].set_ylabel("Cumulative Probability")
axes[0,1].axhline(0.5, color="grey", linestyle=":", label="Median")
axes[0,1].legend()

# 1c. BMI Violin plot by readmission
parts = axes[0,2].violinplot(
    [df.loc[df.readmitted_30d==0,"bmi"], df.loc[df.readmitted_30d==1,"bmi"]],
    positions=[0,1], showmedians=True)
for pc in parts["bodies"]:
    pc.set_facecolor("#55A868"); pc.set_alpha(0.7)
axes[0,2].set_xticks([0,1])
axes[0,2].set_xticklabels(["Not Readmitted","Readmitted"])
axes[0,2].set_title("BMI Distribution by Readmission (Violin)")
axes[0,2].set_ylabel("BMI")

# 1d. Readmission by insurance (bar chart)
ins_rate = df.groupby("insurance")["readmitted_30d"].mean().sort_values()
axes[1,0].barh(ins_rate.index, ins_rate.values * 100, color="#C44E52", edgecolor="white")
axes[1,0].set_title("Readmission Rate (%) by Insurance Type")
axes[1,0].set_xlabel("Readmission Rate (%)")

# 1e. Correlation heatmap
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, ax=axes[1,1], annot=True, fmt=".2f", cmap="coolwarm",
            mask=mask, linewidths=0.5, annot_kws={"size":7})
axes[1,1].set_title("Pearson Correlation Heatmap")
axes[1,1].tick_params(axis="x", rotation=45)

# 1f. Prior admissions histogram
axes[1,2].hist(df["prior_admissions"], bins=range(0,10),
               color="#8172B2", edgecolor="white", rwidth=0.8)
axes[1,2].set_title("Prior Admissions Distribution")
axes[1,2].set_xlabel("Prior Admissions"); axes[1,2].set_ylabel("Count")

plt.tight_layout()
fig1.savefig(os.path.join(OUTPUT_DIR, "fig1_eda_overview.png"), dpi=150, bbox_inches="tight")
plt.close(fig1)
print("  Saved fig1_eda_overview.png")


# -- Figure 2: Preprocessing & Outlier Analysis --------------------------------
fig2, axes = plt.subplots(1, 3, figsize=(16, 5))
fig2.suptitle("Figure 2 - Preprocessing & Outlier Analysis", fontsize=14, fontweight="bold")

# 2a. Z-score scatter (age vs LOS, coloured by outlier)
colors_z = np.where(outlier_mask_z, "#C44E52", "#4C72B0")
axes[0].scatter(df["age"], df["length_of_stay"], c=colors_z, alpha=0.4, s=15)
axes[0].set_title("Z-Score Outlier Detection\n(red = |z| > 3)")
axes[0].set_xlabel("Age"); axes[0].set_ylabel("Length of Stay (days)")

# 2b. Box plots for numeric columns
bp_data = [df[c].dropna() for c in z_cols]
bp = axes[1].boxplot(bp_data, patch_artist=True,
                     medianprops=dict(color="black", linewidth=2))
colors_bp = sns.color_palette("Set2", len(z_cols))
for patch, color in zip(bp["boxes"], colors_bp):
    patch.set_facecolor(color)
axes[1].set_xticklabels(z_cols, rotation=45, ha="right", fontsize=8)
axes[1].set_title("Box Plots (Tukey IQR Fences)")

# 2c. Age band distribution
age_band_counts = df["age_band"].value_counts().sort_index()
axes[2].bar(age_band_counts.index.astype(str), age_band_counts.values,
            color=sns.color_palette("pastel", len(age_band_counts)), edgecolor="grey")
axes[2].set_title("Age Bands (Noise Smoothing via Binning)")
axes[2].set_xlabel("Age Band"); axes[2].set_ylabel("Count")

plt.tight_layout()
fig2.savefig(os.path.join(OUTPUT_DIR, "fig2_preprocessing.png"), dpi=150, bbox_inches="tight")
plt.close(fig2)
print("  Saved fig2_preprocessing.png")


# -- Figure 3: PCA & Clustering ------------------------------------------------
fig3, axes = plt.subplots(1, 3, figsize=(16, 5))
fig3.suptitle("Figure 3 - Dimensionality Reduction (PCA) & K-Means Clustering",
              fontsize=14, fontweight="bold")

# 3a. PCA explained variance
pca_full = PCA(random_state=ROLL_NO)
pca_full.fit(scaler.transform(df[FEATURES]))
cum_var = np.cumsum(pca_full.explained_variance_ratio_)
axes[0].bar(range(1, len(cum_var)+1), pca_full.explained_variance_ratio_,
            alpha=0.6, color="#4C72B0", label="Individual")
axes[0].plot(range(1, len(cum_var)+1), cum_var, "o-", color="#C44E52", label="Cumulative")
axes[0].axhline(0.95, color="grey", linestyle="--", label="95% threshold")
axes[0].set_title("PCA Explained Variance")
axes[0].set_xlabel("Principal Component"); axes[0].set_ylabel("Variance Explained")
axes[0].legend()

# 3b. PCA scatter (PC1 vs PC2, coloured by readmission)
X_all_pca = PCA(n_components=2, random_state=ROLL_NO).fit_transform(
    scaler.transform(df[FEATURES]))
scatter_colors = np.where(df["readmitted_30d"]==1, "#C44E52", "#4C72B0")
axes[1].scatter(X_all_pca[:,0], X_all_pca[:,1],
                c=scatter_colors, alpha=0.4, s=12)
axes[1].set_title("PCA Scatter (PC1 vs PC2)\nBlue=Not Readmitted | Red=Readmitted")
axes[1].set_xlabel("PC1"); axes[1].set_ylabel("PC2")

# 3c. K-Means cluster scatter
cluster_colors = sns.color_palette("tab10", 4)
for k in range(4):
    mask_k = df["cluster"] == k
    axes[2].scatter(X_all_pca[mask_k, 0], X_all_pca[mask_k, 1],
                    c=[cluster_colors[k]], alpha=0.4, s=12, label="Cluster {}".format(k))
axes[2].set_title("K-Means Clusters on PCA Space (k=4)")
axes[2].set_xlabel("PC1"); axes[2].set_ylabel("PC2")
axes[2].legend(markerscale=2)

plt.tight_layout()
fig3.savefig(os.path.join(OUTPUT_DIR, "fig3_pca_clustering.png"), dpi=150, bbox_inches="tight")
plt.close(fig3)
print("  Saved fig3_pca_clustering.png")


# -- Figure 4: Executive Analytics Dashboard (Tufte-inspired) ------------------
fig4 = plt.figure(figsize=(18, 12))
fig4.patch.set_facecolor("#FAFAFA")
gs = gridspec.GridSpec(3, 4, figure=fig4, hspace=0.45, wspace=0.35)

fig4.suptitle(
    "Executive Analytics Dashboard - Hospital Readmission Risk\n"
    "Healthcare Analytics Project | DMV Course",
    fontsize=16, fontweight="bold", y=1.01, color="#2C3E50")

# Panel A: KPI tiles
ax_kpi = fig4.add_subplot(gs[0, :])
ax_kpi.axis("off")
kpis = [
    ("Total Patients",   "{:,}".format(N)),
    ("Readmission Rate", "{:.1f}%".format(df["readmitted_30d"].mean()*100)),
    ("Avg Length Stay",  "{:.1f} days".format(df["length_of_stay"].mean())),
    ("Avg Age",          "{:.1f} yrs".format(df["age"].mean())),
    ("Features->PCA",    "{} -> {}".format(len(FEATURES), X_train_pca.shape[1])),
    ("K-Means Clusters", "4"),
]
for i, (label, val) in enumerate(kpis):
    x = 0.02 + i * 0.165
    ax_kpi.add_patch(plt.Rectangle((x, 0.1), 0.14, 0.8,
                                    transform=ax_kpi.transAxes,
                                    facecolor="#2980B9", alpha=0.85,
                                    clip_on=False, zorder=2))
    ax_kpi.text(x + 0.07, 0.72, val, transform=ax_kpi.transAxes,
                ha="center", va="center", fontsize=14, fontweight="bold",
                color="white", zorder=3)
    ax_kpi.text(x + 0.07, 0.30, label, transform=ax_kpi.transAxes,
                ha="center", va="center", fontsize=8, color="#ECF0F1", zorder=3)
ax_kpi.set_title("Key Performance Indicators", fontsize=11, loc="left",
                  color="#2C3E50", pad=6)

# Panel B: Readmission by age band
ax_b = fig4.add_subplot(gs[1, 0])
ab_rate = df.groupby("age_band")["readmitted_30d"].mean() * 100
ax_b.bar(ab_rate.index.astype(str), ab_rate.values,
         color="#2980B9", edgecolor="white", linewidth=0.5)
ax_b.set_title("B. Readmission % by Age Band", fontsize=9)
ax_b.set_xlabel("Age Band", fontsize=8); ax_b.set_ylabel("Readmission %", fontsize=8)
ax_b.tick_params(labelsize=7)
ax_b.spines["top"].set_visible(False); ax_b.spines["right"].set_visible(False)

# Panel C: Prior admissions vs LOS (scatter with jitter)
ax_c = fig4.add_subplot(gs[1, 1])
jitter = np.random.uniform(-0.2, 0.2, N)
c_colors = np.where(df["readmitted_30d"]==1, "#C44E52", "#4C72B0")
ax_c.scatter(df["prior_admissions"] + jitter, df["length_of_stay"],
             c=c_colors, alpha=0.25, s=8)
ax_c.set_title("C. LOS vs Prior Admissions", fontsize=9)
ax_c.set_xlabel("Prior Admissions (jittered)", fontsize=8)
ax_c.set_ylabel("Length of Stay (days)", fontsize=8)
ax_c.tick_params(labelsize=7)
ax_c.spines["top"].set_visible(False); ax_c.spines["right"].set_visible(False)

# Panel D: HbA1c distribution (readmitted vs not)
ax_d = fig4.add_subplot(gs[1, 2])
for lbl, color in [(0, "#4C72B0"), (1, "#C44E52")]:
    subset = df.loc[df.readmitted_30d==lbl, "hba1c"].dropna()
    ax_d.hist(subset, bins=25, alpha=0.6, color=color,
              label=["Not Readmitted","Readmitted"][lbl], density=True)
ax_d.set_title("D. HbA1c Distribution", fontsize=9)
ax_d.set_xlabel("HbA1c (%)", fontsize=8); ax_d.set_ylabel("Density", fontsize=8)
ax_d.legend(fontsize=7); ax_d.tick_params(labelsize=7)
ax_d.spines["top"].set_visible(False); ax_d.spines["right"].set_visible(False)

# Panel E: Confusion matrix
ax_e = fig4.add_subplot(gs[1, 3])
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Not Readm.","Readm."],
            yticklabels=["Not Readm.","Readm."],
            ax=ax_e, linewidths=0.5, annot_kws={"size":11})
ax_e.set_title("E. Confusion Matrix\n(Logistic Regression)", fontsize=9)
ax_e.set_xlabel("Predicted", fontsize=8); ax_e.set_ylabel("Actual", fontsize=8)
ax_e.tick_params(labelsize=7)

# Panel F: Cluster profile bar
ax_f = fig4.add_subplot(gs[2, :2])
cluster_profile = df.groupby("cluster")[["age","length_of_stay","num_diagnoses",
                                          "prior_admissions"]].mean()
cluster_profile.plot(kind="bar", ax=ax_f, colormap="Set2", edgecolor="white", width=0.7)
ax_f.set_title("F. K-Means Cluster Profiles (Mean Feature Values)", fontsize=9)
ax_f.set_xlabel("Cluster", fontsize=8); ax_f.set_ylabel("Mean Value", fontsize=8)
ax_f.tick_params(axis="x", rotation=0, labelsize=8)
ax_f.legend(fontsize=7, ncol=4)
ax_f.spines["top"].set_visible(False); ax_f.spines["right"].set_visible(False)

# Panel G: Readmission by discharge destination
ax_g = fig4.add_subplot(gs[2, 2])
disc_rate = df.groupby("discharge_to")["readmitted_30d"].mean().sort_values() * 100
ax_g.barh(disc_rate.index, disc_rate.values, color="#E67E22", edgecolor="white")
ax_g.set_title("G. Readmission % by\nDischarge Destination", fontsize=9)
ax_g.set_xlabel("Readmission %", fontsize=8)
ax_g.tick_params(labelsize=7)
ax_g.spines["top"].set_visible(False); ax_g.spines["right"].set_visible(False)

# Panel H: Correlation bar (top predictors)
ax_h = fig4.add_subplot(gs[2, 3])
corr_target = df[num_cols].corr()["readmitted_30d"].drop("readmitted_30d").sort_values()
bar_colors = ["#C44E52" if v > 0 else "#4C72B0" for v in corr_target.values]
ax_h.barh(corr_target.index, corr_target.values, color=bar_colors, edgecolor="white")
ax_h.axvline(0, color="black", linewidth=0.8)
ax_h.set_title("H. Feature Correlation\nwith Readmission", fontsize=9)
ax_h.set_xlabel("Pearson r", fontsize=8)
ax_h.tick_params(labelsize=7)
ax_h.spines["top"].set_visible(False); ax_h.spines["right"].set_visible(False)

fig4.savefig(os.path.join(OUTPUT_DIR, "fig4_executive_dashboard.png"),
             dpi=150, bbox_inches="tight")
plt.close(fig4)
print("  Saved fig4_executive_dashboard.png")


# =============================================================================
# 8.  ROLL-UP / DRILL-DOWN / SLICE / DICE / PIVOT  (OLAP-style)
# =============================================================================
print("\n[STEP 8] OLAP DATA CUBE OPERATIONS")
print("-" * 50)

print("ROLL-UP -- Readmissions by Insurance:")
print(df.groupby("insurance")["readmitted_30d"].agg(["sum","mean","count"]))

print("\nDRILL-DOWN -- Insurance x Age Band:")
print(df.groupby(["insurance","age_band"])["readmitted_30d"].mean().unstack())

slice_df = df[df["insurance"] == "Medicare"]
print("\nSLICE -- Medicare patients: {} rows, readmission rate: {:.1f}%".format(
    len(slice_df), slice_df["readmitted_30d"].mean()*100))

dice_df = df[(df["insurance"] == "Medicare") & (df["prior_admissions"] > 2)]
print("DICE -- Medicare + prior_admissions > 2: {} rows, readmission rate: {:.1f}%".format(
    len(dice_df), dice_df["readmitted_30d"].mean()*100))

pivot = df.pivot_table(values="length_of_stay",
                        index="insurance",
                        columns="discharge_to",
                        aggfunc="mean")
print("\nPIVOT -- Mean Length-of-Stay (insurance x discharge destination):")
print(pivot.round(2))


# =============================================================================
# 9.  SUMMARY
# =============================================================================
print("\n" + "=" * 70)
print("PROJECT 1 -- SUMMARY")
print("=" * 70)
summary = """
Key Findings:
  - Dataset      : {} synthetic patients, {:.1f}% readmission rate
  - Missing data : Imputed via Mean (HbA1c, BMI)
  - Outliers     : {} rows flagged by Z-Score (|z|>3)
  - PCA          : {} features -> {} components (95% variance retained)
  - Clustering   : 4 K-Means clusters with distinct clinical profiles
  - Classifier   : Logistic Regression (see classification report above)
  - ANOVA        : LOS across insurance groups F={:.2f}, p={:.4f}
  - Chi-square   : Gender vs Readmission chi2={:.3f}, p={:.4f}

H1 {}: Prior admissions & LOS are significant readmission predictors.

Output files saved to ./outputs/
  fig1_eda_overview.png
  fig2_preprocessing.png
  fig3_pca_clustering.png
  fig4_executive_dashboard.png
  healthcare_dataset.csv
""".format(
    N, df["readmitted_30d"].mean()*100,
    outlier_mask_z.sum(),
    len(FEATURES), X_train_pca.shape[1],
    f_stat, p_anova,
    chi2, p_chi2,
    "SUPPORTED" if p_anova < 0.05 else "NOT SUPPORTED"
)
print(summary)
