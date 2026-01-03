"""
Service for integrating AI forecasting with trading logic.

Generates energy predictions and provides trading recommendations.
"""
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from django.utils import timezone

from backend.apps.energy_trading.models import Prosumer, EnergyData

logger = logging.getLogger(__name__)


class ForecastService:
    """
    Service for generating forecasts and trading recommendations.
    """
    
    def __init__(self, model_dir: Optional[str] = None):
        """
        Initialize forecast service.
        
        Args:
            model_dir: Directory containing trained AI model
        """
        self.model_dir = model_dir
        self.forecaster = None
        self._load_model()
    
    def _load_model(self):
        """Load AI forecasting model."""
        if not self.model_dir:
            logger.warning("No model directory provided, forecasts will use simple heuristics")
            return
        
        try:
            # Add AI module to path
            ai_path = Path(__file__).parent.parent.parent / 'ai'
            if ai_path.exists():
                sys.path.insert(0, str(ai_path))
            
            from forecasting.predict import EnergyForecaster
            
            self.forecaster = EnergyForecaster(self.model_dir)
            logger.info(f"AI forecasting model loaded from {self.model_dir}")
        except Exception as e:
            logger.error(f"Failed to load AI model: {e}. Using heuristic forecasts.")
            self.forecaster = None
    
    def generate_forecast(
        self,
        prosumer_id: int,
        forecast_hours: int = 24
    ) -> Dict:
        """
        Generate energy forecast for a prosumer.
        
        Args:
            prosumer_id: ID of the prosumer
            forecast_hours: Number of hours to forecast ahead
            
        Returns:
            Dictionary with forecast data
        """
        try:
            prosumer = Prosumer.objects.get(id=prosumer_id)
        except Prosumer.DoesNotExist:
            raise ValueError(f"Prosumer {prosumer_id} not found")
        
        # Get historical data
        historical_data = self._get_historical_data(prosumer_id, days=30)
        
        if len(historical_data) < 24:
            logger.warning(f"Insufficient data for prosumer {prosumer_id}, using simple forecast")
            return self._simple_forecast(prosumer, forecast_hours)
        
        # Use AI model if available
        if self.forecaster:
            try:
                import pandas as pd
                
                # Prepare data for AI model
                df = pd.DataFrame(historical_data)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                
                # Generate forecast
                gen_pred, cons_pred = self.forecaster.predict(df, forecast_hours)
                
                return {
                    'prosumer_id': prosumer_id,
                    'forecast_hours': forecast_hours,
                    'generation_forecast': gen_pred.tolist(),
                    'consumption_forecast': cons_pred.tolist(),
                    'method': 'ai_model',
                    'generated_at': timezone.now().isoformat(),
                }
            except Exception as e:
                logger.error(f"AI forecast failed: {e}, falling back to simple forecast")
                return self._simple_forecast(prosumer, forecast_hours)
        else:
            return self._simple_forecast(prosumer, forecast_hours)
    
    def _get_historical_data(self, prosumer_id: int, days: int = 30) -> List[Dict]:
        """Get historical energy data for forecasting."""
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        data = EnergyData.objects.filter(
            prosumer_id=prosumer_id,
            timestamp__gte=start_date,
            timestamp__lte=end_date
        ).order_by('timestamp').values('timestamp', 'energy_generated', 'energy_consumed')
        
        return list(data)
    
    def _simple_forecast(self, prosumer: Prosumer, forecast_hours: int) -> Dict:
        """
        Simple heuristic-based forecast (fallback).
        
        Uses average of recent data with time-of-day patterns.
        """
        # Get recent averages
        recent_data = EnergyData.objects.filter(
            prosumer=prosumer,
            timestamp__gte=timezone.now() - timedelta(days=7)
        ).order_by('-timestamp')[:168]  # Last week
        
        if not recent_data.exists():
            # Default values if no data
            avg_gen = 0.0
            avg_cons = 1.0
        else:
            avg_gen = sum(d.energy_generated for d in recent_data) / len(recent_data)
            avg_cons = sum(d.energy_consumed for d in recent_data) / len(recent_data)
        
        # Simple forecast: use averages (can be improved with time-of-day patterns)
        gen_forecast = [avg_gen] * forecast_hours
        cons_forecast = [avg_cons] * forecast_hours
        
        return {
            'prosumer_id': prosumer.id,
            'forecast_hours': forecast_hours,
            'generation_forecast': gen_forecast,
            'consumption_forecast': cons_forecast,
            'method': 'heuristic',
            'generated_at': timezone.now().isoformat(),
        }
    
    def generate_trading_recommendations(
        self,
        prosumer_id: int,
        forecast: Optional[Dict] = None
    ) -> Dict:
        """
        Generate trading recommendations based on forecast.
        
        Args:
            prosumer_id: ID of the prosumer
            forecast: Optional forecast data (generates if not provided)
            
        Returns:
            Dictionary with trading recommendations
        """
        if forecast is None:
            forecast = self.generate_forecast(prosumer_id, forecast_hours=24)
        
        gen_forecast = forecast['generation_forecast']
        cons_forecast = forecast['consumption_forecast']
        
        # Calculate expected surplus/deficit
        net_energy = [g - c for g, c in zip(gen_forecast, cons_forecast)]
        total_surplus = sum(max(0, net) for net in net_energy)
        total_deficit = sum(max(0, -net) for net in net_energy)
        
        recommendations = {
            'prosumer_id': prosumer_id,
            'recommended_action': None,
            'recommended_listing_amount': 0.0,
            'recommended_price_per_kwh': None,
            'expected_surplus_kwh': total_surplus,
            'expected_deficit_kwh': total_deficit,
            'confidence': 'medium',
        }
        
        # Generate recommendations
        if total_surplus > 0.5:  # At least 0.5 kWh surplus expected
            recommendations['recommended_action'] = 'create_listing'
            recommendations['recommended_listing_amount'] = min(total_surplus, 10.0)  # Max 10 kWh
            
            # Recommended price (can be based on market data)
            # For now, use a default price
            recommendations['recommended_price_per_kwh'] = int(1e15)  # 0.001 ETH in wei
            recommendations['confidence'] = 'high' if total_surplus > 5.0 else 'medium'
        elif total_deficit > 0.5:
            recommendations['recommended_action'] = 'buy_energy'
            recommendations['recommended_listing_amount'] = min(total_deficit, 10.0)
            recommendations['confidence'] = 'medium'
        else:
            recommendations['recommended_action'] = 'wait'
            recommendations['confidence'] = 'low'
        
        return recommendations

