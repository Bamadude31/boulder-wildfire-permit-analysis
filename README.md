***

# Boulder County Residential Permits vs. Wildfire Risk Analysis 🚀

## Executive Summary

This capstone project investigates whether residential building permits issued in Boulder County, Colorado are disproportionately concentrated in high wildfire risk zones, with particular attention to changes before and after the 2022 Marshall Fire.

**Key Finding:** Using a chi-square test on 264 permits with known wildfire risk assignments, we found **no statistically significant difference** (χ² = 0.87, p = 0.648) in how permits are distributed across risk levels before vs. after the Marshall Fire. Permits issued post-Marshall (2022–2025) show risk distributions similar to pre-Marshall periods (2020–2021).

***

## Research Question

**Are residential building permits in Boulder County being issued in proportionally higher wildfire risk zones, and has this pattern changed after the 2022 Marshall Fire?**

### Context

The Marshall Fire (December 30, 2021 – January 7, 2022) was Colorado's most destructive wildfire on record, destroying over 1,000 structures in Boulder County and surrounding areas. This analysis explores whether the disaster prompted changes in permit distribution relative to wildfire risk.

***

## Data Sources

### 1. Residential Permits
- **Source:** Boulder County Building & Safety Department
- **Coverage:** 2020–2025
- **Records:** 1,026 residential permits initially; 948 successfully geocoded (92.4% success rate)
- **Fields:** Address, issue date, permit type, housing units, project cost
- **Link:** [Boulder County Permits Data](https://bouldercounty.gov/)

### 2. Wildfire Risk Layer
- **Source:** [Wildfire Risk to Communities](https://wildfirerisk.org/) (USFS Research Data Archive)
- **Metric:** Risk to Potential Structures (RPS)
- **Format:** GeoTIFF raster (30 m pixel resolution)
- **Coverage:** Entire Colorado, including Boulder County
- **Reference:** Methodology documented in [Wildfire Risk to Communities Methods](https://wildfirerisk.org/wp-content/uploads/2024/09/WildfireRiskToCommunities_V2_Methods_PopulatedAreas.pdf)

The **RPS metric** represents the expected net value change if each 30 m pixel contained a residential structure and a wildfire occurred, integrating burn probability, flame length, and structure exposure into a single risk score (0–13.2 nationally, scaled here to relative Low/Moderate/High classifications).

### 3. Historical Wildfire Data (Supplementary)
- **Source:** [Colorado State Forest Service](https://csfs.colostate.edu/)
- **Coverage:** Past fire perimeters, including Marshall Fire (2021–2022)
- **Use:** Contextual reference; permits are analyzed against current *modeled* risk (RPS), not past fire extent

***

## Methodology

### 1. Data Cleaning & Geocoding

**Permits:**
- Filtered to residential projects only (housing units, single-family, multi-family)
- Excluded commercial, solar, and non-construction permits
- Standardized addresses from Boulder County database
- Geocoded using Nominatim (OpenStreetMap) with Boulder County bounding box constraints
- **Success rate:** 948/1,026 (92.4%)
- **Final coordinate bounds:** 39.97°–40.15°N, 105.12°–105.30°W

**Quality checks:**
- Validated coordinates fall within Boulder County bounds (39.5°–40.5°N, -105.7° to -105.0°W)
- Removed outliers and invalid geocodes

### 2. Wildfire Risk Assignment

**Process:**
1. Downloaded RPS_CO.tif (Risk to Potential Structures raster) from Wildfire Risk to Communities
2. Reprojected permits from WGS84 (EPSG:4326) to match raster CRS (EPSG:5070)
3. Sampled RPS raster value at each permit location using `rasterio.sample_gen()`
4. Normalized valid RPS values (non-zero) to 1–7 scale
5. Classified into risk tiers using **percentile-based thresholds** among permits with known risk:
   - **Low:** ≤ 33rd percentile
   - **Moderate:** 33rd–67th percentile
   - **High:** > 67th percentile
6. Permits with RPS = 0 (NoData) classified as "Unknown"

**Result:**
- 264 permits with known risk (27.9% of geocoded permits)
- 684 permits in NoData areas (72.1%, typically urban Boulder city core with minimal wildland exposure)
- Balanced distribution among Low/Moderate/High: ~88–89 permits per category

### 3. Period Definitions

- **Pre-Marshall:** 2020–2021 (n = 95 known-risk permits)
- **Post-Marshall:** 2022–2025 (n = 169 known-risk permits)
- **Marshall Fire event:** December 30, 2021

### 4. Statistical Analysis

**Contingency Table:** Permits cross-tabulated by Period × Risk Level

| Period | Low | Moderate | High | Total |
|--------|-----|----------|------|-------|
| Pre-Marshall | 31 | 35 | 29 | 95 |
| Post-Marshall | 58 | 53 | 58 | 169 |

**Chi-Square Test:**
- Null hypothesis (H₀): Permit distribution is *independent* of risk level and period
- Alternative hypothesis (H₁): Permit distribution *depends on* risk level and/or period changed post-Marshall
- Test statistic: χ² = 0.8650
- P-value: 0.6489
- Degrees of freedom: 2
- Significance level: α = 0.05

**Decision:** **Fail to reject H₀**. With p = 0.649 >> 0.05, there is no statistically significant evidence that permit patterns shifted across risk zones after the Marshall Fire.

***

## Results

### Descriptive Statistics

**Risk Distribution (all known-risk permits, n = 264):**
- Low: 89 permits (33.7%)
- Moderate: 88 permits (33.3%)
- High: 87 permits (33.0%)

**Pre-Marshall (n = 95):**
- Low: 32.6%
- Moderate: 36.8%
- High: 30.5%

**Post-Marshall (n = 169):**
- Low: 34.3%
- Moderate: 31.4%
- High: 34.3%

### Key Observation

While the Post-Marshall period saw a slight **increase in High-risk permits** (30.5% → 34.3%), this 3.8 percentage-point increase is **not statistically significant** given the sample size and variance.

### Visualizations

Generated visualizations are saved in `outputs/visualizations/`:

1. **permit_distribution_charts.png** – Bar charts showing permits by year and by period, stratified by risk level
2. **summary_table.png** – Tabular summary of risk distribution by period
3. **permits_wildfire_risk_map.png** – Spatial map of permit locations colored by RPS-based risk classification

***

## Interpretation & Discussion

### Main Finding

This analysis found **no statistically significant relationship** between residential permit patterns and wildfire risk zones in Boulder County during 2020–2025, and no evidence of a post-Marshall Fire shift in this relationship.

### Possible Explanations

1. **Limited pre-Marshall data:** Only 95 pre-Marshall permits; larger post-Marshall sample (169) has more statistical power
2. **NoData coverage:** 72% of permits fall in areas with RPS = 0 (NoData), typically urban Boulder city proper, which has minimal wildland exposure and thus low modeled risk regardless
3. **Lag in permitting:** Permit issuance may lag actual construction; post-Marshall effects could emerge over longer time horizons
4. **Risk metrics:** RPS measures *potential structural exposure*; permits may respond to other factors (property availability, costs, zoning) independent of modeled wildfire risk
5. **Marshall Fire extent:** Most permit issuance continues in areas distant from the Marshall Fire burn perimeter, limiting direct feedback effects

### Limitations

- **Geocoding accuracy:** ~92% success rate; 8% of permits excluded due to invalid/unclear addresses
- **Spatial resolution:** 30 m RPS pixels; fine-scale site-specific risk variation not captured
- **Temporal lag:** Building permits precede construction; the full Marshall Fire impact on actual rebuilding may not be apparent in 2022–2025 data
- **Data scope:** Analysis limited to residential permits; commercial/industrial development not included
- **NoData bias:** 72% permits in NoData zones may skew findings toward "no difference" if post-Marshall development shifts toward higher-risk areas but remains within NoData zones

***

## Repository Structure

```
boulder-wildfire-permit-analysis/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── data/
│   ├── raw/
│   │   └── wildfire/
│   │       ├── RPS_CO.tif             # Risk to Potential Structures (from USFS)
│   │       ├── CFL_CO.tif             # Conditional Flame Length (supplementary)
│   │       └── Wildfire_History.geojson  # Historical fire perimeters
│   └── processed/
│       ├── permits_geocoded.csv       # Geocoded permit addresses (lat/lon)
│       ├── permits_geocoded.geojson   # Same, with geometry
│       └── permits_with_risk.csv      # Permits with RPS-derived risk classifications
├── src/
│   ├── transform/
│   │   ├── clean_permit_data.py       # Filter to residential permits
│   │   ├── geocode_permits.py         # Nominatim geocoding
│   │   ├── clean_wildfire_data.py     # Raster preprocessing (optional)
│   │   └── join_permits_to_risk.py    # Spatial join: permits → RPS raster
│   └── analysis/
│       ├── descriptive_stats.py       # Summary statistics by period and risk
│       └── chi_square_test.py         # Chi-square test: Period × Risk
├── notebooks/
│   └── analysis_and_visualizations.ipynb  # Matplotlib/Seaborn charts
└── outputs/
    ├── reports/
    │   ├── descriptive_stats.csv      # Summary statistics table
    │   ├── chi_square_results.csv     # Chi-square test results
    │   └── technical_report.md        # Full technical documentation
    └── visualizations/
        ├── permit_distribution_charts.png
        ├── summary_table.png
        └── permits_wildfire_risk_map.png
```

***

## Quick Start

### Prerequisites

- Python 3.9+
- Conda or virtualenv

### Installation

```bash
# Clone the repository
git clone https://github.com/Bamadude31/boulder-wildfire-permit-analysis.git
cd boulder-wildfire-permit-analysis

# Create and activate conda environment
conda create -n wildfire-analysis python=3.11
conda activate wildfire-analysis

# Install dependencies
pip install -r requirements.txt
```

### Running the Pipeline

Execute these scripts in order:

```bash
# 1. Clean and standardize raw permit data
python src/transform/clean_permit_data.py

# 2. Geocode permits to latitude/longitude
python src/transform/geocode_permits.py

# 3. Assign RPS-based wildfire risk to each permit
python src/transform/join_permits_to_risk.py

# 4. Generate descriptive statistics
python src/analysis/descriptive_stats.py

# 5. Run chi-square statistical test
python src/analysis/chi_square_test.py

# 6. Generate visualizations (in Jupyter)
jupyter notebook notebooks/analysis_and_visualizations.ipynb
```

Each script prints progress and saves outputs to `data/processed/` or `outputs/`.

***

## Key Findings Summary

| Metric | Value |
|--------|-------|
| Total geocoded permits | 948 |
| Permits with known RPS risk | 264 (27.9%) |
| Pre-Marshall permits (known risk) | 95 |
| Post-Marshall permits (known risk) | 169 |
| Chi-square statistic | 0.8650 |
| P-value | 0.6489 |
| Significant at α = 0.05? | **No** |
| Percent High-Risk, Pre-Marshall | 30.5% |
| Percent High-Risk, Post-Marshall | 34.3% |
| Difference | +3.8% (not significant) |

***

## References & Resources

- **Wildfire Risk to Communities:** https://wildfirerisk.org/
- **RDS-2020-0016 (USFS):** https://www.fs.usda.gov/rds/archive/catalog/RDS-2020-0016-2
- **Colorado State Forest Service:** https://csfs.colostate.edu/
- **Boulder County CWPP:** https://bouldercounty.gov/property-and-land/land-use/planning/community-wildfire-protection-plan/
- **Chi-Square Test Reference:** [Statistical Methods in Python](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chi2_contingency.html)

***

## Contact & Attribution

**Author:** William Aldridge  
**Institution:** Western Governors University, MSDA Program  
**Course:** D610 Capstone  
**Date:** December 2025

For questions or feedback, open an issue in the [GitHub repository](https://github.com/Bamadude31/boulder-wildfire-permit-analysis).

***

## License

This project is provided as-is for educational purposes. Wildfire Risk to Communities data is available under the Creative Commons Attribution 4.0 International License. Boulder County permit data is public record.

***

You can copy this directly into your `README.md` file. It's structured to give readers:
- **A clear upfront finding** (no significant difference)
- **The research question** and context
- **Full data provenance** with links
- **Step-by-step methodology** so anyone can reproduce it
- **Honest interpretation** of what the results mean and why
- **Quick start instructions** so people can run the code
- **A summary table** of key metrics

