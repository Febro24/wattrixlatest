"""
Data processing utilities for energy forecasting.

Handles data loading, preprocessing, feature engineering, and sequence creation
for time-series forecasting models.
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from typing import Tuple, Optional, List
import logging

logger = logging.getLogger(__name__)


class EnergyDataProcessor:
    """
    Processes energy and weather data for model training and prediction.
    """
    
    def __init__(self, sequence_length: int = 24, scaling_method: str = 'standard'):
        """
        Initialize the data processor.
        
        Args:
            sequence_length: Length of input sequences (e.g., 24 hours)
            scaling_method: 'standard' (z-score) or 'minmax' (0-1 scaling)
        """
        self.sequence_length = sequence_length
        self.scaling_method = scaling_method
        self.scaler = StandardScaler() if scaling_method == 'standard' else MinMaxScaler()
        self.is_fitted = False
        self.feature_columns = None
        
    def load_data(
        self,
        energy_data_path: Optional[str] = None,
        weather_data_path: Optional[str] = None,
        dataframe: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """
        Load energy and weather data from files or DataFrame.
        
        Args:
            energy_data_path: Path to energy data CSV file
            weather_data_path: Path to weather data CSV file
            dataframe: Optional pre-loaded DataFrame
            
        Returns:
            Combined DataFrame with energy and weather data
        """
        if dataframe is not None:
            df = dataframe.copy()
        else:
            # Load energy data
            if energy_data_path:
                energy_df = pd.read_csv(energy_data_path)
                energy_df['timestamp'] = pd.to_datetime(energy_df['timestamp'])
                energy_df.set_index('timestamp', inplace=True)
            else:
                raise ValueError("Either dataframe or energy_data_path must be provided")
            
            # Load weather data if provided
            if weather_data_path:
                weather_df = pd.read_csv(weather_data_path)
                weather_df['timestamp'] = pd.to_datetime(weather_df['timestamp'])
                weather_df.set_index('timestamp', inplace=True)
                
                # Merge energy and weather data
                df = energy_df.join(weather_df, how='inner')
            else:
                df = energy_df.copy()
            
            # Reset index for easier processing
            df.reset_index(inplace=True)
        
        # Sort by timestamp
        df.sort_values('timestamp', inplace=True)
        df.reset_index(drop=True, inplace=True)
        
        return df
    
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create time-based and derived features.
        
        Features created:
        - Hour of day (0-23)
        - Day of week (0-6)
        - Month (1-12)
        - Rolling averages
        - Lag features
        
        Args:
            df: Input DataFrame with timestamp column
            
        Returns:
            DataFrame with additional features
        """
        df = df.copy()
        
        # Ensure timestamp is datetime
        if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Time-based features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        
        # Cyclical encoding for time features (better for ML models)
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        
        # Rolling statistics (if we have the base columns)
        if 'energy_generated' in df.columns:
            df['energy_gen_rolling_24h'] = df['energy_generated'].rolling(window=24, min_periods=1).mean()
        if 'energy_consumed' in df.columns:
            df['energy_cons_rolling_24h'] = df['energy_consumed'].rolling(window=24, min_periods=1).mean()
        
        # Lag features (previous hour values)
        if 'energy_generated' in df.columns:
            df['energy_gen_lag_1'] = df['energy_generated'].shift(1)
            df['energy_gen_lag_24'] = df['energy_generated'].shift(24)
        if 'energy_consumed' in df.columns:
            df['energy_cons_lag_1'] = df['energy_consumed'].shift(1)
            df['energy_cons_lag_24'] = df['energy_consumed'].shift(24)
        
        # Fill NaN values created by shifting
        df = df.bfill()  # Backward fill
        df = df.fillna(0)  # Fill remaining NaN with 0
        
        return df
    
    def prepare_features(
        self,
        df: pd.DataFrame,
        feature_columns: Optional[List[str]] = None
    ) -> Tuple[pd.DataFrame, List[str]]:
        """
        Select and prepare feature columns for modeling.
        
        Args:
            df: DataFrame with all features
            feature_columns: List of column names to use as features.
                           If None, uses default feature set.
        
        Returns:
            Tuple of (feature DataFrame, list of feature column names)
        """
        if feature_columns is None:
            # Default feature columns (excluding target and metadata)
            exclude_cols = ['timestamp', 'energy_generated', 'energy_consumed', 
                          'energy_surplus', 'id', 'prosumer_id']
            
            # Include common feature columns if they exist
            default_features = [
                'hour_sin', 'hour_cos', 'day_sin', 'day_cos', 
                'month_sin', 'month_cos',
                'temperature', 'humidity', 'solar_radiation', 'wind_speed',
                'energy_gen_rolling_24h', 'energy_cons_rolling_24h',
                'energy_gen_lag_1', 'energy_gen_lag_24',
                'energy_cons_lag_1', 'energy_cons_lag_24'
            ]
            
            # Use only columns that exist in the dataframe
            feature_columns = [col for col in default_features if col in df.columns]
            
            # If no default features found, use all numeric columns except targets
            if not feature_columns:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                feature_columns = [col for col in numeric_cols if col not in exclude_cols]
        
        # Extract feature columns
        feature_df = df[feature_columns].copy()
        self.feature_columns = feature_columns
        
        return feature_df, feature_columns
    
    def create_sequences(
        self,
        X: np.ndarray,
        y_gen: Optional[np.ndarray] = None,
        y_cons: Optional[np.ndarray] = None
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Create sequences for LSTM model training/prediction.
        
        Args:
            X: Feature array (n_samples, n_features)
            y_gen: Target energy generation values (optional)
            y_cons: Target energy consumption values (optional)
            
        Returns:
            Tuple of (X_sequences, y_sequences)
            X_sequences shape: (n_sequences, sequence_length, n_features)
            y_sequences shape: (n_sequences, 2) if y provided, else None
        """
        n_samples, n_features = X.shape
        
        if n_samples < self.sequence_length:
            raise ValueError(f"Not enough samples. Need at least {self.sequence_length}, got {n_samples}")
        
        # Calculate number of sequences
        n_sequences = n_samples - self.sequence_length + 1
        
        # Initialize sequence arrays
        X_sequences = np.zeros((n_sequences, self.sequence_length, n_features))
        
        if y_gen is not None and y_cons is not None:
            y_sequences = np.zeros((n_sequences, 2))
        else:
            y_sequences = None
        
        # Create sequences
        for i in range(n_sequences):
            X_sequences[i] = X[i:i + self.sequence_length]
            if y_sequences is not None:
                y_sequences[i] = [y_gen[i + self.sequence_length - 1], 
                                 y_cons[i + self.sequence_length - 1]]
        
        return X_sequences, y_sequences
    
    def fit_scaler(self, X: np.ndarray):
        """Fit the scaler on training data."""
        self.scaler.fit(X)
        self.is_fitted = True
        
    def transform(self, X: np.ndarray) -> np.ndarray:
        """Transform data using fitted scaler."""
        if not self.is_fitted:
            raise ValueError("Scaler must be fitted before transformation")
        return self.scaler.transform(X)
    
    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        """Fit scaler and transform data."""
        result = self.scaler.fit_transform(X)
        self.is_fitted = True
        return result

