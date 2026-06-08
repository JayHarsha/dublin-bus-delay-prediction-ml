# Dublin Bus Delay Prediction: ML Pipeline

## Project Overview
This project predicts real-time bus delays in Dublin using machine learning and deep learning models. It leverages GTFS-Realtime telemetry and weather data, focusing on operational accuracy and inference speed for real-world deployment.

- **Research Question:** Under which operational scenarios do sequential deep learning models justify their computational cost for real-time urban transit delay prediction?
- **Dataset:** 21.1M rows (Dublin Bus, March 18–April 3, 2026)
- **Models:** Baselines, Random Forest, LightGBM, LSTM, GRU
- **Evaluation:** MAE, RMSE, R², ±60s Tolerance, Latency (ms)

---

## Directory Structure
```
├── data/
│   ├── dublin_live_delays_with_weather.csv         # Raw CSV (4.2GB)
│   ├── dublin_bus_data.parquet                     # Filtered, optimized Parquet
│   ├── dublin_bus_data_enriched.parquet            # With engineered features
│   ├── GTFS_Static_Data/                           # Static schedule files
│   ├── tree_based/                                 # Parquet splits for tree models
│   └── neural_networks/                            # Parquet splits & tensors for DL
│       └── tensors/                                # 3D arrays for LSTM/GRU
├── models/                                         # Saved model artifacts
├── notebooks/
│   ├── 01_Data_Pipeline_and_Training.ipynb         # Main pipeline notebook
│   └── 02_Model_Evaluation.ipynb                   # Fast inference & dashboard
├── reports/
│   ├── figures/                                    # All generated plots
│   ├── final_model_leaderboard.csv                 # Model metrics
│   ├── overfitting_summary.csv                     # Overfitting analysis
│   └── wilcoxon_results.csv                        # Statistical test results
├── requirements.txt                                # Pinned dependencies
├── README.md                                       # (This file)
```

---

## Pipeline Summary

### 1. Data Acquisition & Preparation
- **GTFS Static Data:** Downloaded from TFI Open Data Portal (not stored in repo; fetched on demand)
- **Raw Delays CSV:** 64M-row national dataset filtered to 21.1M Dublin rows
- **Feature Engineering:** Adds headway, previous delay, weather features
- **Splitting:** Chronological 80/20 split for train/test; local re-sort for sequence models

### 2. Modeling & Training
- **Baselines:**
  - Persistence: Previous bus delay
  - Historical Average: Mean delay by (Route, Stop, Hour)
- **Tree-Based:**
  - Random Forest (n_estimators=50, max_depth=15)
  - LightGBM (n_estimators=300, learning_rate=0.05, num_leaves=64)
- **Deep Learning:**
  - LSTM & GRU (64 units, 5-timestep lookback, Adam, MSE, early stopping)

### 3. Evaluation & Analysis
- **Metrics:** MAE, RMSE, R², ±60s Tolerance
- **Latency:** Single, batch, and sustained inference time (ms)
- **Operational Regimes:** Peak, Off-Peak, Disruption
- **Statistical Test:** Wilcoxon signed-rank on absolute errors
- **Error Analysis:** By route, weather, stop density
- **Visualizations:** Feature importance, error distributions, dashboard simulation

---

## Reproducibility Guide

### 1. System Requirements
- **CPU:** Intel i5-13500H or similar (16GB RAM recommended)
- **OS:** Windows, Linux, or MacOS
- **No GPU required** (all benchmarks CPU-only)

### 2. Environment Setup
1. Install [Anaconda](https://www.anaconda.com/products/distribution) or Python 3.10+
2. Clone this repository:
   ```sh
   git clone <repo-url>
   cd dublin-bus-delays
   ```
3. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```

### 3. Data Download
- **GTFS Static:** Downloaded automatically by the pipeline (see Notebook 01, Chapter 1)
- **Raw Delays CSV:** Place `dublin_live_delays_with_weather.csv` in `data/` (see Zenodo link in notebook)

### 4. Running the Pipeline
- **Full Pipeline:**
  - Open `notebooks/01_Data_Pipeline_and_Training.ipynb` in Jupyter
  - Run all cells sequentially (recommended: restart kernel & run all)
- **Fast Evaluation:**
  - Open `notebooks/02_Model_Evaluation.ipynb` for quick inference and dashboard simulation

### 5. Outputs
- **Model Artifacts:** Saved in `models/`
- **Metrics & Leaderboards:** In `reports/`
- **Figures:** In `reports/figures/`

### 6. Reproducibility Measures
- All random seeds set (SEED=42)
- TensorFlow determinism enabled
- Chronological splits prevent leakage
- All models and scalers saved for reload

---

## Key Results & Recommendations
- **Best Model:** LightGBM (fastest and most accurate on CPU)
- **Deep Learning:** LSTM/GRU offer marginal accuracy gains but are 20-40x slower
- **Operational Tolerance:** 90%+ predictions within ±60s
- **Recommendation:** Deploy LightGBM for real-time delay prediction; retrain monthly

---

## References & Acknowledgements
- Data: [Transport for Ireland Open Data](https://www.transportforireland.ie/transitData/)
- Project Author: Jay
- For full methodology, see `notebooks/01_Data_Pipeline_and_Training.ipynb`

---

## Troubleshooting
- **Memory Errors:** Use provided 2D/3D splits and tensors; avoid loading full CSV in memory
- **Missing Data:** Ensure all required files are in `data/` as described above
- **Model Loading Issues:** Re-run training cells if model files are missing

---

