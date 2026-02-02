import pandas as pd
import numpy as np
import datetime
from scipy.signal import savgol_filter

def generate_ag_telemetry(filename="ag_race_log.csv", duration_seconds=90, rate_hz=100):
    num_steps = duration_seconds * rate_hz
    dt = 1.0 / rate_hz
    
    # Time vector
    t = np.linspace(0, duration_seconds, num_steps)
    start_time = datetime.datetime.now()
    timestamps = [start_time + datetime.timedelta(seconds=x) for x in t]

    # --- BASE PHYSICS GENERATION ---
    
    # 1. VELOCITY (Non-linear acceleration to ~1200 km/h)
    # Sigmoid curve for acceleration + variations
    velocity = 1200 / (1 + np.exp(-0.15 * (t - 20))) 
    velocity += np.random.normal(0, 2, num_steps) # Noise
    
    # 2. ALTITUDE (Ground effect 0.5m to Flight 50m)
    # Perlin-ish noise via cumsum
    altitude = 0.5 + np.abs(np.cumsum(np.random.normal(0, 0.2, num_steps)))
    altitude = np.clip(altitude, 0.5, 50)
    
    # 3. ORIENTATION (Pitch/Roll/Yaw)
    pitch = np.sin(t * 0.5) * 5 # Gentle nose bob
    roll = np.sin(t * 0.2) * 10 # Banking
    yaw = np.cos(t * 0.1) * 5
    
    # 4. SYSTEM VITALS
    stab_pct = np.ones(num_steps) * 98.0 + np.random.normal(0, 0.5, num_steps) # Health
    reactor_temp = 60 + (velocity / 1200) * 20 + np.random.normal(0, 1, num_steps) # Base temp correlated to speed

    # 5. G-FORCES (Base)
    g_lat = np.gradient(roll) * 0.5
    g_long = np.gradient(velocity) * 0.05 
    g_vert = np.gradient(altitude) * 0.1 + 1.0 # 1G gravity
    
    # --- EVENTS INJECTION ---

    # EVENT A: "BOOST PHASE" (t=30 to t=35)
    # Velocity spike, Temp critical
    mask_boost = (t > 30) & (t < 35)
    velocity[mask_boost] += np.linspace(0, 200, np.sum(mask_boost)) # Mach bump
    reactor_temp[mask_boost] += np.linspace(0, 30, np.sum(mask_boost)) # Overheat
    g_long[mask_boost] += 2.5 # Acceleration kick

    # EVENT B: "BARREL ROLL" (t=50 to t=52)
    # Roll 360, Stab drop
    mask_roll = (t > 50) & (t < 52)
    roll_vals = np.linspace(0, 360, np.sum(mask_roll))
    roll[mask_roll] += roll_vals
    stab_pct[mask_roll] -= 15 # Destabilized
    altitude[mask_roll] += 10 # Climb during roll
    
    # EVENT C: "HARD LANDING" (t=70)
    # Sudden drop, G-spike
    mask_land = (t > 70) & (t < 71)
    altitude[mask_land] = np.maximum(0.5, altitude[mask_land] - 20) # Drop
    g_vert[mask_land] += 8.0 # Impact
    velocity[mask_land] -= 50 # Drag
    stab_pct[mask_land] -= 20 # System shock

    # --- SMOOTHING ---
    # Apply Savitzky-Golay for sensor realism
    window = 51 # must be odd
    velocity = savgol_filter(velocity, window, 3)
    altitude = savgol_filter(altitude, window, 3)
    # reactor_temp = savgol_filter(reactor_temp, window, 3) 

    # --- DATAFRAME CONSTRUCTION ---
    df = pd.DataFrame({
        'Timestamp': timestamps,
        'Velocity_Kmh': velocity,
        'Altitude_M': altitude,
        'Pitch_Deg': pitch,
        'Roll_Deg': roll % 360, # Wrap roll
        'Yaw_Deg': yaw,
        'Gravitic_Stabilization_Pct': np.clip(stab_pct, 0, 100),
        'Reactor_Temp_C': reactor_temp,
        'G_Force_Lat': g_lat,
        'G_Force_Long': g_long,
        'G_Force_Vert': g_vert
    })
    
    # Format float columns
    float_cols = df.columns.drop('Timestamp')
    df[float_cols] = df[float_cols].round(3)

    df.to_csv(filename, index=False)
    print(f"Generated {filename} with {num_steps} rows.")

if __name__ == "__main__":
    generate_ag_telemetry()
