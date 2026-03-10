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

# Add AI module to path
AI_MODULE_PATH = Path(__file__).resolve().parent.parent.parent / 'ai'
if str(AI_MODULE_PATH) not in sys.path:
    sys.path.insert(0, str(AI_MODULE_PATH))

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
            model_dir = str(AI_MODULE_PATH / 'models')
        
        self.model_dir = model_dir
        self.forecaster = None
        self._load_forecaster()
    
    def _load_forecaster(self):
        """Load AI forecaster if model exists."""
        try:
            from forecasting.predict import EnergyForecaster
            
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
            # Use simple forecast based on recent averages
            return self._simple_forecast(prosumer, energy_data, forecast_hours)
        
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
                    freq='H'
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
                # Fall back to simple forecast
                return self._simple_forecast(prosumer, energy_data, forecast_hours)
        else:
            # Use simple forecast
            return self._simple_forecast(prosumer, energy_data, forecast_hours)
    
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
        if energy_data.count() == 0:
            # No data - return zero forecast
            future_timestamps = [
                (timezone.now() + timedelta(hours=i)).isoformat()
                for i in range(1, forecast_hours + 1)
            ]
            return {
                'prosumer_id': prosumer.id,
                'forecast_hours': forecast_hours,
                'forecast_type': 'simple_average',
                'forecast': {
                    'timestamp': future_timestamps,
                    'predicted_generation': [0.0] * forecast_hours,
                    'predicted_consumption': [0.0] * forecast_hours,
                    'predicted_surplus': [0.0] * forecast_hours,
                },
                'summary': {
                    'avg_generation': 0.0,
                    'avg_consumption': 0.0,
                    'avg_surplus': 0.0,
                }
            }
        
        # Get recent averages (last 7 days or all available)
        recent_data = energy_data.order_by('-timestamp')[:168]  # Last 7 days (24*7)
        
        avg_gen = sum(float(ed.energy_generated) for ed in recent_data) / len(recent_data)
        avg_cons = sum(float(ed.energy_consumed) for ed in recent_data) / len(recent_data)
        avg_surplus = avg_gen - avg_cons
        
        # Generate forecast (constant for simplicity, could add time-of-day patterns)
        future_timestamps = [
            (timezone.now() + timedelta(hours=i)).isoformat()
            for i in range(1, forecast_hours + 1)
        ]
        
        return {
            'prosumer_id': prosumer.id,
            'forecast_hours': forecast_hours,
            'forecast_type': 'simple_average',
            'forecast': {
                'timestamp': future_timestamps,
                'predicted_generation': [avg_gen] * forecast_hours,
                'predicted_consumption': [avg_cons] * forecast_hours,
                'predicted_surplus': [avg_surplus] * forecast_hours,
            },
            'summary': {
                'avg_generation': avg_gen,
                'avg_consumption': avg_cons,
                'avg_surplus': avg_surplus,
            }
        }


# Global instance
_forecast_service = None

def get_forecast_service() -> ForecastService:
    """Get or create global forecast service instance."""
    global _forecast_service
    if _forecast_service is None:
        _forecast_service = ForecastService()
    return _forecast_service
