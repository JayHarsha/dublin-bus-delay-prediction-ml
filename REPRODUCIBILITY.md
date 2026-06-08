# Reproducibility Guide: Dublin Bus Delay Prediction

## Environment Setup

### System Requirements

- **OS:** Windows 10/11 or Linux (tested on Windows 10)
- **RAM:** 16GB minimum (21.1M-row dataset in memory)
- **Storage:** 5GB free (for data, models, reports)
- **CPU:** Intel i5-13500H or equivalent (2.5+ GHz, 8+ cores)
- **GPU:** Optional (not used in baseline; would accelerate LSTM/GRU by ~10x)

### Python Version

- Python 3.9+ (tested with 3.10.x)
- Avoid Python 3.12+ due to TensorFlow compatibility

### Installation Steps

1. **Create Virtual Environment**

   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   source venv/bin/activate  # On Linux/Mac
   ```

2. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   **Key versions (see requirements.txt for full list):**
   - TensorFlow 2.13.0
   - LightGBM 4.0.0
   - scikit-learn 1.3.0
   - pandas 2.0.0
   - numpy 1.24.0
   - scipy 1.10.0
   - matplotlib 3.7.0
   - seaborn 0.12.0
   - pyarrow 12.0.0

3. **Verify Installation**
   ```bash
   python -c "import tensorflow as tf; import lightgbm; import sklearn; print('All libraries OK')"
   ```

## Running the Pipeline

### Full Pipeline Execution (Recommended)

Execute all cells in `notebooks/01_Data_Cleaning.ipynb` sequentially:

```bash
jupyter notebook notebooks/01_Data_Cleaning.ipynb
```

Expected runtime: 45-90 minutes on 16GB RAM CPU system, depending on hard drive speed (SSD recommended).

### Key Checkpoints

- **Chapter 1-4:** Data ingestion and preprocessing (~5 min)
- **Chapter 5-6:** Feature engineering and splitting (~10 min)
- **Chapter 7-9:** Baseline and tree-based models (~15 min)
- **Chapter 10-10B:** Neural network tensor generation (~20 min)
- **Chapter 11-12:** LSTM/GRU training (~40-90 min) ← Longest step
- **Chapter 13-19:** Evaluation and analysis (~10 min)

### Reproducibility Guarantees

**Randomness Control:**

- All random seeds set to `SEED=42` globally
- TensorFlow determinism enabled: `tf.config.experimental.enable_op_determinism()`
- NumPy, Python random, and SciPy all seeded

**Expected to be identical across runs:**

- All model weights and hyperparameters
- All metrics (MAE, RMSE, R²)
- All plots and visualizations
- Training times may vary by ±5% due to OS scheduling

**Not guaranteed to be identical:**

- LSTM/GRU training times (TensorFlow optimizations may differ by hardware generation)
- Inference latency benchmarks (OS background processes affect timing)

## Verifying Results

### Quick Validation Checks

1. **Dataset size:** Final test set should have ~11.4M rows
2. **Model file sizes:**
   - `models/lightgbm_model.joblib`: ~50-80 MB
   - `models/lstm_model.keras`: ~500 KB
   - `models/gru_model.keras`: ~500 KB
3. **Leaderboard MAE range:** All models should have MAE between 20-40 seconds
4. **Tolerance% > 80%:** All models should predict within ±60s at least 80% of the time

### Regenerating Reports

All outputs are recomputed from trained models:

```bash
# Leaderboard
../reports/final_model_leaderboard.csv

