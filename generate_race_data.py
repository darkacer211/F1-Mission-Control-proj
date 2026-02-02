import pandas as pd
import numpy as np
import datetime

def generate_race_log(filename="f1_race_log.csv", duration_seconds=90):
    # Time steps (Lap time ~ 90s)
    dt = 0.1 # 10 Hz
    num_steps = int(duration_seconds / dt)
    start_time = datetime.datetime.now()
    times = [start_time + datetime.timedelta(seconds=i*dt) for i in range(num_steps)]
    
    # Generate Physics-like Data
    # 1. Speed (km/h): Accelerate, Brake, Corner, Accelerate
    # Create a synthetic speed trace using sine waves + shaping
    t = np.linspace(0, 4*np.pi, num_steps)
    base_speed = 150 + 100 * np.sin(t) 
    base_speed = np.clip(base_speed, 60, 320) # Clip between slow corner and top speed
    
    # Add noise
    speed_kmh = base_speed + np.random.normal(0, 2, num_steps)

    # 2. RPM (Engine Speed): Correlated with Speed (Gear shifts would make this sawtooth, but linear approx is fine for demo)
    # Map 60kph -> 4000 RPM, 320kph -> 13000 RPM
    rpm = 4000 + (speed_kmh - 60) * (9000 / 260) 
    # Add noise & "Over-rev" spikes
    rpm += np.random.normal(0, 100, num_steps)
    
    # Create a "Redline" incident (Engine Stress)
    # E.g. Late shift
    rpm[300:320] = 13500 + np.random.normal(0, 50, 20)

    # 3. Lateral G-Force: High in corners (Low speed), Low on straights (High speed)
    # Inverse of speed derivative roughly, or just sin wave phase shifted
    g_force = 4.0 * np.sin(t + np.pi/2) 
    g_force = np.abs(g_force) # Magnitude
    g_force += np.random.normal(0, 0.2, num_steps)
    
    # Create "Traction Loss" (Snap Oversteer)
    # Sudden G-spike
    g_force[500:510] = 5.5 + np.random.normal(0, 0.5, 10)

    # 4. Throttle (0-100%)
    throttle = (speed_kmh / 320) * 100
    
    df = pd.DataFrame({
        'Timestamp': times,
        'Speed_kmh': speed_kmh,
        'Engine_RPM': rpm,
        'Lateral_G': g_force,
        'Throttle_Pct': throttle,
        'Car_ID': 'HAM-44'
    })
    
    df.to_csv(filename, index=False)
    print(f"Generated {filename}")

if __name__ == "__main__":
    generate_race_log()
