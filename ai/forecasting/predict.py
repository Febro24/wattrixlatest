"""
Prediction script for energy forecasting.

This script loads a trained model and makes predictions on new data.
"""
import os
import sys
import argparse
import logging
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Tuple, Optional
import json
import pickle

# Ensure repo root is importable when running as a script
repo_root = Path(__file__).resolve().parents[2]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from ai.models.energy_forecast_model import EnergyForecastModel, SimpleRegressionModel
from ai.utils.data_processor import EnergyDataProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EnergyForecaster:
    """
    High-level interface for energy forecasting.
    
    Handles model loading, data preprocessing, and prediction.
    """
    
    def __init__(self, model_dir: str):
        """
        Initialize forecaster with trained model.
        
        Args:
            model_dir: Directory containing saved model and processor
        """
        self.model_dir = model_dir
        self.model = None
        self.processor = None
        self.feature_columns = None
        self.model_type = None
        
        # Load model and processor
        self._load_model()
        self._load_processor()
        self._load_feature_info()
    
    def _load_model(self):
        """Load trained model."""
        # Check for LSTM model
        lstm_model_path = os.path.join(self.model_dir, 'best_model.keras')
        final_model_path = os.path.join(self.model_dir, 'final_model.keras')
        
        # Standardize Keras loading for Keras 3
        if os.path.exists(lstm_model_path) or os.path.exists(final_model_path):
            from tensorflow import keras

            self.model_type = 'lstm'
            model_path = lstm_model_path if os.path.exists(lstm_model_path) else final_model_path
            
            logger.info(f"Loading LSTM model from {model_path}")
            
            # Load model
            keras_model = keras.models.load_model(model_path)
            
            # Create wrapper
            self.model = EnergyForecastModel()
            self.model.model = keras_model
            
        # Check for regression model
        elif os.path.exists(os.path.join(self.model_dir, 'regression_model.pkl')):
            self.model_type = 'regression'
            model_path = os.path.join(self.model_dir, 'regression_model.pkl')
            
            logger.info(f"Loading regression model from {model_path}")
            
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
        
        else:
            raise FileNotFoundError(f"No model found in {self.model_dir}")
            
    def _load_processor(self):
        """Load data processor."""
        processor_path = os.path.join(self.model_dir, 'data_processor.pkl')
        
        if not os.path.exists(processor_path):
            raise FileNotFoundError(f"Processor not found at {processor_path}")
        
        logger.info(f"Loading data processor from {processor_path}")
        
        with open(processor_path, 'rb') as f:
            self.processor = pickle.load(f)
    
    def _load_feature_info(self):
        """Load feature column information."""
        feature_info_path = os.path.join(self.model_dir, 'feature_columns.json')
        
        if os.path.exists(feature_info_path):
            with open(feature_info_path, 'r') as f:
                self.feature_columns = json.load(f)
        else:
            logger.warning("Feature columns file not found. Will infer from data.")
    
    def predict(
        self,
        data: pd.DataFrame,
        forecast_hours: int = 24
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict energy generation and consumption for multiple future hours using recursive forecasting.
        
        Args:
            data: DataFrame with historical data (must include timestamp)
            forecast_hours: Number of hours to forecast ahead
            
        Returns:
            Tuple of (generation_predictions, consumption_predictions)
            Each array has shape (forecast_hours,)
        """
        logger.info(f"Making recursive predictions for {forecast_hours} hours ahead")
        
        # Process historical data
        df_features = self.processor.create_features(data)
        feature_df, _ = self.processor.prepare_features(
            df_features, 
            feature_columns=self.feature_columns
        )
        
        # Scale features
        X_scaled = self.processor.transform(feature_df.values)
        
        # Get last sequence for prediction
        sequence_length = self.processor.sequence_length
        if len(X_scaled) < sequence_length:
            raise ValueError(f"Not enough data. Need {sequence_length} samples, got {len(X_scaled)}")
            
        # Current window for recursive prediction
        current_sequence = X_scaled[-sequence_length:].copy()
        
        gen_preds = []
        cons_preds = []
        
        # Get last known timestamp to derive future time features
        last_ts = pd.to_datetime(data['timestamp'].iloc[-1])
        
        for i in range(forecast_hours):
            # Reshape for model input
            model_input = current_sequence.reshape(1, sequence_length, -1)
            
            if self.model_type == 'lstm':
                prediction = self.model.model.predict(model_input, verbose=0)
                gen_val = float(prediction[0, 0])
                cons_val = float(prediction[0, 1])
            else:
                model_input_flat = model_input.reshape(1, -1)
                gen_p, cons_p = self.model.predict(model_input_flat)
                gen_val = float(gen_p[0])
                cons_val = float(cons_p[0])
                
            gen_preds.append(gen_val)
            cons_preds.append(cons_val)
            
            # Prepare next features for recursive step
            next_ts = last_ts + pd.Timedelta(hours=i+1)
            
            # Create a mock feature vector for the next step
            # We update deterministic time features. For other features (weather, rolling)
            # we either carry them over or use the last known values as an approximation.
            next_features = current_sequence[-1].copy()
            
            # Map deterministic time features (sin/cos of hour, day, etc.)
            # These must match exactly what processor.create_features produces
            hour = next_ts.hour
            dow = next_ts.dayofweek
            month = next_ts.month
            
            # Find indices for time features in self.feature_columns
            if self.feature_columns:
                f_map = {col: idx for idx, col in enumerate(self.feature_columns)}
                if 'hour_sin' in f_map: next_features[f_map['hour_sin']] = np.sin(2 * np.pi * hour / 24)
                if 'hour_cos' in f_map: next_features[f_map['hour_cos']] = np.cos(2 * np.pi * hour / 24)
                if 'day_sin' in f_map: next_features[f_map['day_sin']] = np.sin(2 * np.pi * dow / 7)
                if 'day_cos' in f_map: next_features[f_map['day_cos']] = np.cos(2 * np.pi * dow / 7)
                if 'month_sin' in f_map: next_features[f_map['month_sin']] = np.sin(2 * np.pi * month / 12)
                if 'month_cos' in f_map: next_features[f_map['month_cos']] = np.cos(2 * np.pi * month / 12)
                
                # Update lags if they exist in features
                # Note: this is a simplification as rolling averages aren't updated.
                if 'energy_gen_lag_1' in f_map: next_features[f_map['energy_gen_lag_1']] = gen_val
                if 'energy_cons_lag_1' in f_map: next_features[f_map['energy_cons_lag_1']] = cons_val
            
            # Shift window: remove oldest, add newest
            current_sequence = np.vstack([current_sequence[1:], next_features])
            
        return np.array(gen_preds), np.array(cons_preds)
    
    def predict_batch(
        self,
        data: pd.DataFrame,
        start_index: Optional[int] = None,
        end_index: Optional[int] = None
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict on a batch of sequences.
        
        Args:
            data: DataFrame with historical data
            start_index: Start index for prediction (None = from beginning)
            end_index: End index for prediction (None = to end)
            
        Returns:
            Tuple of (generation_predictions, consumption_predictions)
        """
        # Process data
        df_features = self.processor.create_features(data)
        feature_df, _ = self.processor.prepare_features(
            df_features,
            feature_columns=self.feature_columns
        )
        
        # Scale features
        X = self.processor.transform(feature_df.values)
        
        # Create sequences
        X_seq, _ = self.processor.create_sequences(X)
        
        # Slice if specified
        if start_index is not None or end_index is not None:
            X_seq = X_seq[start_index:end_index]
        
        # Predict
        if self.model_type == 'lstm':
            predictions = self.model.model.predict(X_seq, verbose=0)
            gen_pred = predictions[:, 0]
            cons_pred = predictions[:, 1]
        else:
            X_seq_flat = X_seq.reshape(X_seq.shape[0], -1)
            gen_pred, cons_pred = self.model.predict(X_seq_flat)
        
        return gen_pred, cons_pred


def main():
    """Main prediction function."""
    parser = argparse.ArgumentParser(description='Predict energy generation and consumption')
    parser.add_argument('--model-dir', type=str, required=True,
                       help='Directory containing trained model')
    parser.add_argument('--data', type=str, required=True,
                       help='Path to input data (CSV or JSON)')
    parser.add_argument('--output', type=str, default='predictions.csv',
                       help='Path to save predictions')
    parser.add_argument('--forecast-hours', type=int, default=24,
                       help='Number of hours to forecast')
    
    args = parser.parse_args()
    
    # Load data
    logger.info(f"Loading data from {args.data}")
    if not os.path.exists(args.data):
        logger.error(f"Data file not found: {args.data}")
        return

    if args.data.endswith('.json'):
        with open(args.data, 'r') as f:
            data = json.load(f)
        if isinstance(data, dict) and 'energy_data' in data:
            df = pd.DataFrame(data['energy_data'])
        else:
            df = pd.DataFrame(data)
    else:
        df = pd.read_csv(args.data)
        
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Initialize forecaster
    logger.info(f"Loading model from {args.model_dir}")
    forecaster = EnergyForecaster(args.model_dir)
    
    # Make predictions
    gen_pred, cons_pred = forecaster.predict(df, forecast_hours=args.forecast_hours)
    
    # Create output DataFrame
    # For multi-step prediction, generate future timestamps
    last_timestamp = df['timestamp'].iloc[-1]
    future_timestamps = pd.date_range(
        start=last_timestamp + pd.Timedelta(hours=1),
        periods=len(gen_pred),
        freq='h'
    )
    
    predictions_df = pd.DataFrame({
        'timestamp': future_timestamps,
        'predicted_generation': gen_pred,
        'predicted_consumption': cons_pred,
        'predicted_surplus': gen_pred - cons_pred
    })
    
    # Save predictions
    predictions_df.to_csv(args.output, index=False)
    logger.info(f"Predictions saved to {args.output}")
    
    # Print summary
    print("\nPrediction Summary:")
    print(f"  Generation: {gen_pred.mean():.4f} kWh (mean)")
    print(f"  Consumption: {cons_pred.mean():.4f} kWh (mean)")
    print(f"  Surplus: {(gen_pred - cons_pred).mean():.4f} kWh (mean)")


if __name__ == '__main__':
    main()