# Figures
../reports/figures/
```

To regenerate after editing code:

1. Run the modified chapter(s)
2. Re-run evaluation chapters (13+) to update metrics

## Dataset Details

### Zenodo Hosted Files

- **Raw GTFS Data:** https://zenodo.org/records/19925257
- **Processed Parquet:** https://zenodo.org/records/19922474

### Local Structure

```
data/
├── dublin_live_delays_with_weather.csv    # Primary dataset (21.1M rows)
├── dublin_bus_data.parquet                # Processed version
├── dublin_bus_data_enriched.parquet       # With IVD features
├── GTFS_Static_Data/                      # Route/stop metadata
├── tree_based/
│   ├── train_global.parquet
│   └── test_global.parquet
├── neural_networks/
│   ├── train_local.parquet
│   ├── test_local.parquet
│   └── tensors/
│       ├── X_train_3d.npy
│       ├── y_train.npy
│       ├── X_test_3d.npy
│       └── y_test.npy
```

### Data Collection Window

- **Start Date:** March 18, 2026
- **End Date:** April 3, 2026
- **Duration:** 14 days (hardware constraint: longer windows exceed RAM)
- **Total Rows:** 21.1M for Dublin Bus (filtered from 64M national dataset)

## Model Artifacts

### Trained Models (Saved)

All models are saved after training and loaded during evaluation:

- `models/random_forest_model.joblib`
- `models/lightgbm_model.joblib`
- `models/lstm_model.keras`
- `models/gru_model.keras`
- `models/nn_scaler.joblib` (StandardScaler for neural network features)
- `models/sequence_scaler.joblib` (Scaler for 3D tensor normalization)

### Reloading Trained Models

```python
import joblib
from tensorflow.keras.models import load_model

rf = joblib.load('models/random_forest_model.joblib')
lgb = joblib.load('models/lightgbm_model.joblib')
lstm = load_model('models/lstm_model.keras')
gru = load_model('models/gru_model.keras')
```

## Hyperparameter Justification

See notebook Chapters 8-12 for full justification. Quick reference:

| Model         | Key Parameters                       | Rationale                                                                   |
| ------------- | ------------------------------------ | --------------------------------------------------------------------------- |
| Random Forest | n_estimators=50, max_depth=15        | Balance accuracy vs. latency                                                |
| LightGBM      | n_estimators=300, lr=0.05, leaves=64 | Standard for tabular transit data                                           |
| LSTM          | units=64, lookback=5                 | 64 balances capacity/latency; 5-timestep captures typical delay propagation |
| GRU           | units=64, lookback=5                 | Reduced gates vs LSTM for efficiency                                        |

## Common Issues & Troubleshooting

### Issue: Out of Memory (OOM) during tensor generation

**Solution:** Reduce batch size in `create_3d_tensors_safe()` or use memory-mapped NumPy arrays (`mmap_mode='r'`)

### Issue: CUDA/GPU errors with TensorFlow

**Solution:** This study uses CPU-only. Remove GPU environment variables: `CUDA_VISIBLE_DEVICES=""`

### Issue: Parquet file corruption/corruption

**Solution:** Regenerate from raw CSV:

```python
# Run Chapter 3 to redownload from Zenodo
# Run Chapter 5-6 to rebuild parquet files
```

### Issue: Different results after editing code

**Solution:** Ensure SEED is set before any random operations. Clear kernel and re-run from top.

## References

Key citations for literature review (Chapter 0):

1. Breiman, L. (2001). Random forests. _Machine learning_, 45(1), 5-32.
2. Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. _Neural computation_, 9(8), 1735-1780.
3. Cho, K., et al. (2014). Learning phrase representations using RNN encoder-decoder. _EMNLP_.
4. Ke, G., et al. (2017). LightGBM: A fast, distributed gradient boosting framework. _NeurIPS_.
5. LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. _Nature_, 521(7553), 436-444.
6. Goodfellow, I., Bengio, Y., & Courville, A. (2016). _Deep learning_. MIT press.
7. Jain, A., Kgoele, M., & Yassine, A. (2016). LSTM-based ensemble model for multi-sensor data. _arXiv_.
8. Domingos, P. (2012). A few useful things to know about machine learning. _CACM_, 55(10), 78-87.
9. Chung, J., et al. (2014). Empirical evaluation of gated recurrent neural networks. _arXiv_.
10. Cutler, A., & Stevens, J. R. (2012). Random forests for classification in ecology. _Ecology_, 96(2), 278-289.

## Contact & Attribution

**Author:** Jaya Harsha Tatipudi  
**Institution:** National College of Ireland  
**Email:** x24245411@student.ncirl.ie/harshaharsh75@gmail.com
**Date:** May 2026
