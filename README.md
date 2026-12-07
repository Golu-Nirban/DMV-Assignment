# Data Mining & Visualization — Mandatory Assignment

**Student Name :** [Your Name]  
**Roll Number   :** 12413047  
**Course        :** Data Mining & Visualization (DMV)  
**Faculty       :** Dr. Mukesh Mann  

---

## Repository Structure

```
DMV-Assignment/
├── project1_healthcare_readmission/
│   ├── healthcare_readmission.py       # Main Python script
│   └── outputs/
│       ├── healthcare_dataset.csv      # Synthetic dataset (seed=12413047)
│       ├── fig1_eda_overview.png       # EDA: histograms, ECDF, violin, heatmap
│       ├── fig2_preprocessing.png      # Outlier detection, binning
│       ├── fig3_pca_clustering.png     # PCA scree + scatter, K-Means clusters
│       └── fig4_executive_dashboard.png# Multi-panel Tufte-style dashboard
│
├── project2_air_quality_analysis/
│   ├── air_quality_analysis.py         # Main Python script
│   └── outputs/
│       ├── air_quality_dataset.csv     # Synthetic dataset (seed=12413047)
│       ├── fig1_eda_overview.png       # EDA: histograms, ECDF, violin, heatmap
│       ├── fig2_preprocessing.png      # Outlier detection, binning
│       ├── fig3_pca_clustering.png     # PCA scree + scatter, K-Means clusters
│       ├── fig4_regression_stratification.png  # Regression & stratification
│       └── fig5_executive_dashboard.png        # Multi-panel Tufte-style dashboard
│
└── README.md
```

---

## Project 1 — Healthcare Patient Readmission Analysis

### Topic
Predicting 30-day hospital readmission using patient demographics, clinical
measurements, and admission history.

### Dataset
- 2000 synthetic patient records generated with `np.random.seed(12413047)`
- Features: age, gender, length of stay, diagnoses, medications, prior
  admissions, HbA1c, BMI, insurance type, discharge destination
- Target: 30-day readmission (binary)

### Techniques Applied
| Category | Technique |
|---|---|
| Data Exploration | Descriptive stats, Pearson r, Chi-square, One-Way ANOVA |
| Preprocessing | Mean imputation, Z-Score & Tukey IQR outlier detection, binning, label encoding |
| Dimensionality Reduction | PCA (95% variance threshold) |
| Numerosity Reduction | K-Means clustering (k=4), parametric regression |
| Supervised Discretisation | prior_admissions -> None/Low/Moderate/High |
| Classification | Leakage-free Logistic Regression pipeline (sklearn) |
| OLAP | Roll-Up, Drill-Down, Slice, Dice, Pivot |
| Visualization | Histogram, ECDF, Violin, Box, Heatmap, Executive Dashboard |

### Key Results
- Readmission rate: 17.3%
- PCA: 10 features -> 10 components (all features carry near-equal variance)
- Chi-square (gender vs readmission): chi2=5.355, p=0.021

---

## Project 2 — Air Quality & Climate Data Analytics

### Topic
Analysing urban air pollution patterns (PM2.5, NO2, CO, O3) across four city
zones over one year, with predictive modelling of PM2.5 concentration.

### Dataset
- 3650 synthetic hourly records generated with `np.random.seed(12413047)`
- Features: datetime, zone, season, hour, temperature, humidity, wind speed,
  NO2, CO, O3
- Target: PM2.5 concentration (continuous)

### Techniques Applied
| Category | Technique |
|---|---|
| Data Exploration | Descriptive stats, Pearson r, Chi-square, One-Way ANOVA x2 |
| Preprocessing | Mean imputation, Z-Score & Tukey IQR outlier detection, AQI binning, one-hot encoding |
| Dimensionality Reduction | PCA (95% variance threshold) |
| Numerosity Reduction | K-Means clustering (k=4), LinearRegression |
| Robust Normalisation | RobustScaler on wind_speed |
| Regression | Leakage-free Ridge Regression pipeline (sklearn) |
| OLAP | Roll-Up, Drill-Down, Slice, Dice, Pivot |
| Visualization | Histogram, ECDF, Violin, Box, Heatmap, Scatter, Time-series, Executive Dashboard |

### Key Results
- Mean PM2.5: 60.7 ug/m3
- Ridge Regression: R2=0.639, RMSE=8.72 ug/m3
- ANOVA (zone): F=726.88, p<0.0001 — zones differ significantly
- ANOVA (season): F=86.77, p<0.0001 — seasons differ significantly
- Pearson r (NO2 vs PM2.5): 0.727 — strong positive correlation
- **H1 SUPPORTED**: PM2.5 varies significantly across zones and seasons

---

## How to Run

```bash
# Install dependencies
pip install numpy pandas matplotlib seaborn scikit-learn scipy

# Project 1
cd project1_healthcare_readmission
python healthcare_readmission.py

# Project 2
cd project2_air_quality_analysis
python air_quality_analysis.py
```

All charts and datasets are saved to the `outputs/` folder inside each project.

---

## Dependencies
- Python 3.x
- numpy, pandas, matplotlib, seaborn, scikit-learn, scipy
