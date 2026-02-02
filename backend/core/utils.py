import pandas as pd
import numpy as np

def analyze_flight_log(file_path):
    """
    Parses the Race Log CSV and calculates telemetry metrics.
    (Function name kept as 'analyze_flight_log' to avoid renaming imports in views.py, 
     but logically it analyzes Race Data now).
    """
    try:
        df = pd.read_csv(file_path)
        
        # Validate columns (New F1 Scheme)
        required_cols = ['Timestamp', 'Speed_kmh', 'Engine_RPM', 'Lateral_G']
        if not all(col in df.columns for col in required_cols):
             # Fallback for old MagLev format if user uploads old file?
             # For now, simplistic check.
             return None, "Missing required columns: Speed_kmh, Engine_RPM, Lateral_G"

        # 1. Redline Check (Engine Stress): RPM > 13000
        rpm_threshold = 13000
        redline_mask = df['Engine_RPM'] > rpm_threshold
        is_redline = redline_mask.any()

        # 2. Traction Loss Check (Instability): High G-Force Spikes
        # "Slip" could be detected if RPM spikes but speed doesn't increase, 
        # but let's stick to G-Force > 5G for "High Stress Cornering" or "Impact"
        g_threshold = 5.0
        traction_mask = df['Lateral_G'] > g_threshold
        is_traction_loss = traction_mask.any()

        # 3. Lap Smoothness (Stability Score)
        # Low G-force variance means smooth driving? Or consistent inputs?
        # Let's use 1 / (std dev of Throttle or G)
        # For consistency with "Stability Score" (where lower was better deviation?), 
        # let's just use Std Dev of Speed (Smoothness).
        # Actually, let's use Average Speed as the positive metric?
        # Let's map "Stability Score" -> "Driving Aggression Index" (Avg G Force)
        stability_score = df['Lateral_G'].mean() 
        
        # Prepare anomalies list
        anomalies = []
        
        if is_redline:
            redline_rows = df[redline_mask]
            anomalies.append({
                'type': 'REDLINE',
                'description': f'Engine RPM > {rpm_threshold}',
                'count': int(len(redline_rows)),
                'timestamps': redline_rows['Timestamp'].tolist() 
            })
            
        if is_traction_loss:
             anomalies.append({
                'type': 'HIGH_G_FORCE',
                'description': f'Lateral G > {g_threshold}g',
                'count': int(len(df[traction_mask])),
            })

        # Chart Data
        # Map logic to existing keys expected by frontend? 
        # NO, we agreed to update frontend. So return new keys.
        chart_data = df[['Timestamp', 'Speed_kmh', 'Engine_RPM', 'Lateral_G', 'Throttle_Pct']].to_dict(orient='records')
        
        # Add flags
        for i, row in enumerate(chart_data):
            row['is_critical'] = bool(redline_mask.iloc[i]) # Map Redline to Critical color
            row['is_unstable'] = bool(traction_mask.iloc[i]) # Map High G to Unstable color

        stats = {
            'stability_score': float(stability_score), # Now "Aggression"
            'is_critical': bool(is_redline),
            'is_unstable': bool(is_traction_loss),
            'anomalies': anomalies,
            'avg_levitation_height': float(df['Speed_kmh'].mean()), # Mapped to "Avg Speed"
            'max_current': float(df['Engine_RPM'].max()) # Mapped to "Max RPM"
        }
        
        return stats, chart_data

    except Exception as e:
        return None, str(e)
