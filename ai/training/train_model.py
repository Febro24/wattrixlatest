"""
Training script for energy forecasting models.

This script handles:
- Data loading and preprocessing
- Model training
- Model evaluation
- Model saving
"""
import os
import sys
import argparse
import logging
import numpy as np
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Tuple

# Ensure repo root is importable when running as a script
repo_root = Path(__file__).resolve().parents[2]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from ai.models.energy_forecast_model import EnergyForecastModel, SimpleRegressionModel
from ai.utils.data_processor import EnergyDataProcessor
from tensorflow import keras
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_training_data(data_path: str) -> pd.DataFrame:
    """
    Load training data from CSV or JSON file.
    
    Expected columns:
    - timestamp: DateTime column
    - energy_generated: Energy generation values (kWh)
    - energy_consumed: Energy consumption values (kWh)
    - Optional weather data: temperature, humidity, solar_radiation, etc.
    
    Args:
        data_path: Path to CSV or JSON file
        
    Returns:
        DataFrame with training data
    """
    logger.info(f"Loading data from {data_path}")
    
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found: {data_path}")

    if data_path.endswith('.json'):
        with open(data_path, 'r') as f:
            data = json.load(f)
        
        # Check if it's the backend-formatted simulation output
        if isinstance(data, dict) and 'energy_data' in data:
            df = pd.DataFrame(data['energy_data'])
        else:
            df = pd.DataFrame(data)
    else:
        df = pd.read_csv(data_path)
    
    # Ensure timestamp is datetime
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    logger.info(f"Loaded {len(df)} records")
    logger.info(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    return df


def prepare_training_data(
    df: pd.DataFrame,
    processor: EnergyDataProcessor,
    train_ratio: float = 0.8,
    val_ratio: float = 0.1
) -> Tuple:
    """
    Prepare training, validation, and test datasets.
    
    Args:
        df: Input DataFrame
        processor: DataProcessor instance
        train_ratio: Proportion of data for training (default: 0.8)
        val_ratio: Proportion of data for validation (default: 0.1)
        
    Returns:
        Tuple of (X_train, y_train, X_val, y_val, X_test, y_test)
    """
    logger.info("Creating features...")
    
    # Create features
    df_features = processor.create_features(df)
    
    # Prepare features
    feature_df, feature_columns = processor.prepare_features(df_features)
    
    # Extract target variables
    target_gen = df_features['energy_generated'].values
    target_cons = df_features['energy_consumed'].values
    
    # Convert features to numpy array
    X = feature_df.values
    
    # Scale features
    logger.info("Scaling features...")
    X_scaled = processor.fit_transform(X)
    
    # Create sequences for LSTM
    logger.info(f"Creating sequences (length={processor.sequence_length})...")
    X_seq, y_seq = processor.create_sequences(X_scaled, target_gen, target_cons)
    
    # Split data (temporal split - important for time-series)
    n_samples = len(X_seq)
    train_end = int(n_samples * train_ratio)
    val_end = train_end + int(n_samples * val_ratio)
    
    X_train = X_seq[:train_end]
    y_train = y_seq[:train_end]
    X_val = X_seq[train_end:val_end]
    y_val = y_seq[train_end:val_end]
    X_test = X_seq[val_end:]
    y_test = y_seq[val_end:]
    
    logger.info(f"Training samples: {len(X_train)}")
    logger.info(f"Validation samples: {len(X_val)}")
    logger.info(f"Test samples: {len(X_test)}")
    
    return X_train, y_train, X_val, y_val, X_test, y_test, feature_columns


def train_lstm_model(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    model_config: dict,
    output_dir: str
) -> EnergyForecastModel:
    """
    Train LSTM model.
    
    Args:
        X_train: Training sequences
        y_train: Training targets
        X_val: Validation sequences
        y_val: Validation targets
        model_config: Model configuration dictionary
        output_dir: Directory to save model
        
    Returns:
        Trained model
    """
    logger.info("Building LSTM model...")
    
    # Create model
    model = EnergyForecastModel(
        input_features=X_train.shape[2],
        sequence_length=X_train.shape[1],
        lstm_units=model_config.get('lstm_units', 64),
        dropout_rate=model_config.get('dropout_rate', 0.2),
        learning_rate=model_config.get('learning_rate', 0.001)
    )
    
    # Build model
    keras_model = model.build_model(output_features=2)
    
    logger.info("Model architecture:")
    keras_model.summary()
    
    # Callbacks
    callbacks = [
        EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-6,
            verbose=1
        ),
        ModelCheckpoint(
            filepath=os.path.join(output_dir, 'best_model.keras'),
            monitor='val_loss',
            save_best_only=True,
            verbose=1
        )
    ]
    
    # Train model
    logger.info("Training model...")
    history = keras_model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=model_config.get('epochs', 50),
        batch_size=model_config.get('batch_size', 32),
        callbacks=callbacks,
        verbose=1
    )
    
    # Save final model
    final_model_path = os.path.join(output_dir, 'final_model.keras')
    keras_model.save(final_model_path)
    logger.info(f"Model saved to {final_model_path}")
    
    # Save training history
    history_path = os.path.join(output_dir, 'training_history.json')
    with open(history_path, 'w') as f:
        json.dump({k: [float(v) for v in values] for k, values in history.history.items()}, f)
    
    return model


