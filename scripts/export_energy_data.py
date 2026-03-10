
import os
import django
import sys
import pandas as pd
from pathlib import Path

# Setup Django environment
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.config.settings')
django.setup()

from backend.apps.energy_trading.models import EnergyData

def export_data():
    print("Fetching data from database...")
    data = EnergyData.objects.all().order_by('timestamp').values(
        'timestamp', 'energy_generated', 'energy_consumed', 'energy_surplus'
    )
    
    if not data:
        print("No data found in database!")
        return
    
    df = pd.DataFrame(list(data))
    
    # Optional: add weather data if available (though currently stored in EnergyData or derived)
    # The models show EnergyData has generated and consumed.
    
    output_path = Path('ai/data/training_data.csv')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    df.to_csv(output_path, index=False)
    print(f"Exported {len(df)} records to {output_path}")

if __name__ == "__main__":
    export_data()
