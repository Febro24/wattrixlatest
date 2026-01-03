# Wattrix AI Forecasting Module

AI module for predicting short-term solar energy generation and household energy consumption using LSTM and regression models.

## Overview

This module provides:
- **LSTM-based forecasting**: Deep learning model using bidirectional LSTM for time-series prediction
- **Regression-based forecasting**: Lightweight polynomial regression model for fast predictions
- **Data processing**: Feature engineering and preprocessing utilities
- **Training pipeline**: End-to-end training script with validation and evaluation
- **Prediction interface**: Easy-to-use prediction API

## Installation

```bash
pip install -r requirements.txt
```

## Project Structure

```
ai/
├── models/
│   ├── __init__.py
│   └── energy_forecast_model.py    # Model architectures (LSTM & Regression)
├── training/
│   ├── __init__.py
│   └── train_model.py              # Training script
├── forecasting/
│   ├── __init__.py
│   └── predict.py                  # Prediction script
├── utils/
│   ├── __init__.py
│   └── data_processor.py           # Data preprocessing utilities
├── data/
│   ├── raw/                        # Raw datasets
│   ├── processed/                  # Preprocessed data
│   └── features/                   # Feature-engineered datasets
├── notebooks/                      # Jupyter notebooks for exploration
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Data Format

Input data should be a CSV file with the following columns:

**Required:**
- `timestamp`: DateTime column (ISO format or pandas-readable)
- `energy_generated`: Energy generation values (kWh)
- `energy_consumed`: Energy consumption values (kWh)

**Optional (weather data):**
- `temperature`: Temperature in Celsius
- `humidity`: Humidity percentage (0-100)
- `solar_radiation`: Solar radiation (W/m²)
- `wind_speed`: Wind speed (m/s)

Example:
```csv
timestamp,energy_generated,energy_consumed,temperature,humidity,solar_radiation
2024-01-01 00:00:00,0.0,2.5,15.0,65.0,0.0
2024-01-01 01:00:00,0.0,2.3,14.5,66.0,0.0
2024-01-01 02:00:00,0.0,2.1,14.0,67.0,0.0
...
```

## Usage

### 1. Training a Model

#### LSTM Model (Recommended for accuracy)
```bash
python training/train_model.py \
    --data data/processed/training_data.csv \
    --model-type lstm \
    --output-dir models/lstm_model \
    --sequence-length 24 \
    --epochs 50 \
    --batch-size 32
```

#### Regression Model (Faster, lighter)
```bash
python training/train_model.py \
    --data data/processed/training_data.csv \
    --model-type regression \
    --output-dir models/regression_model \
    --sequence-length 24
```

**Arguments:**
- `--data`: Path to training data CSV
- `--model-type`: `lstm` or `regression`
- `--output-dir`: Directory to save trained model
- `--sequence-length`: Input sequence length in hours (default: 24)
- `--epochs`: Number of training epochs (LSTM only, default: 50)
- `--batch-size`: Batch size (LSTM only, default: 32)

**Output:**
The training script saves:
- Trained model (`best_model.h5` or `regression_model.pkl`)
- Data processor (`data_processor.pkl`)
- Feature information (`feature_columns.json`)
- Training metrics (`test_metrics.json`)
- Training history (`training_history.json` for LSTM)

### 2. Making Predictions

```bash
python forecasting/predict.py \
    --model-dir models/lstm_model \
    --data data/processed/new_data.csv \
    --output predictions.csv \
    --forecast-hours 24
```

**Arguments:**
- `--model-dir`: Directory containing trained model
- `--data`: Path to input data CSV (must have at least `sequence_length` samples)
- `--output`: Path to save predictions CSV
- `--forecast-hours`: Number of hours to forecast (currently single-step, extendable)

**Output:**
CSV file with columns:
- `timestamp`: Future timestamps
- `predicted_generation`: Predicted energy generation (kWh)
- `predicted_consumption`: Predicted energy consumption (kWh)
- `predicted_surplus`: Predicted energy surplus (generation - consumption)

### 3. Using the Python API

```python
from forecasting.predict import EnergyForecaster
import pandas as pd

