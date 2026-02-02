import React from 'react';
import { LineChart, Line, ResponsiveContainer, YAxis, Tooltip, AreaChart, Area } from 'recharts';

const TelemetryChart = ({ data, compact }) => {
    if (!data || data.length === 0) return null;

    return (
        <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
                <defs>
                    <linearGradient id="sectorGradient" x1="0" y1="0" x2="1" y2="0">
                        <stop offset="33%" stopColor="#d946ef" /> {/* Fuchsia Purple */}
                        <stop offset="66%" stopColor="#22c55e" /> {/* Vivid Green */}
                        <stop offset="100%" stopColor="#eab308" /> {/* Yellow */}
                    </linearGradient>
                    <linearGradient id="fillGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#d946ef" stopOpacity={0.2} />
                        <stop offset="95%" stopColor="#d946ef" stopOpacity={0} />
                    </linearGradient>
                </defs>

                <YAxis domain={['auto', 'auto']} hide={true} />

                <Tooltip
                    contentStyle={{ backgroundColor: 'rgba(0,0,0,0.8)', borderColor: '#333', borderRadius: '12px', backdropFilter: 'blur(10px)' }}
                    itemStyle={{ color: '#fff', fontFamily: 'JetBrains Mono' }}
                    cursor={{ stroke: '#fff', strokeWidth: 1, strokeDasharray: '4 4' }}
                />

                <Area
                    type="monotone"
                    dataKey="Speed_kmh"
                    stroke="url(#sectorGradient)"
                    strokeWidth={4}
                    fill="url(#fillGradient)"
                    animationDuration={2000}
                    style={{ filter: 'drop-shadow(0 0 10px rgba(217, 70, 239, 0.3))' }}
                />
            </AreaChart>
        </ResponsiveContainer>
    );
};

export default TelemetryChart;
