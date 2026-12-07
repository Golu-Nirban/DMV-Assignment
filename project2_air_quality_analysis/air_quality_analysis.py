# -*- coding: utf-8 -*-
"""
=============================================================================
PROJECT 2: Air Quality & Climate Data Analytics
=============================================================================
Topic        : Environmental Data Analytics - Urban Air Pollution Patterns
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
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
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
print("PROJECT 2 - AIR QUALITY & CLIMATE DATA ANALYTICS")
print("Random seed (Roll No.): {}".format(ROLL_NO))
print("=" * 70)


# =============================================================================
# 1.  PROBLEM FORMULATION & HYPOTHESIS
# =============================================================================
print("\n[STEP 1] PROBLEM FORMULATION")
print("-" * 50)
print("""
Problem Statement:
  Urban air pollution is a critical public health issue. This study analyses
  hourly air quality sensor readings (PM2.5, NO2, CO, O3, temperature,
  humidity) across four city zones over one year to:
    (a) identify temporal and spatial pollution patterns,
    (b) build a predictive model for PM2.5 levels, and
    (c) segment sensor stations by pollution behaviour.

Hypothesis:
  H0 : Temperature, humidity, and traffic-proxy indicators have NO
       significant effect on PM2.5 concentration.
  H1 : PM2.5 is significantly correlated with NO2, CO, temperature, and
       humidity, and varies significantly across city zones and seasons.

Universe / Sample Specification:
  - Universe  : All hourly readings from air quality monitoring stations
                in a mid-sized Indian city for calendar year 2023.
  - Sample    : 3650 synthetic hourly records (~1 reading per 2.4 hours)
                across 4 zones, seeded with np.random.seed(ROLL_NO).
