import pandas as pd
import numpy as np
import datetime

def generate_flight_log(filename="maglev_flight_log.csv", duration_seconds=60):
    # Time steps
    dt = 0.05 # 20 Hz
    num_steps = int(duration_seconds / dt)
    start_time = datetime.datetime.now()
    times = [start_time + datetime.timedelta(seconds=i*dt) for i in range(num_steps)]
    
    # Generate Data
    # Levitation Height: Target 15mm, with some wobble
    base_height = 15.0
    wobble = np.random.normal(0, 0.5, num_steps)
    gap_distance = base_height + wobble
    
    # Create a "Critical" event (dip below 5mm)
    gap_distance[200:220] = 4.5 + np.random.normal(0, 0.2, 20)
    
    # Vertical Velocity: derivative of height roughly (noise added)
    velocity = np.diff(gap_distance, prepend=gap_distance[0])
    # Create an "Unstable" event (high wobble)
    velocity[400:450] += np.random.normal(0, 2.0, 50)
    
    # Magnet Current: Correlated with Gap (inverse) + noise
    # Lower gap -> Higher current needed to push up
    magnet_current = 100 + (15 - gap_distance) * 5 + np.random.normal(0, 1, num_steps)
    
    df = pd.DataFrame({
        'Timestamp': times,
        'Gap_Distance_mm': gap_distance,
        'Magnet_Current_Amps': magnet_current,
        'Vertical_Velocity_ms': velocity,
        'Pod_ID': 'POD-X1'
    })
    
    df.to_csv(filename, index=False)
    print(f"Generated {filename}")

if __name__ == "__main__":
    generate_flight_log()
