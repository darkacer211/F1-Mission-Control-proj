import React, { useState, useEffect, useRef } from 'react';
import FlightUploader from './components/FlightUploader';
import TelemetryChart from './components/TelemetryChart';
import { Radio, Zap, Crosshair } from 'lucide-react';

const useSmoothValue = (value, duration = 150) => {
  const [displayValue, setDisplayValue] = useState(value);
  useEffect(() => {
    let start = displayValue;
    let end = value;
    let startTime = performance.now();
    const animate = (t) => {
      const progress = Math.min((t - startTime) / duration, 1);
      const ease = 1 - Math.pow(1 - progress, 3);
      setDisplayValue(start + (end - start) * ease);
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  }, [value]);
  return displayValue;
};

// --- COMPONENTS ---

// 1. Speed Module (Massive Tabular Numeral)
const SpeedModule = ({ value }) => {
  const smoothValue = useSmoothValue(value);
  const radius = 120;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (0.75 * smoothValue / 400) * circumference;

  return (
    <div className="relative flex flex-col items-center justify-center h-full w-full">
      <svg className="w-80 h-80 transform rotate-[135deg]">
        <circle cx="160" cy="160" r={radius} stroke="#151515" strokeWidth="8" fill="none" strokeDasharray={circumference} strokeDashoffset={circumference * 0.25} strokeLinecap="round" />
        <circle cx="160" cy="160" r={radius} stroke="#00F0FF" strokeWidth="8" fill="none"
          strokeDasharray={circumference} strokeDashoffset={offset} strokeLinecap="round"
          className="filter drop-shadow-[0_0_8px_rgba(0,240,255,0.6)] transition-all duration-75 ease-linear opacity-90" />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center pt-8">
        <span className="text-8xl font-display font-bold text-white tabular-nums tracking-tighter text-bloom">{smoothValue.toFixed(0)}</span>
        <span className="text-xs font-technical text-gray-500 uppercase tracking-widest mt-2">KPH // VELOCITY</span>

        {/* Semantic Delta */}
        <div className="mt-6 flex items-center gap-2 px-3 py-1 bg-white/5 rounded text-xs font-terminal">
          <span className="text-[#00FF41]">▲ 0.124</span> {/* Hardcoded for visual spec */}
          <span className="text-gray-500">DELTA</span>
        </div>
      </div>
    </div>
  );
};

// 2. G-Force Vector Map (2D Plotter)
const GForcePlotter = ({ lat, long }) => {
  // Keep a history for the "comet tail"
  const [history, setHistory] = useState([]);

  useEffect(() => {
    setHistory(prev => {
      const newPoint = { x: lat, y: long, id: Date.now() };
      // Keep last 30 points (~1.5s at 20 updates/sec roughly)
      return [...prev.slice(-29), newPoint];
    });
  }, [lat, long]);

  const scale = 20; // 1g = 20px
  const center = 100; // 200x200 canvas centered

  return (
    <div className="relative w-full h-full flex flex-col items-center justify-center p-4">
      <h3 className="absolute top-4 left-4 text-[10px] font-technical uppercase text-gray-500 tracking-widest">G-Force Vector</h3>

      <div className="relative w-48 h-48 rounded-full border border-white/10 bg-[#080808] overflow-hidden">
        {/* Crosshairs */}
        <div className="absolute top-1/2 left-0 w-full h-px bg-white/10"></div>
        <div className="absolute left-1/2 top-0 h-full w-px bg-white/10"></div>
        <div className="absolute top-1/2 left-1/2 w-4 h-4 -ml-2 -mt-2 border border-white/20 rounded-full"></div>

        {/* Comet Tail */}
        <svg className="absolute inset-0 w-full h-full pointer-events-none">
          {history.map((pt, i) => {
            const opacity = (i / history.length);
            const x = center + (pt.x * scale);
            const y = center - (pt.y * scale); // Negative long G is usually braking (forward), dependent on sign convention. Assuming +Y is accel.
            return (
              <circle key={pt.id} cx={x} cy={y} r={2 + opacity * 3} fill="#00F0FF" fillOpacity={opacity * 0.5} />
            )
          })}
          {/* Current Head */}
          <circle cx={center + lat * scale} cy={center - long * scale} r="4" fill="white" className="filter drop-shadow-[0_0_5px_white]" />
        </svg>
      </div>

      <div className="flex w-full justify-between px-8 mt-4 font-terminal text-[10px] text-gray-400">
        <span>LAT: <span className="text-white tabular-nums">{lat.toFixed(2)}</span></span>
        <span>LON: <span className="text-white tabular-nums">{long.toFixed(2)}</span></span>
      </div>
    </div>
  );
};

// 3. Concentric Tire Rings
const TireWidget = ({ temp, surfaceTemp, label }) => {
  // Heatmap Logic: Blue (Cold) -> White (Opt) -> Gold (Hot)
  const getColor = (t) => {
    if (t < 85) return "#3366FF";
    if (t > 105) return "#FFCC00";
    return "#FFFFFF";
  }

  const coreColor = getColor(temp);
  const surfaceColor = getColor(surfaceTemp);

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-16 h-16 flex items-center justify-center">
        {/* Outer Ring (Surface) */}
        <svg className="absolute inset-0 w-full h-full animate-[spin_10s_linear_infinite]">
          <circle cx="32" cy="32" r="14" stroke={surfaceColor} strokeWidth="3" fill="none" strokeDasharray="4, 4" opacity="0.8" />
        </svg>
        {/* Inner Ring (Core) */}
        <div className="w-5 h-5 rounded-full border-2" style={{ borderColor: coreColor, backgroundColor: `${coreColor}20` }}></div>
      </div>
      <span className="text-[9px] font-technical uppercase text-gray-500 tracking-widest mt-1">{label}</span>
      <span className="text-xs font-terminal font-bold text-white tabular-nums">{temp}°</span>
    </div>
  )
}