""")


# =============================================================================
# 2.  SYNTHETIC DATASET GENERATION
# =============================================================================
print("\n[STEP 2] SYNTHETIC DATASET GENERATION")
print("-" * 50)

N = 3650
dates = pd.date_range("2023-01-01", periods=N, freq="2.4h")

zone         = np.random.choice(["Industrial","Residential","Commercial","Green"], N,
                                 p=[0.30, 0.35, 0.25, 0.10])
season_map   = {1:"Winter",2:"Winter",3:"Spring",4:"Spring",5:"Spring",
                6:"Summer",7:"Summer",8:"Summer",9:"Monsoon",10:"Monsoon",
                11:"Winter",12:"Winter"}
season       = [season_map[d.month] for d in dates]
hour         = dates.hour.values

# Temperature: seasonal + diurnal signal
temp_base    = {"Winter":15, "Spring":25, "Summer":38, "Monsoon":28}
temperature  = np.array([temp_base[s] for s in season]) \
               + 5 * np.sin(2 * np.pi * hour / 24) \
               + np.random.normal(0, 2, N)

humidity     = 40 + 20 * np.sin(2 * np.pi * (dates.month.values - 7) / 12) \
               + np.random.normal(0, 5, N)
humidity     = np.clip(humidity, 10, 95)

wind_speed   = np.random.gamma(2, 1.5, N).clip(0, 15)

# NO2: higher in Industrial zone & peak traffic hours (8am, 6pm)
no2_base     = {"Industrial":80, "Residential":40, "Commercial":60, "Green":20}
traffic_hr   = np.where((hour >= 7) & (hour <= 9), 1.4,
               np.where((hour >= 17) & (hour <= 19), 1.3, 1.0))
no2          = (np.array([no2_base[z] for z in zone]) * traffic_hr
                + np.random.normal(0, 10, N)).clip(5, 300)

co           = 0.5 + 0.008 * no2 + np.random.normal(0, 0.2, N)
o3           = 60 + 0.3 * temperature - 0.2 * no2 + np.random.normal(0, 8, N)
o3           = o3.clip(5, 180)

# PM2.5: depends on NO2, CO, humidity, wind (inverse)
pm25         = (20
                + 0.30 * no2
                + 15   * co
                - 1.5  * wind_speed
                + 0.3  * humidity
                + np.random.normal(0, 8, N)).clip(5, 500)

# AQI category based on PM2.5 (simplified NAAQS standard)
def aqi_cat(pm):
    if pm <= 30:    return "Good"
    elif pm <= 60:  return "Satisfactory"
    elif pm <= 90:  return "Moderate"
    elif pm <= 120: return "Poor"
    else:           return "Very Poor"

aqi_category = [aqi_cat(p) for p in pm25]

# Introduce missing values (~4%)
no2[np.random.choice(N, int(N * 0.04), replace=False)]  = np.nan
o3[np.random.choice(N, int(N * 0.04),  replace=False)]  = np.nan

df = pd.DataFrame({
    "datetime":    dates,
    "zone":        zone,
    "season":      season,
    "hour":        hour,
    "temperature": temperature.round(1),
    "humidity":    humidity.round(1),
    "wind_speed":  wind_speed.round(2),
    "no2":         no2.round(1),
    "co":          co.round(3),
    "o3":          o3.round(1),
    "pm25":        pm25.round(1),
    "aqi_category": aqi_category
})

df.to_csv(os.path.join(OUTPUT_DIR, "air_quality_dataset.csv"), index=False)
print("Dataset shape : {}".format(df.shape))
print("Date range    : {} -> {}".format(df.datetime.min(), df.datetime.max()))
print("Mean PM2.5    : {:.1f} ug/m3".format(df.pm25.mean()))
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
print(df[["temperature","humidity","wind_speed","no2","co","o3","pm25"]].describe())

print("\nMissing values per column:")
print(df.isnull().sum())

# Pearson correlation
num_cols = ["temperature","humidity","wind_speed","no2","co","o3","pm25"]
corr = df[num_cols].corr()
print("\nPearson Correlation Matrix:")
print(corr.round(3))

# One-Way ANOVA: PM2.5 across zones
groups_zone = [df.loc[df.zone == z, "pm25"].dropna().values for z in df.zone.unique()]
f_zone, p_zone = stats.f_oneway(*groups_zone)
print("\nOne-Way ANOVA (PM2.5 across zones): F={:.3f}, p={:.6f}".format(f_zone, p_zone))

# One-Way ANOVA: PM2.5 across seasons
groups_season = [df.loc[df.season == s, "pm25"].dropna().values for s in df.season.unique()]
f_season, p_season = stats.f_oneway(*groups_season)
print("One-Way ANOVA (PM2.5 across seasons): F={:.3f}, p={:.6f}".format(f_season, p_season))

# Chi-square test: AQI category vs Zone
ct = pd.crosstab(df["aqi_category"], df["zone"])
chi2, p_chi2, dof, exp = stats.chi2_contingency(ct)
print("Chi-square test (AQI category vs Zone): chi2={:.3f}, p={:.6f}".format(chi2, p_chi2))

# Pearson r: NO2 vs PM2.5 (drop NaN rows)
valid = df[["no2","pm25"]].dropna()
r_no2, p_no2 = stats.pearsonr(valid["no2"], valid["pm25"])
print("Pearson r (NO2 vs PM2.5): r={:.3f}, p={:.6f}".format(r_no2, p_no2))


# =============================================================================
# 4.  DATA PREPROCESSING & LEAKAGE-FREE PIPELINE
# =============================================================================
print("\n[STEP 4] DATA PREPROCESSING")
print("-" * 50)

# 4a. Mean imputation
imputer_mean = SimpleImputer(strategy="mean")
df[["no2","o3"]] = imputer_mean.fit_transform(df[["no2","o3"]])
print("Missing values after imputation:", df.isnull().sum().sum())

# 4b. Z-Score outlier detection
z_cols = ["temperature","humidity","wind_speed","no2","co","o3","pm25"]
z_scores = np.abs(stats.zscore(df[z_cols]))
outlier_mask_z = (z_scores > 3).any(axis=1)
print("Z-Score outliers (|z|>3): {} rows".format(outlier_mask_z.sum()))

# 4c. Tukey IQR fence
def tukey_outliers(series):
    Q1, Q3 = series.quantile(0.25), series.quantile(0.75)
    IQR = Q3 - Q1
    return ((series < Q1 - 1.5*IQR) | (series > Q3 + 1.5*IQR)).sum()

print("\nTukey IQR outlier counts:")
for c in z_cols:
    print("  {}: {}".format(c, tukey_outliers(df[c])))

# 4d. Noise smoothing - bin PM2.5 into AQI numeric tiers
df["pm25_bin"] = pd.cut(df["pm25"],
                         bins=[0, 30, 60, 90, 120, 600],
                         labels=[1, 2, 3, 4, 5])
print("\nPM2.5 bin distribution:")
print(df["pm25_bin"].value_counts().sort_index())

# 4e. Encode categoricals
zone_dummies    = pd.get_dummies(df["zone"],    prefix="zone",    drop_first=True)
season_dummies  = pd.get_dummies(df["season"],  prefix="season",  drop_first=True)
df = pd.concat([df, zone_dummies, season_dummies], axis=1)

# 4f. Redundancy test (Pearson r CO vs NO2)
r_co_no2, p_co_no2 = stats.pearsonr(df["co"], df["no2"])
decision = "REDUNDANT - consider removing CO" if abs(r_co_no2) > 0.85 else "Keep both"
print("\nPearson r (CO vs NO2): r={:.3f}, p={:.6f} -> {}".format(
    r_co_no2, p_co_no2, decision))

# 4g. Feature matrix & leakage-free split
feature_base  = ["temperature","humidity","wind_speed","no2","o3","hour"]
feature_dums  = list(zone_dummies.columns) + list(season_dummies.columns)
FEATURES      = feature_base + feature_dums
TARGET        = "pm25"

X = df[FEATURES].values
y = df[TARGET].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=ROLL_NO)
print("\nTrain set: {}, Test set: {}".format(X_train.shape, X_test.shape))


# =============================================================================
# 5.  DATA REDUCTION & TRANSFORMATION
# =============================================================================
print("\n[STEP 5] DATA REDUCTION & TRANSFORMATION")
print("-" * 50)

scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc  = scaler.transform(X_test)

# 5a. PCA (Dimensionality Reduction)
pca = PCA(n_components=0.95, random_state=ROLL_NO)
X_train_pca = pca.fit_transform(X_train_sc)
X_test_pca  = pca.transform(X_test_sc)
print("PCA: {} features -> {} components (retaining 95% variance)".format(
    X_train_sc.shape[1], X_train_pca.shape[1]))
print("Explained variance ratio:", np.round(pca.explained_variance_ratio_, 3))

# 5b. Stratified sampling by zone
strat_frames = []
for grp_val in df["zone"].unique():
    grp = df[df["zone"] == grp_val]
    strat_frames.append(grp.sample(frac=0.10, random_state=ROLL_NO))
strat_sample = pd.concat(strat_frames).reset_index(drop=True)
print("\nStratified sample (10%): {} rows".format(len(strat_sample)))
print("Zone balance:", strat_sample["zone"].value_counts().to_dict())

# 5c. K-Means Clustering of monitoring stations
X_cluster = scaler.transform(df[FEATURES].values)
kmeans = KMeans(n_clusters=4, random_state=ROLL_NO, n_init=10)
df["cluster"] = kmeans.fit_predict(X_cluster)
print("\nK-Means cluster sizes:")
print(df["cluster"].value_counts().sort_index())

# 5d. Supervised Discretisation (PM2.5 to 5 levels -- already done in 4d)

# 5e. Outlier-robust normalisation for wind_speed
rob_scaler = RobustScaler()
df["wind_speed_robust"] = rob_scaler.fit_transform(df[["wind_speed"]])
print("\nRobust-normalised wind_speed: mean={:.3f}, std={:.3f}".format(
    df["wind_speed_robust"].mean(), df["wind_speed_robust"].std()))

# 5f. Parametric Regression (Linear)
lr_simple = LinearRegression()
lr_simple.fit(X_train_sc, y_train)
y_pred_lr = lr_simple.predict(X_test_sc)
print("\nLinear Regression R2: {:.3f}, RMSE: {:.2f}".format(
    r2_score(y_test, y_pred_lr),
    np.sqrt(mean_squared_error(y_test, y_pred_lr))))


# =============================================================================
# 6.  RIDGE REGRESSION PIPELINE
# =============================================================================
print("\n[STEP 6] RIDGE REGRESSION PIPELINE")
print("-" * 50)

pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("ridge",  Ridge(alpha=1.0))
])
pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2   = r2_score(y_test, y_pred)
print("Ridge Regression -- R2: {:.4f}, RMSE: {:.2f} ug/m3".format(r2, rmse))

coef_df = pd.DataFrame({
    "feature": FEATURES,
    "coefficient": pipe.named_steps["ridge"].coef_
}).sort_values("coefficient", key=abs, ascending=False)
print("\nTop 8 feature coefficients:")
print(coef_df.head(8).to_string(index=False))


# =============================================================================
# 7.  VISUALIZATIONS  (multi-panel dashboard)
# =============================================================================
print("\n[STEP 7] GENERATING VISUALIZATIONS ...")

sns.set_theme(style="whitegrid", palette="Set2")

# -- Figure 1: EDA Overview ----------------------------------------------------
fig1, axes = plt.subplots(2, 3, figsize=(16, 10))
fig1.suptitle("Figure 1 - EDA Overview: Urban Air Quality Dataset",
              fontsize=14, fontweight="bold", y=1.01)

# 1a. PM2.5 histogram
axes[0,0].hist(df["pm25"], bins=40, color="#4C72B0", edgecolor="white")
axes[0,0].set_title("PM2.5 Distribution (Histogram)")
axes[0,0].set_xlabel("PM2.5 (ug/m3)"); axes[0,0].set_ylabel("Count")
axes[0,0].axvline(df["pm25"].mean(), color="red", linestyle="--",
                  label="Mean={:.1f}".format(df["pm25"].mean()))
axes[0,0].legend()

# 1b. NO2 ECDF
sorted_no2 = np.sort(df["no2"].dropna())
ecdf_y = np.arange(1, len(sorted_no2)+1) / len(sorted_no2)
axes[0,1].plot(sorted_no2, ecdf_y, color="#DD8452", linewidth=2)
axes[0,1].set_title("NO2 ECDF")
axes[0,1].set_xlabel("NO2 (ug/m3)"); axes[0,1].set_ylabel("Cumulative Probability")
axes[0,1].axhline(0.5, color="grey", linestyle=":", label="Median")
axes[0,1].legend()

# 1c. PM2.5 Box plot by zone
zone_data = [df.loc[df.zone==z, "pm25"].values
             for z in ["Industrial","Residential","Commercial","Green"]]
bp = axes[0,2].boxplot(zone_data, patch_artist=True,
                       medianprops=dict(color="black", linewidth=2))
axes[0,2].set_xticklabels(["Indust.","Resid.","Comm.","Green"])
colors_bp = sns.color_palette("Set2", 4)
for patch, color in zip(bp["boxes"], colors_bp):
    patch.set_facecolor(color)
axes[0,2].set_title("PM2.5 Box Plot by Zone")
axes[0,2].set_ylabel("PM2.5 (ug/m3)")

# 1d. Temperature violin by season
season_order = ["Winter","Spring","Summer","Monsoon"]
season_data  = [df.loc[df.season==s, "temperature"].values for s in season_order]
parts = axes[1,0].violinplot(season_data, showmedians=True)
for pc in parts["bodies"]:
    pc.set_facecolor("#55A868"); pc.set_alpha(0.7)
axes[1,0].set_xticks(range(1,5)); axes[1,0].set_xticklabels(season_order)
axes[1,0].set_title("Temperature by Season (Violin)")
axes[1,0].set_ylabel("Temperature (deg C)")

# 1e. Correlation heatmap
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, ax=axes[1,1], annot=True, fmt=".2f", cmap="coolwarm",
            mask=mask, linewidths=0.5, annot_kws={"size":8})
axes[1,1].set_title("Pearson Correlation Heatmap")
axes[1,1].tick_params(axis="x", rotation=45)

# 1f. AQI category counts
aqi_order = ["Good","Satisfactory","Moderate","Poor","Very Poor"]
aqi_colors = ["#2ECC71","#F1C40F","#E67E22","#E74C3C","#8E44AD"]
aqi_counts = df["aqi_category"].value_counts().reindex(aqi_order, fill_value=0)
axes[1,2].bar(aqi_counts.index, aqi_counts.values, color=aqi_colors, edgecolor="white")
axes[1,2].set_title("AQI Category Distribution")
axes[1,2].set_xlabel("AQI Category"); axes[1,2].set_ylabel("Count")
axes[1,2].tick_params(axis="x", rotation=20)

plt.tight_layout()
fig1.savefig(os.path.join(OUTPUT_DIR, "fig1_eda_overview.png"), dpi=150, bbox_inches="tight")
plt.close(fig1)
print("  Saved fig1_eda_overview.png")


# -- Figure 2: Preprocessing & Outliers ----------------------------------------
fig2, axes = plt.subplots(1, 3, figsize=(16, 5))
fig2.suptitle("Figure 2 - Preprocessing & Outlier Analysis", fontsize=14, fontweight="bold")

# 2a. Z-score scatter
c_outlier = np.where(outlier_mask_z, "#C44E52", "#4C72B0")
axes[0].scatter(df["temperature"], df["pm25"], c=c_outlier, alpha=0.3, s=12)
axes[0].set_title("Z-Score Outlier Detection (red = |z|>3)")
axes[0].set_xlabel("Temperature (deg C)"); axes[0].set_ylabel("PM2.5 (ug/m3)")

# 2b. Box plots
bpd = [df[c].dropna() for c in z_cols]
bp2 = axes[1].boxplot(bpd, patch_artist=True,
                      medianprops=dict(color="black", linewidth=2))
for patch, color in zip(bp2["boxes"], sns.color_palette("Set2", len(z_cols))):
    patch.set_facecolor(color)
axes[1].set_xticklabels([c[:6] for c in z_cols], rotation=45, ha="right", fontsize=8)
axes[1].set_title("Box Plots (Tukey IQR Fences)")

# 2c. PM2.5 bins
bin_counts = df["pm25_bin"].value_counts().sort_index()
bin_labels = ["Good\n(<=30)","Satisfac.\n(31-60)","Moderate\n(61-90)",
              "Poor\n(91-120)","V.Poor\n(>120)"]
axes[2].bar(bin_labels, bin_counts.values,
            color=["#2ECC71","#F1C40F","#E67E22","#E74C3C","#8E44AD"],
            edgecolor="white")
axes[2].set_title("PM2.5 Noise Smoothing via Binning")
axes[2].set_ylabel("Count")

plt.tight_layout()
fig2.savefig(os.path.join(OUTPUT_DIR, "fig2_preprocessing.png"), dpi=150, bbox_inches="tight")
plt.close(fig2)
print("  Saved fig2_preprocessing.png")


# -- Figure 3: PCA & Clustering ------------------------------------------------
fig3, axes = plt.subplots(1, 3, figsize=(16, 5))
fig3.suptitle("Figure 3 - PCA Dimensionality Reduction & K-Means Clustering",
              fontsize=14, fontweight="bold")

# 3a. Scree plot
pca_full = PCA(random_state=ROLL_NO)
pca_full.fit(scaler.transform(df[FEATURES].values))
cum_var = np.cumsum(pca_full.explained_variance_ratio_)
n_comp  = int(np.searchsorted(cum_var, 0.95)) + 1
axes[0].bar(range(1, len(cum_var)+1), pca_full.explained_variance_ratio_,
            alpha=0.6, color="#4C72B0", label="Individual")
axes[0].plot(range(1, len(cum_var)+1), cum_var, "o-", color="#C44E52", label="Cumulative")
axes[0].axhline(0.95, color="grey", linestyle="--", label="95% threshold")
axes[0].axvline(n_comp, color="green", linestyle=":", label="n={}".format(n_comp))
axes[0].set_title("PCA Scree Plot")
axes[0].set_xlabel("Component"); axes[0].set_ylabel("Variance Explained")
axes[0].legend(fontsize=7)

# 3b. PCA biplot (PC1 vs PC2)
X_all_pca2 = PCA(n_components=2, random_state=ROLL_NO).fit_transform(
    scaler.transform(df[FEATURES].values))
zone_palette = {"Industrial":"#E74C3C","Residential":"#3498DB",
                "Commercial":"#F39C12","Green":"#2ECC71"}
for z, color in zone_palette.items():
    mask_z = df["zone"] == z
    axes[1].scatter(X_all_pca2[mask_z,0], X_all_pca2[mask_z,1],
                    c=color, alpha=0.3, s=10, label=z)
axes[1].set_title("PCA Scatter (PC1 vs PC2)\nColoured by Zone")
axes[1].set_xlabel("PC1"); axes[1].set_ylabel("PC2")
axes[1].legend(markerscale=2, fontsize=7)

# 3c. K-Means clusters
cluster_pal = sns.color_palette("tab10", 4)
for k in range(4):
    mk = df["cluster"] == k
    axes[2].scatter(X_all_pca2[mk,0], X_all_pca2[mk,1],
                    c=[cluster_pal[k]], alpha=0.35, s=10, label="C{}".format(k))
axes[2].set_title("K-Means (k=4) on PCA Space")
axes[2].set_xlabel("PC1"); axes[2].set_ylabel("PC2")
axes[2].legend(markerscale=2, fontsize=7)

plt.tight_layout()
fig3.savefig(os.path.join(OUTPUT_DIR, "fig3_pca_clustering.png"), dpi=150, bbox_inches="tight")
plt.close(fig3)
print("  Saved fig3_pca_clustering.png")


# -- Figure 4: Regression & Stratification ------------------------------------
fig4, axes = plt.subplots(1, 3, figsize=(16, 5))
fig4.suptitle("Figure 4 - Regression Analysis & Stratification",
              fontsize=14, fontweight="bold")

# 4a. Actual vs Predicted PM2.5
axes[0].scatter(y_test, y_pred, alpha=0.4, s=15, color="#4C72B0")
lims = [min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())]
axes[0].plot(lims, lims, "r--", linewidth=1.5, label="Perfect fit")
axes[0].set_title("Actual vs Predicted PM2.5\nR2={:.3f}, RMSE={:.2f}".format(r2, rmse))
axes[0].set_xlabel("Actual PM2.5"); axes[0].set_ylabel("Predicted PM2.5")
axes[0].legend()

# 4b. Residuals distribution
residuals = y_test - y_pred
axes[1].hist(residuals, bins=35, color="#55A868", edgecolor="white")
axes[1].axvline(0, color="red", linestyle="--")
axes[1].set_title("Residuals Distribution")
axes[1].set_xlabel("Residual (ug/m3)"); axes[1].set_ylabel("Count")

# 4c. Mean PM2.5 by zone & season (stratification)
strat = df.groupby(["zone","season"])["pm25"].mean().unstack()
strat_ordered = strat[["Winter","Spring","Summer","Monsoon"]]
strat_ordered.plot(kind="bar", ax=axes[2], colormap="coolwarm",
                   edgecolor="white", width=0.7)
axes[2].set_title("Mean PM2.5 by Zone & Season\n(Stratification)")
axes[2].set_xlabel("Zone"); axes[2].set_ylabel("Mean PM2.5 (ug/m3)")
axes[2].tick_params(axis="x", rotation=20)
axes[2].legend(fontsize=7)

plt.tight_layout()
fig4.savefig(os.path.join(OUTPUT_DIR, "fig4_regression_stratification.png"),
             dpi=150, bbox_inches="tight")
plt.close(fig4)
print("  Saved fig4_regression_stratification.png")


# -- Figure 5: Executive Analytics Dashboard (Tufte-inspired) ------------------
fig5 = plt.figure(figsize=(20, 13))
fig5.patch.set_facecolor("#F8F9FA")
gs = gridspec.GridSpec(3, 4, figure=fig5, hspace=0.45, wspace=0.35)

fig5.suptitle(
    "Executive Analytics Dashboard - Urban Air Quality\n"
    "Environmental Data Analytics Project | DMV Course",
    fontsize=16, fontweight="bold", y=1.01, color="#1A252F")

# KPI tiles
ax_kpi = fig5.add_subplot(gs[0, :])
ax_kpi.axis("off")
kpis = [
    ("Total Records",    "{:,}".format(N)),
    ("Mean PM2.5",       "{:.1f} ug/m3".format(df["pm25"].mean())),
    ("Mean NO2",         "{:.1f} ug/m3".format(df["no2"].mean())),
    ("Mean Temperature", "{:.1f} deg C".format(df["temperature"].mean())),
    ("Features -> PCA",  "{} -> {}".format(len(FEATURES), X_train_pca.shape[1])),
    ("Regression R2",    "{:.3f}".format(r2)),
]
kpi_colors = ["#2980B9","#27AE60","#E67E22","#8E44AD","#2980B9","#27AE60"]
for i, ((label, val), col) in enumerate(zip(kpis, kpi_colors)):
    x = 0.02 + i * 0.163
    ax_kpi.add_patch(plt.Rectangle((x, 0.1), 0.14, 0.8,
                                    transform=ax_kpi.transAxes,
                                    facecolor=col, alpha=0.85,
                                    clip_on=False, zorder=2))
    ax_kpi.text(x+0.07, 0.72, val, transform=ax_kpi.transAxes,
                ha="center", va="center", fontsize=13, fontweight="bold",
                color="white", zorder=3)
    ax_kpi.text(x+0.07, 0.30, label, transform=ax_kpi.transAxes,
                ha="center", va="center", fontsize=8, color="#ECF0F1", zorder=3)
ax_kpi.set_title("Key Performance Indicators", fontsize=11, loc="left",
                  color="#1A252F", pad=6)

# Panel B: Mean hourly PM2.5 (time series pattern)
ax_b = fig5.add_subplot(gs[1, :2])
hourly_pm25 = df.groupby("hour")["pm25"].mean()
ax_b.plot(hourly_pm25.index, hourly_pm25.values, "o-", color="#E74C3C",
          linewidth=2, markersize=5)
ax_b.fill_between(hourly_pm25.index, hourly_pm25.values, alpha=0.2, color="#E74C3C")
ax_b.set_title("B. Mean PM2.5 by Hour of Day", fontsize=10)
ax_b.set_xlabel("Hour", fontsize=9); ax_b.set_ylabel("PM2.5 (ug/m3)", fontsize=9)
ax_b.set_xticks(range(0, 24, 2))
ax_b.spines["top"].set_visible(False); ax_b.spines["right"].set_visible(False)

# Panel C: AQI pie chart
ax_c = fig5.add_subplot(gs[1, 2])
aqi_vals = df["aqi_category"].value_counts().reindex(aqi_order, fill_value=0)
wedge_colors = ["#2ECC71","#F1C40F","#E67E22","#E74C3C","#8E44AD"]
ax_c.pie(aqi_vals.values, labels=aqi_order, colors=wedge_colors,
         autopct="%1.1f%%", startangle=90, textprops={"fontsize":7})
ax_c.set_title("C. AQI Category Distribution", fontsize=10)

# Panel D: NO2 by zone (bar)
ax_d = fig5.add_subplot(gs[1, 3])
no2_zone = df.groupby("zone")["no2"].mean().sort_values()
ax_d.barh(no2_zone.index, no2_zone.values, color="#3498DB", edgecolor="white")
ax_d.set_title("D. Mean NO2 by Zone", fontsize=10)
ax_d.set_xlabel("Mean NO2 (ug/m3)", fontsize=9)
ax_d.tick_params(labelsize=8)
ax_d.spines["top"].set_visible(False); ax_d.spines["right"].set_visible(False)

# Panel E: Correlation bar (PM2.5 predictors)
ax_e = fig5.add_subplot(gs[2, 0])
corr_pm25 = df[num_cols].corr()["pm25"].drop("pm25").sort_values()
bar_colors = ["#C44E52" if v > 0 else "#4C72B0" for v in corr_pm25.values]
ax_e.barh(corr_pm25.index, corr_pm25.values, color=bar_colors, edgecolor="white")
ax_e.axvline(0, color="black", linewidth=0.8)
ax_e.set_title("E. Feature Correlation\nwith PM2.5", fontsize=10)
ax_e.set_xlabel("Pearson r", fontsize=9)
ax_e.tick_params(labelsize=8)
ax_e.spines["top"].set_visible(False); ax_e.spines["right"].set_visible(False)

# Panel F: Scatter PM2.5 vs NO2 with regression line
ax_f = fig5.add_subplot(gs[2, 1])
ax_f.scatter(df["no2"], df["pm25"], alpha=0.2, s=8, color="#9B59B6")
m, b = np.polyfit(df["no2"], df["pm25"], 1)
x_line = np.linspace(df["no2"].min(), df["no2"].max(), 100)
ax_f.plot(x_line, m*x_line+b, "r-", linewidth=2,
          label="y={:.2f}x+{:.1f}".format(m, b))
ax_f.set_title("F. PM2.5 vs NO2 (Regression)", fontsize=10)
ax_f.set_xlabel("NO2 (ug/m3)", fontsize=9); ax_f.set_ylabel("PM2.5 (ug/m3)", fontsize=9)
ax_f.legend(fontsize=7)
ax_f.spines["top"].set_visible(False); ax_f.spines["right"].set_visible(False)

# Panel G: Cluster profile
ax_g = fig5.add_subplot(gs[2, 2])
cluster_prof = df.groupby("cluster")[["pm25","no2","temperature","humidity"]].mean()
cluster_prof.plot(kind="bar", ax=ax_g, colormap="Set1", edgecolor="white", width=0.7)
ax_g.set_title("G. K-Means Cluster Profiles", fontsize=10)
ax_g.set_xlabel("Cluster", fontsize=9); ax_g.set_ylabel("Mean Value", fontsize=9)
ax_g.tick_params(axis="x", rotation=0, labelsize=8)
ax_g.legend(fontsize=6, ncol=2)
ax_g.spines["top"].set_visible(False); ax_g.spines["right"].set_visible(False)

# Panel H: Ridge regression feature importance
ax_h = fig5.add_subplot(gs[2, 3])
top_coef = coef_df.head(8)
bar_c = ["#C44E52" if v > 0 else "#4C72B0" for v in top_coef["coefficient"]]
ax_h.barh(top_coef["feature"], top_coef["coefficient"], color=bar_c, edgecolor="white")
ax_h.axvline(0, color="black", linewidth=0.8)
ax_h.set_title("H. Ridge Regression\nTop Feature Coefficients", fontsize=10)
ax_h.set_xlabel("Coefficient", fontsize=9)
ax_h.tick_params(labelsize=7)
ax_h.spines["top"].set_visible(False); ax_h.spines["right"].set_visible(False)

fig5.savefig(os.path.join(OUTPUT_DIR, "fig5_executive_dashboard.png"),
             dpi=150, bbox_inches="tight")
plt.close(fig5)
print("  Saved fig5_executive_dashboard.png")


# =============================================================================
# 8.  OLAP DATA CUBE OPERATIONS
# =============================================================================
print("\n[STEP 8] OLAP DATA CUBE OPERATIONS")
print("-" * 50)

print("ROLL-UP -- Mean PM2.5 by Season:")
print(df.groupby("season")["pm25"].agg(["mean","min","max","count"]).round(2))

print("\nDRILL-DOWN -- Season x Zone (Mean PM2.5):")
print(df.groupby(["season","zone"])["pm25"].mean().unstack().round(2))

slice_df = df[df["zone"] == "Industrial"]
print("\nSLICE -- Industrial zone: {} rows, mean PM2.5: {:.1f} ug/m3".format(
    len(slice_df), slice_df["pm25"].mean()))

dice_df = df[(df["zone"] == "Industrial") & (df["season"] == "Summer")]
print("DICE -- Industrial + Summer: {} rows, mean PM2.5: {:.1f} ug/m3".format(
    len(dice_df), dice_df["pm25"].mean()))

pivot = df.pivot_table(values="pm25", index="zone",
                        columns="season", aggfunc="mean")
print("\nPIVOT -- Mean PM2.5 (Zone x Season):")
print(pivot.round(2))


# =============================================================================
# 9.  SUMMARY
# =============================================================================
print("\n" + "=" * 70)
print("PROJECT 2 -- SUMMARY")
print("=" * 70)
summary = """
Key Findings:
  - Dataset       : {} synthetic hourly records across 4 city zones
  - Mean PM2.5    : {:.1f} ug/m3
  - Missing data  : Imputed via Mean (NO2, O3)
  - Outliers      : {} rows flagged by Z-Score (|z|>3)
  - PCA           : {} features -> {} components (95% variance retained)
  - Clustering    : 4 K-Means clusters with distinct pollution profiles
  - Regression    : Ridge -- R2={:.3f}, RMSE={:.2f} ug/m3
  - ANOVA (zone)  : F={:.2f}, p={:.6f}
  - ANOVA (season): F={:.2f}, p={:.6f}
  - Chi-square    : AQI vs Zone chi2={:.3f}, p={:.6f}
  - Pearson r     : NO2 vs PM2.5 = {:.3f} (p={:.6f})

H1 {}: PM2.5 varies significantly across zones and seasons.
  NO2 and CO are strong positive predictors.

Output files saved to ./outputs/
  fig1_eda_overview.png
  fig2_preprocessing.png
  fig3_pca_clustering.png
  fig4_regression_stratification.png
  fig5_executive_dashboard.png
  air_quality_dataset.csv
""".format(
    N, df["pm25"].mean(),
    outlier_mask_z.sum(),
    len(FEATURES), X_train_pca.shape[1],
    r2, rmse,
    f_zone, p_zone,
    f_season, p_season,
    chi2, p_chi2,
    r_no2, p_no2,
    "SUPPORTED" if p_zone < 0.05 and p_season < 0.05 else "PARTIALLY SUPPORTED"
)
print(summary)
