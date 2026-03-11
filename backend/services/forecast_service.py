"""
Service for AI-based energy forecasting (Updated).

Integrates with the AI module to predict future energy generation and consumption.
"""
import logging
import os
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import threading

# Ensure repo root is importable so `ai.*` imports work reliably
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

AI_MODULE_PATH = REPO_ROOT / 'ai'

from django.db.models import Q
from django.utils import timezone
from backend.apps.energy_trading.models import Prosumer, EnergyData

logger = logging.getLogger(__name__)


class ForecastService:
    """
    Service for energy forecasting using AI models.
    """
    
    def __init__(self, model_dir: Optional[str] = None):
        """
        Initialize forecast service.
        
        Args:
            model_dir: Directory containing trained model (default: ai/models/)
        """
        if model_dir is None:
            # Prefer a trained model subdir if present (e.g. ai/models/lstm_model)
            models_root = AI_MODULE_PATH / 'models'
            model_dir = str(self._pick_best_model_dir(models_root))
        
        self.model_dir = model_dir
        self.forecaster = None
        self._load_forecaster()

        # Per-prosumer lightweight model cache (for near-real-time forecasts when no saved model exists)
        # Key: prosumer_id -> {'model': SimpleRegressionModel, 'processor': EnergyDataProcessor,
        #                     'feature_columns': List[str], 'latest_ts': datetime}
        self._rt_cache: Dict[int, Dict] = {}
        self._rt_cache_lock = threading.Lock()

    def _pick_best_model_dir(self, models_root: Path) -> Path:
        """
        Pick the most likely directory containing a trained model.

        Looks for Keras (*.keras) or regression_model.pkl artifacts in:
        - ai/models/
        - common subdirs like ai/models/lstm_model, ai/models/regression_model, etc.
        """
        candidates = [
            models_root,
            models_root / 'lstm_model',
            models_root / 'regression_model',
            models_root / 'energy_forecast_v1',
            models_root / 'energy_forecast_model',
        ]
        # Add any immediate subdirectories as fallback candidates
        try:
            for p in models_root.iterdir():
                if p.is_dir():
                    candidates.append(p)
        except Exception:
            pass

        def has_artifacts(p: Path) -> bool:
            return any((p / name).exists() for name in ['best_model.keras', 'final_model.keras', 'regression_model.pkl']) and (p / 'data_processor.pkl').exists()

        for p in candidates:
            if p.exists() and p.is_dir() and has_artifacts(p):
                return p
        return models_root
    
    def _load_forecaster(self):
        """Load AI forecaster if model exists."""
        try:
            from ai.forecasting.predict import EnergyForecaster
            
            if os.path.exists(self.model_dir):
                self.forecaster = EnergyForecaster(self.model_dir)
                logger.info(f"AI forecaster loaded from {self.model_dir}")
            else:
                logger.warning(f"Model directory not found: {self.model_dir}. Using simple forecast.")
                self.forecaster = None
        except Exception as e:
            logger.warning(f"Failed to load AI forecaster: {e}. Using simple forecast.")
            self.forecaster = None
    
    def forecast_prosumer(
        self,
        prosumer_id: int,
        forecast_hours: int = 24
    ) -> Dict:
        """
        Forecast energy generation and consumption for a prosumer.
        
        Args:
            prosumer_id: ID of the prosumer
            forecast_hours: Number of hours to forecast ahead
            
        Returns:
            Dictionary with forecast data
        """
        try:
            prosumer = Prosumer.objects.get(id=prosumer_id, is_active=True)
        except Prosumer.DoesNotExist:
            return {
                'error': f'Prosumer {prosumer_id} not found',
                'forecast': None
            }
        
        # Get historical data (last 7 days minimum, prefer 30 days)
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)
        
        energy_data = EnergyData.objects.filter(
            prosumer=prosumer,
            timestamp__gte=start_date,
            timestamp__lte=end_date
        ).order_by('timestamp')
        
        if energy_data.count() < 24:  # Need at least 24 hours of data
            # Not enough history for sequence models; fall back to a lightweight hourly-profile forecast
            return self._profile_forecast(prosumer, energy_data, forecast_hours)
        
        # Convert to DataFrame for AI model
        df_data = []
        for ed in energy_data:
            df_data.append({
                'timestamp': ed.timestamp,
                'energy_generated': float(ed.energy_generated),
                'energy_consumed': float(ed.energy_consumed),
                'energy_surplus': float(ed.energy_surplus),
            })
        
        df = pd.DataFrame(df_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Use AI forecaster if available
        if self.forecaster:
            try:
                gen_pred, cons_pred = self.forecaster.predict(df, forecast_hours=forecast_hours)
                
                # Generate future timestamps
                last_timestamp = df['timestamp'].iloc[-1]
                future_timestamps = pd.date_range(
                    start=last_timestamp + pd.Timedelta(hours=1),
                    periods=len(gen_pred),
                    freq='h'
                )
                
                forecast_data = {
                    'timestamp': [ts.isoformat() for ts in future_timestamps],
                    'predicted_generation': gen_pred.tolist() if isinstance(gen_pred, np.ndarray) else [float(gen_pred)],
                    'predicted_consumption': cons_pred.tolist() if isinstance(cons_pred, np.ndarray) else [float(cons_pred)],
                }
                
                # Calculate predicted surplus
                forecast_data['predicted_surplus'] = [
                    g - c for g, c in zip(
                        forecast_data['predicted_generation'],
                        forecast_data['predicted_consumption']
                    )
                ]
                
                return {
                    'prosumer_id': prosumer_id,
                    'forecast_hours': forecast_hours,
                    'forecast_type': 'ai_model',
                    'forecast': forecast_data,
                    'summary': {
                        'avg_generation': float(np.mean(gen_pred)) if isinstance(gen_pred, np.ndarray) else float(gen_pred),
                        'avg_consumption': float(np.mean(cons_pred)) if isinstance(cons_pred, np.ndarray) else float(cons_pred),
                        'avg_surplus': float(np.mean(forecast_data['predicted_surplus'])),
                    }
                }
            except Exception as e:
                logger.error(f"AI forecast failed: {e}", exc_info=True)
                # Fall back to a lightweight real-time model trained from recent history
                return self._realtime_model_forecast(prosumer, df, forecast_hours)
        else:
            # No saved AI model loaded; use a lightweight real-time model trained from recent history
            return self._realtime_model_forecast(prosumer, df, forecast_hours)

    def _profile_forecast(
        self,
        prosumer: Prosumer,
        energy_data,
        forecast_hours: int
    ) -> Dict:
        """
        Profile-based fallback forecast (non-constant).

        Uses recent history to build an hour-of-day profile, producing a curve instead of flat lines.
        This is used when we have too little data for sequence models.
        """
        if energy_data.count() == 0:
            future_timestamps = [
                (timezone.now() + timedelta(hours=i)).isoformat()
                for i in range(1, forecast_hours + 1)
            ]
            return {
                'prosumer_id': prosumer.id,
                'forecast_hours': forecast_hours,
                'forecast_type': 'profile_fallback',
                'forecast': {
                    'timestamp': future_timestamps,
                    'predicted_generation': [0.0] * forecast_hours,
                    'predicted_consumption': [0.0] * forecast_hours,
                    'predicted_surplus': [0.0] * forecast_hours,
                },
                'summary': {'avg_generation': 0.0, 'avg_consumption': 0.0, 'avg_surplus': 0.0}
            }

        # Build a simple hourly profile from whatever data is available (up to last 7 days)
        recent = energy_data.order_by('-timestamp')[:168]
        rows = [{
            'timestamp': ed.timestamp,
            'energy_generated': float(ed.energy_generated),
            'energy_consumed': float(ed.energy_consumed),
        } for ed in recent]
        hist = pd.DataFrame(rows)
        hist['timestamp'] = pd.to_datetime(hist['timestamp'])
        hist['hour'] = hist['timestamp'].dt.hour

        by_hour = hist.groupby('hour').agg(
            gen_mean=('energy_generated', 'mean'),
            cons_mean=('energy_consumed', 'mean')
        ).reset_index()

        # Fill missing hours with overall mean to avoid gaps
        overall_gen = float(hist['energy_generated'].mean()) if len(hist) else 0.0
        overall_cons = float(hist['energy_consumed'].mean()) if len(hist) else 0.0
        hour_to_gen = {int(r.hour): float(r.gen_mean) for r in by_hour.itertuples(index=False)}
        hour_to_cons = {int(r.hour): float(r.cons_mean) for r in by_hour.itertuples(index=False)}

        now_ts = timezone.now()
        future_ts = [now_ts + timedelta(hours=i) for i in range(1, forecast_hours + 1)]
        gen_pred = [hour_to_gen.get(ts.hour, overall_gen) for ts in future_ts]
        cons_pred = [hour_to_cons.get(ts.hour, overall_cons) for ts in future_ts]
        surplus = [g - c for g, c in zip(gen_pred, cons_pred)]

        return {
            'prosumer_id': prosumer.id,
            'forecast_hours': forecast_hours,
            'forecast_type': 'profile_fallback',
            'forecast': {
                'timestamp': [ts.isoformat() for ts in future_ts],
                'predicted_generation': gen_pred,
                'predicted_consumption': cons_pred,
                'predicted_surplus': surplus,
            },
            'summary': {
                'avg_generation': float(np.mean(gen_pred)) if gen_pred else 0.0,
                'avg_consumption': float(np.mean(cons_pred)) if cons_pred else 0.0,
                'avg_surplus': float(np.mean(surplus)) if surplus else 0.0,
            }
        }

    def _realtime_model_forecast(
        self,
        prosumer: Prosumer,
        df: pd.DataFrame,
        forecast_hours: int
    ) -> Dict:
        """
        Near-real-time forecasting using a lightweight model trained from recent DB history.

        If a saved AI model isn't available, this trains/refreshes a fast regression model per prosumer
        (cached in memory and refreshed when new EnergyData arrives) and produces a 24h curve.
        """
        from ai.utils.data_processor import EnergyDataProcessor
        from ai.models.energy_forecast_model import SimpleRegressionModel

        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        latest_ts = pd.to_datetime(df['timestamp'].iloc[-1]) if len(df) else None

        # Prepare / refresh cached model if needed
        with self._rt_cache_lock:
            cached = self._rt_cache.get(prosumer.id)
            needs_refit = (
                cached is None or
                cached.get('latest_ts') is None or
                (latest_ts is not None and cached.get('latest_ts') is not None and latest_ts > cached.get('latest_ts'))
            )

        if needs_refit:
            try:
                processor = EnergyDataProcessor(sequence_length=24)
                df_features = processor.create_features(df)
                feature_df, feature_columns = processor.prepare_features(df_features)

                X_scaled = processor.fit_transform(feature_df.values)
                y_gen = df_features['energy_generated'].values
                y_cons = df_features['energy_consumed'].values
                X_seq, y_seq = processor.create_sequences(X_scaled, y_gen, y_cons)

                # Temporal split (keep it simple)
                n = len(X_seq)
                if n < 10:
                    # Too few sequences to fit anything stable; use profile fallback
                    return self._profile_forecast(prosumer, EnergyData.objects.filter(prosumer=prosumer), forecast_hours)

                train_end = int(n * 0.9)
                X_train = X_seq[:train_end].reshape(train_end, -1)
                y_train = y_seq[:train_end]

                rt_model = SimpleRegressionModel(degree=2, alpha=1.0)
                rt_model.fit(X_train, y_train[:, 0], y_train[:, 1])

                with self._rt_cache_lock:
                    self._rt_cache[prosumer.id] = {
                        'model': rt_model,
                        'processor': processor,
                        'feature_columns': feature_columns,
                        'latest_ts': latest_ts,
                    }
            except Exception as e:
                logger.error(f"Realtime model fit failed: {e}", exc_info=True)
                # As a safe non-flat fallback
                return self._profile_forecast(prosumer, EnergyData.objects.filter(prosumer=prosumer), forecast_hours)

        with self._rt_cache_lock:
            cached = self._rt_cache.get(prosumer.id)

        if not cached:
            return self._profile_forecast(prosumer, EnergyData.objects.filter(prosumer=prosumer), forecast_hours)

        model: SimpleRegressionModel = cached['model']
        processor: EnergyDataProcessor = cached['processor']
        feature_columns = cached['feature_columns']

        # Build starting window from latest data and recursively forecast
        df_features = processor.create_features(df)
        feature_df, _ = processor.prepare_features(df_features, feature_columns=feature_columns)
        X_scaled = processor.transform(feature_df.values)
        if len(X_scaled) < processor.sequence_length:
            return self._profile_forecast(prosumer, EnergyData.objects.filter(prosumer=prosumer), forecast_hours)

        seq_len = processor.sequence_length
        current_sequence = X_scaled[-seq_len:].copy()
        last_ts = pd.to_datetime(df['timestamp'].iloc[-1])

        gen_preds: list[float] = []
        cons_preds: list[float] = []
        f_map = {col: idx for idx, col in enumerate(feature_columns)} if feature_columns else {}

        for i in range(forecast_hours):
            model_input_flat = current_sequence.reshape(1, -1)
            gen_p, cons_p = model.predict(model_input_flat)
            gen_val = float(gen_p[0])
            cons_val = float(cons_p[0])
            gen_preds.append(gen_val)
            cons_preds.append(cons_val)

            next_ts = last_ts + pd.Timedelta(hours=i + 1)
            next_features = current_sequence[-1].copy()

            hour = next_ts.hour
            dow = next_ts.dayofweek
            month = next_ts.month
            if 'hour_sin' in f_map: next_features[f_map['hour_sin']] = np.sin(2 * np.pi * hour / 24)
            if 'hour_cos' in f_map: next_features[f_map['hour_cos']] = np.cos(2 * np.pi * hour / 24)
            if 'day_sin' in f_map: next_features[f_map['day_sin']] = np.sin(2 * np.pi * dow / 7)
            if 'day_cos' in f_map: next_features[f_map['day_cos']] = np.cos(2 * np.pi * dow / 7)
            if 'month_sin' in f_map: next_features[f_map['month_sin']] = np.sin(2 * np.pi * month / 12)
            if 'month_cos' in f_map: next_features[f_map['month_cos']] = np.cos(2 * np.pi * month / 12)

            if 'energy_gen_lag_1' in f_map: next_features[f_map['energy_gen_lag_1']] = gen_val
            if 'energy_cons_lag_1' in f_map: next_features[f_map['energy_cons_lag_1']] = cons_val

            current_sequence = np.vstack([current_sequence[1:], next_features])

        future_timestamps = pd.date_range(
            start=df['timestamp'].iloc[-1] + pd.Timedelta(hours=1),
            periods=len(gen_preds),
            freq='h'
        )
        surplus = (np.array(gen_preds) - np.array(cons_preds)).tolist()

        return {
            'prosumer_id': prosumer.id,
            'forecast_hours': forecast_hours,
            'forecast_type': 'realtime_regression',
            'forecast': {
                'timestamp': [ts.isoformat() for ts in future_timestamps],
                'predicted_generation': gen_preds,
                'predicted_consumption': cons_preds,
                'predicted_surplus': surplus,
            },
            'summary': {
                'avg_generation': float(np.mean(gen_preds)) if gen_preds else 0.0,
                'avg_consumption': float(np.mean(cons_preds)) if cons_preds else 0.0,
                'avg_surplus': float(np.mean(surplus)) if surplus else 0.0,
            }
        }
    
    def _simple_forecast(
        self,
        prosumer: Prosumer,
        energy_data,
        forecast_hours: int
    ) -> Dict:
        """
        Simple forecast based on recent averages and trends.
        
        This is a fallback when AI model is not available or fails.
        """
        # Kept for backwards compatibility (older callers), but we prefer non-flat fallbacks now.
        return self._profile_forecast(prosumer, energy_data, forecast_hours)


# Global instance
_forecast_service = None

def get_forecast_service() -> ForecastService:
    """Get or create global forecast service instance."""
    global _forecast_service
    if _forecast_service is None:
        _forecast_service = ForecastService()
    return _forecast_service