function App() {
  const [flightData, setFlightData] = useState(null);

  const currentSpeed = flightData?.chart_data?.[flightData.chart_data.length - 1]?.Speed_kmh || 0;
  const currentRPM = flightData?.chart_data?.[flightData.chart_data.length - 1]?.Engine_RPM || 0;
  const currentLatG = flightData?.chart_data?.[flightData.chart_data.length - 1]?.Lateral_G || 0.0;
  // Simulating Longitudinal G (Braking/Accel)
  const throttle = flightData?.chart_data?.[flightData.chart_data.length - 1]?.Throttle_Pct || 0;
  const currentLongG = (throttle > 0 ? throttle / 100 : -1.5); // Simple logic

  const formattedRPM = useSmoothValue(currentRPM);

  const handleUploadSuccess = (data) => setFlightData(data);

  return (
    <div className="min-h-screen p-8 flex items-center justify-center">
      <div className="w-full max-w-[1440px]">

        {/* Top Status Bar */}
        <div className="flex justify-between items-end mb-6 border-b border-white/5 pb-2 px-2">
          <h1 className="text-2xl font-display font-bold tracking-tight text-white uppercase">Mission Control</h1>
          <div className="flex gap-6 font-terminal text-[10px] text-gray-500">
            <span className="flex items-center gap-2"><span className="w-1.5 h-1.5 bg-[#00FF41] rounded-full animate-pulse"></span> LIVE TELEMETRY</span>
            <span>DATA RATE: 500HZ</span>
            <span>LATENCY: 12MS</span>
          </div>
        </div>

        {/* 12-Column Grid */}
        <div className="grid grid-cols-12 gap-6 h-[720px]">

          {/* LEFT: SPEED & ENGINE (4 Cols) */}
          <div className="col-span-4 flex flex-col gap-6">
            <div className="h-[400px] glass-panel p-8">
              <SpeedModule value={currentSpeed} />
            </div>
            <div className="flex-1 glass-panel p-8 relative flex flex-col justify-center">
              <h3 className="absolute top-6 left-6 text-[10px] font-technical uppercase text-gray-500 tracking-widest">Engine Load</h3>
              {/* RPM Arc */}
              <span className="text-6xl font-display font-bold text-white tabular-nums text-bloom leading-none">{formattedRPM.toFixed(0)}</span>
              <span className="text-sm font-technical text-gray-500">RPM x1000</span>

              <div className="w-full h-3 bg-gray-900 rounded-full mt-6 overflow-hidden flex">
                {/* Non-linear gradient bar simulation */}
                <div className="h-full bg-gradient-to-r from-[#FF8A00] to-[#FF0000]" style={{ width: `${(formattedRPM / 15000) * 100}%` }}></div>
              </div>
            </div>
          </div>

          {/* CENTER: MAP & G-FORCE (5 Cols) */}
          <div className="col-span-5 flex flex-col gap-6">
            {/* Track Map / Trace */}
            <div className="h-[400px] glass-panel p-6 relative">
              <div className="absolute top-6 left-6 text-[10px] font-technical uppercase text-gray-500 tracking-widest">Chrono-Trace // Sector 2</div>
              <div className="w-full h-full">
                {flightData ? <TelemetryChart data={flightData.chart_data} compact={true} /> : <div className="h-full flex items-center justify-center text-gray-800 font-display text-4xl opacity-20">NO SIGNAL</div>}
              </div>
            </div>

            {/* G-Force & Tires */}
            <div className="flex-1 flex gap-6">
              <div className="w-1/2 glass-panel">
                <GForcePlotter lat={currentLatG} long={currentLongG} />
              </div>
              <div className="w-1/2 glass-panel p-6 flex flex-col items-center justify-center gap-4">
                <h3 className="w-full text-left text-[10px] font-technical uppercase text-gray-500 tracking-widest">Thermals</h3>
                <div className="flex gap-4">
                  <TireWidget temp={98} surfaceTemp={102} label="FL" />
                  <TireWidget temp={94} surfaceTemp={91} label="FR" />
                </div>
                <div className="flex gap-4">
                  <TireWidget temp={92} surfaceTemp={90} label="RL" />
                  <TireWidget temp={93} surfaceTemp={95} label="RR" />
                </div>
              </div>
            </div>
          </div>

          {/* RIGHT: COMMS (3 Cols) */}
          <div className="col-span-3 flex flex-col gap-6">
            <div className="flex-1 glass-panel p-6 flex flex-col relative overflow-hidden">
              <div className="flex items-center gap-2 mb-4">
                <span className="px-2 py-0.5 bg-[#BF61FB] text-black text-[9px] font-bold uppercase rounded-sm">Engineer</span>
                <span className="text-[10px] font-terminal text-gray-500">CH. 01</span>
              </div>
              <div className="font-terminal text-xs text-gray-300 space-y-4">
                <p><span className="text-gray-600">[14:02:11]</span> BOX affirmative.</p>
                <p><span className="text-gray-600">[14:02:05]</span> Switch to Mag 3.</p>
                <p><span className="text-gray-600">[14:01:45]</span> Gap behind is 2.5s.</p>
                <p className="opacity-50"><span className="text-gray-600">[14:01:10]</span> DRS enabled.</p>
              </div>
              {/* Fake Waveform */}
              <div className="mt-auto h-12 flex items-end gap-[2px] opacity-40">
                {[...Array(20)].map((_, i) => (
                  <div key={i} className="w-1 bg-[#BF61FB]" style={{ height: `${Math.random() * 100}%` }}></div>
                ))}
              </div>
            </div>
          </div>

        </div>

        {!flightData && (
          <div className="fixed bottom-0 left-0 w-full p-4 flex justify-center bg-gradient-to-t from-black to-transparent">
            <FlightUploader onUploadSuccess={handleUploadSuccess} />
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