def train_regression_model(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    model_config: dict,
    output_dir: str
) -> SimpleRegressionModel:
    """
    Train simple regression model.
    
    Args:
        X_train: Training data (flattened sequences)
        y_train: Training targets
        X_val: Validation data
        y_val: Validation targets
        model_config: Model configuration
        output_dir: Directory to save model
        
    Returns:
        Trained model
    """
    logger.info("Training regression model...")
    
    # Flatten sequences for regression model
    X_train_flat = X_train.reshape(X_train.shape[0], -1)
    X_val_flat = X_val.reshape(X_val.shape[0], -1)
    
    # Create and train model
    model = SimpleRegressionModel(
        degree=model_config.get('degree', 2),
        alpha=model_config.get('alpha', 1.0)
    )
    
    model.fit(X_train_flat, y_train[:, 0], y_train[:, 1])
    
    # Evaluate on validation set
    y_val_pred_gen, y_val_pred_cons = model.predict(X_val_flat)
    val_mse_gen = np.mean((y_val[:, 0] - y_val_pred_gen) ** 2)
    val_mse_cons = np.mean((y_val[:, 1] - y_val_pred_cons) ** 2)
    
    logger.info(f"Validation MSE - Generation: {val_mse_gen:.4f}, Consumption: {val_mse_cons:.4f}")
    
    # Save model (using pickle)
    import pickle
    model_path = os.path.join(output_dir, 'regression_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    logger.info(f"Model saved to {model_path}")
    
    return model


def evaluate_model(model, X_test: np.ndarray, y_test: np.ndarray, model_type: str = 'lstm'):
    """
    Evaluate model on test set.
    
    Args:
        model: Trained model
        X_test: Test sequences
        y_test: Test targets
        model_type: 'lstm' or 'regression'
    """
    logger.info("Evaluating model on test set...")
    
    if model_type == 'lstm':
        y_pred = model.model.predict(X_test, verbose=0)
    else:
        X_test_flat = X_test.reshape(X_test.shape[0], -1)
        y_pred_gen, y_pred_cons = model.predict(X_test_flat)
        y_pred = np.column_stack([y_pred_gen, y_pred_cons])
    
    # Calculate metrics
    mse_gen = np.mean((y_test[:, 0] - y_pred[:, 0]) ** 2)
    mse_cons = np.mean((y_test[:, 1] - y_pred[:, 1]) ** 2)
    mae_gen = np.mean(np.abs(y_test[:, 0] - y_pred[:, 0]))
    mae_cons = np.mean(np.abs(y_test[:, 1] - y_pred[:, 1]))
    rmse_gen = np.sqrt(mse_gen)
    rmse_cons = np.sqrt(mse_cons)
    
    logger.info("Test Set Metrics:")
    logger.info(f"  Generation - RMSE: {rmse_gen:.4f}, MAE: {mae_gen:.4f}")
    logger.info(f"  Consumption - RMSE: {rmse_cons:.4f}, MAE: {mae_cons:.4f}")
    
    return {
        'mse_gen': float(mse_gen),
        'mse_cons': float(mse_cons),
        'mae_gen': float(mae_gen),
        'mae_cons': float(mae_cons),
        'rmse_gen': float(rmse_gen),
        'rmse_cons': float(rmse_cons)
    }


def main():
    """Main training function."""
    parser = argparse.ArgumentParser(description='Train energy forecasting model')
    parser.add_argument('--data', type=str, required=True, help='Path to training data (CSV or JSON)')
    parser.add_argument('--model-type', type=str, default='lstm', choices=['lstm', 'regression'],
                       help='Model type: lstm or regression')
    parser.add_argument('--output-dir', type=str, default='./models',
                       help='Directory to save trained model')
    parser.add_argument('--sequence-length', type=int, default=24,
                       help='Input sequence length (hours)')
    parser.add_argument('--epochs', type=int, default=50, help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Load data
    df = load_training_data(args.data)
    
    # Initialize data processor
    processor = EnergyDataProcessor(sequence_length=args.sequence_length)
    
    # Prepare training data
    X_train, y_train, X_val, y_val, X_test, y_test, feature_columns = prepare_training_data(
        df, processor
    )
    
    # Save processor and feature info
    import pickle
    processor_path = os.path.join(args.output_dir, 'data_processor.pkl')
    with open(processor_path, 'wb') as f:
        pickle.dump(processor, f)
    
    feature_info_path = os.path.join(args.output_dir, 'feature_columns.json')
    with open(feature_info_path, 'w') as f:
        json.dump(feature_columns, f)
    
    # Train model
    model_config = {
        'lstm_units': 64,
        'dropout_rate': 0.2,
        'learning_rate': 0.001,
        'epochs': args.epochs,
        'batch_size': args.batch_size
    }
    
    if args.model_type == 'lstm':
        model = train_lstm_model(X_train, y_train, X_val, y_val, model_config, args.output_dir)
    else:
        model = train_regression_model(X_train, y_train, X_val, y_val, model_config, args.output_dir)
    
    # Evaluate model
    metrics = evaluate_model(model, X_test, y_test, args.model_type)
    
    # Save metrics
    metrics_path = os.path.join(args.output_dir, 'test_metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    logger.info("Training completed successfully!")


if __name__ == '__main__':
    main()