# Load data
df = pd.read_csv('data/processed/new_data.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Initialize forecaster
forecaster = EnergyForecaster('models/lstm_model')

# Make predictions
gen_pred, cons_pred = forecaster.predict(df, forecast_hours=24)

print(f"Predicted generation: {gen_pred[0]:.4f} kWh")
print(f"Predicted consumption: {cons_pred[0]:.4f} kWh")
```

## Model Architectures

### LSTM Model

**Architecture:**
- Input: (sequence_length, n_features)
- Bidirectional LSTM (64 units) → Dropout (0.2)
- Bidirectional LSTM (32 units) → Dropout (0.2)
- Dense (32 units, ReLU) → Dropout (0.2)
- Output: 2 units (generation, consumption)

**Features:**
- Captures long-term temporal dependencies
- Bidirectional processing captures patterns in both directions
- Dropout for regularization
- Suitable for complex patterns

### Regression Model

**Architecture:**
- Polynomial features (degree 2)
- Ridge regression (L2 regularization)
- Separate models for generation and consumption

**Features:**
- Fast training and prediction
- Lightweight (smaller file size)
- Good for simpler patterns
- Suitable for demo/development

## Feature Engineering

The data processor automatically creates:

1. **Time-based features:**
   - Hour, day of week, month
   - Cyclical encoding (sin/cos) for better periodicity

2. **Lag features:**
   - Previous hour values
   - 24-hour ago values

3. **Rolling statistics:**
   - 24-hour rolling averages

4. **External features:**
   - Weather data (if available)

## Model Evaluation

The training script automatically evaluates models using:

- **RMSE** (Root Mean Squared Error)
- **MAE** (Mean Absolute Error)
- **MSE** (Mean Squared Error)

Metrics are calculated separately for generation and consumption predictions.

## Example Workflow

1. **Prepare training data:**
   ```bash
   # Collect historical energy and weather data
   # Save as CSV with required columns
   ```

2. **Train model:**
   ```bash
   python training/train_model.py \
       --data data/processed/training_data.csv \
       --model-type lstm \
       --output-dir models/energy_forecast_v1
   ```

3. **Evaluate model:**
   - Check `models/energy_forecast_v1/test_metrics.json`
   - Review training history (for LSTM)

4. **Make predictions:**
   ```bash
   python forecasting/predict.py \
       --model-dir models/energy_forecast_v1 \
       --data data/processed/latest_data.csv \
       --output predictions/next_24h.csv
   ```

## Integration with Backend

The forecasting module can be integrated with the Django backend:

```python
# In backend/apps/analytics/services/forecast_service.py
from ai.forecasting.predict import EnergyForecaster
import pandas as pd

def predict_energy(prosumer_id, historical_data):
    """Predict energy for a prosumer."""
    # Load model
    forecaster = EnergyForecaster('ai/models/lstm_model')
    
    # Convert to DataFrame
    df = pd.DataFrame(historical_data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Predict
    gen_pred, cons_pred = forecaster.predict(df, forecast_hours=24)
    
    return {
        'generation': gen_pred.tolist(),
        'consumption': cons_pred.tolist()
    }
```

## Performance Considerations

- **LSTM Model:**
  - Training time: ~5-30 minutes (depending on data size)
  - Prediction time: <1 second
  - Model size: ~2-5 MB

- **Regression Model:**
  - Training time: <1 minute
  - Prediction time: <0.1 seconds
  - Model size: ~100-500 KB

## Future Enhancements

- Multi-step ahead forecasting (currently single-step)
- Attention mechanisms for better long-term predictions
- Ensemble methods combining multiple models
- Real-time model updates with online learning
- Uncertainty quantification (prediction intervals)
- Integration with weather API for real-time forecasts

## License

MIT License

