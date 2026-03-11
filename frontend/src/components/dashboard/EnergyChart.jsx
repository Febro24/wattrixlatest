import { useMemo } from 'react'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'
import { format, parseISO } from 'date-fns'
import { useTheme } from '../../context/ThemeContext'

function EnergyChart({ data, loading, timeRange, onTimeRangeChange }) {
  const { theme } = useTheme()
  const isDark = theme === 'dark'

  const chartData = useMemo(() => {
    if (!data || data.length === 0) return []

    return [...data].reverse().map((item) => {
      const date = parseISO(item.timestamp)
      // Format time: HH:mm for single day, MMM dd for multiple days
      const is7d = timeRange === '7d'

      return {
        time: is7d ? format(date, 'HH:mm') : format(date, 'MMM dd'),
        dateLabel: format(date, 'MMM dd'),
        fullTime: format(date, 'MMM dd, HH:mm'),
        timestamp: item.timestamp,
        generated: parseFloat(item.energy_generated || 0),
        consumed: parseFloat(item.energy_consumed || 0),
        surplus: Math.max(0, parseFloat(item.energy_surplus || 0)),
      }
    })
  }, [data, timeRange])

  const timeRangeOptions = [
    { value: '7d', label: '7D' },
    { value: '30d', label: '30D' },
    { value: '90d', label: '90D' },
  ]

  if (loading) {
    return (
      <div className="glass-card p-8 border-none min-h-[400px] flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-primary-500/20 border-t-primary-500 rounded-full animate-spin" />
          <p className="text-slate-500 font-bold uppercase tracking-widest text-xs">Computing Trends...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="glass-card p-8 border-none group">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
        <div>
          <h2 className="text-xl font-black text-slate-900 dark:text-white flex items-center transition-colors">
            <span className="w-2 h-2 rounded-full bg-primary-500 mr-3 shadow-[0_0_8px_rgba(16,185,129,0.8)]"></span>
            Energy Dynamics
          </h2>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mt-1">Real-time throughput analysis</p>
        </div>
        <div className="flex bg-black/5 dark:bg-white/5 p-1 rounded-xl border border-black/5 dark:border-white/5 transition-colors">
          {timeRangeOptions.map((option) => (
            <button
              key={option.value}
              onClick={() => onTimeRangeChange(option.value)}
              className={`px-4 py-1.5 text-[10px] font-black rounded-lg transition-all uppercase tracking-widest ${timeRange === option.value
                ? 'bg-primary-500 text-white shadow-lg shadow-primary-500/20'
                : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-300'
                }`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      <div className="h-[400px] w-full">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="colorGen" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke={isDark ? "rgba(255,255,255,0.03)" : "rgba(0,0,0,0.05)"} vertical={false} />
              <XAxis
                dataKey="time"
                stroke={isDark ? "rgba(255,255,255,0.2)" : "rgba(0,0,0,0.3)"}
                fontSize={10}
                fontWeight={700}
                tickLine={false}
                axisLine={false}
                dy={10}
                interval="preserveStartEnd"
                minTickGap={40}
              />
              <YAxis
                stroke={isDark ? "rgba(255,255,255,0.2)" : "rgba(0,0,0,0.3)"}
                fontSize={10}
                fontWeight={700}
                tickLine={false}
                axisLine={false}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: isDark ? 'rgba(15, 23, 42, 0.9)' : '#ffffff',
                  border: isDark ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.1)',
                  borderRadius: '12px',
                  backdropFilter: 'blur(8px)',
                  boxShadow: '0 20px 25px -5px rgb(0 0 0 / 0.1)'
                }}

                itemStyle={{ fontSize: '11px', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.05em' }}
                labelStyle={{ color: '#94a3b8', fontSize: '10px', marginBottom: '8px', fontWeight: 700 }}
                labelFormatter={(label, items) => items[0]?.payload?.fullTime}
              />
              <Legend
                verticalAlign="top"
                align="right"
                iconType="circle"
                wrapperStyle={{ paddingBottom: '30px', fontSize: '10px', fontWeight: 900, textTransform: 'uppercase', letterSpacing: '0.1em' }}
              />
              <Line
                type="monotone"
                dataKey="generated"
                stroke="#10b981"
                strokeWidth={4}
                name="Generated"
                dot={false}
                activeDot={{ r: 6, strokeWidth: 0, fill: '#10b981' }}
              />
              <Line
                type="monotone"
                dataKey="consumed"
                stroke="#f59e0b"
                strokeWidth={4}
                name="Consumed"
                dot={false}
                activeDot={{ r: 6, strokeWidth: 0, fill: '#f59e0b' }}
              />
              <Line
                type="monotone"
                dataKey="surplus"
                stroke="#3b82f6"
                strokeWidth={2}
                name="Market Surplus"
                strokeDasharray="6 6"
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-full flex flex-col items-center justify-center text-slate-600 bg-white/5 rounded-3xl border border-dashed border-white/5">
            <span className="text-4xl mb-3 opacity-20">📊</span>
            <p className="text-xs font-bold uppercase tracking-widest">No spectral data detected</p>
          </div>
        )}
      </div>
    </div>
  )
}


export default EnergyChart

