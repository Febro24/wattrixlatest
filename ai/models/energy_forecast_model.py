"""
LSTM-based model for forecasting solar energy generation and household demand.

This module defines the neural network architecture for time-series forecasting
of renewable energy generation and consumption patterns.
"""
import numpy as np
from typing import Tuple, Optional, Any


class EnergyForecastModel:
    """
    LSTM-based model for forecasting energy generation and consumption.
    
    The model uses a bidirectional LSTM architecture to capture temporal patterns
    in historical energy and weather data to predict future energy values.
    """
    
    def __init__(
        self,
        input_features: int = 7,
        sequence_length: int = 24,
        lstm_units: int = 64,
        dropout_rate: float = 0.2,
        learning_rate: float = 0.001
    ):
        """
        Initialize the Energy Forecast Model.
        
        Args:
            input_features: Number of input features (energy_gen, energy_cons, 
                          temperature, humidity, solar_radiation, etc.)
            sequence_length: Length of input sequence (e.g., 24 hours)
            lstm_units: Number of LSTM units in each layer
            dropout_rate: Dropout rate for regularization
            learning_rate: Learning rate for optimizer
        """
        self.input_features = input_features
        self.sequence_length = sequence_length
        self.lstm_units = lstm_units
        self.dropout_rate = dropout_rate
        self.learning_rate = learning_rate
        self.model = None
        self.scaler = None
        self.feature_names = None
        
    def build_model(self, output_features: int = 2) -> Any:
        """
        Build the LSTM model architecture.
        
        Architecture:
        - Input Layer: (sequence_length, input_features)
        - Bidirectional LSTM: Captures temporal patterns in both directions
        - Dropout: Prevents overfitting
        - Dense Layer: Output projection
        - Output Layer: Predicts generation and consumption
        
        Args:
            output_features: Number of output features (default: 2 for gen + cons)
            
        Returns:
            Compiled Keras model
        """
        try:
            from tensorflow import keras  # type: ignore
            from tensorflow.keras import layers  # type: ignore
        except Exception as e:  # pragma: no cover
            raise ImportError(
                "TensorFlow/Keras could not be imported. "
                "This environment can still use the regression forecast path, "
                "but LSTM forecasting requires a working TensorFlow install. "
                f"Original error: {e}"
            ) from e
        # Input layer
        inputs = layers.Input(shape=(self.sequence_length, self.input_features))
        
        # First bidirectional LSTM layer
        lstm1 = layers.Bidirectional(
            layers.LSTM(self.lstm_units, return_sequences=True)
        )(inputs)
        dropout1 = layers.Dropout(self.dropout_rate)(lstm1)
        
        # Second bidirectional LSTM layer
        lstm2 = layers.Bidirectional(
            layers.LSTM(self.lstm_units // 2, return_sequences=False)
        )(dropout1)
        dropout2 = layers.Dropout(self.dropout_rate)(lstm2)
        
        # Dense layer for feature extraction
        dense = layers.Dense(32, activation='relu')(dropout2)
        dropout3 = layers.Dropout(self.dropout_rate)(dense)
        
        # Output layer - predicts both generation and consumption
        outputs = layers.Dense(output_features, activation='linear')(dropout3)
        
        # Create model
        model = keras.Model(inputs=inputs, outputs=outputs, name='EnergyForecastModel')
        
        # Compile model
        optimizer = keras.optimizers.Adam(learning_rate=self.learning_rate)
        model.compile(
            optimizer=optimizer,
            loss='mse',  # Mean Squared Error for regression
            metrics=['mae', 'mse']  # Mean Absolute Error and MSE
        )
        
        self.model = model
        return model
    
    def get_model_summary(self) -> str:
        """Get a text summary of the model architecture."""
        if self.model is None:
            return "Model not built yet. Call build_model() first."
        
        # Capture model summary to string
        import io
        from contextlib import redirect_stdout
        
        f = io.StringIO()
        with redirect_stdout(f):
            self.model.summary()
        return f.getvalue()


class SimpleRegressionModel:
    """
    Lightweight regression-based model as an alternative to LSTM.
    
    Uses Ridge regression with polynomial features for time-series forecasting.
    This is a simpler, faster alternative for demo purposes.
    """
    
    def __init__(self, degree: int = 2, alpha: float = 1.0):
        """
        Initialize the Simple Regression Model.
        
        Args:
            degree: Degree of polynomial features
            alpha: Regularization strength for Ridge regression
        """
        from sklearn.linear_model import Ridge
        from sklearn.preprocessing import PolynomialFeatures
        
        self.degree = degree
        self.alpha = alpha
        self.poly_features = PolynomialFeatures(degree=degree, include_bias=False)
        self.model_gen = Ridge(alpha=alpha)
        self.model_cons = Ridge(alpha=alpha)
        self.scaler = None
        self.is_fitted = False
        
    def fit(self, X: np.ndarray, y_gen: np.ndarray, y_cons: np.ndarray):
        """
        Train the regression models.
        
        Args:
            X: Input features (n_samples, n_features)
            y_gen: Target energy generation values
            y_cons: Target energy consumption values
        """
        from sklearn.preprocessing import StandardScaler
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Transform to polynomial features
        X_poly = self.poly_features.fit_transform(X_scaled)
        
        # Train separate models for generation and consumption
        self.model_gen.fit(X_poly, y_gen)
        self.model_cons.fit(X_poly, y_cons)
        
        self.is_fitted = True
        
    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict energy generation and consumption.
        
        Args:
            X: Input features (n_samples, n_features)
            
        Returns:
            Tuple of (generation_predictions, consumption_predictions)
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction")
        
        # Scale and transform features
        X_scaled = self.scaler.transform(X)
        X_poly = self.poly_features.transform(X_scaled)
        
        # Predict
        y_gen_pred = self.model_gen.predict(X_poly)
        y_cons_pred = self.model_cons.predict(X_poly)
        
        return y_gen_pred, y_cons_pred

