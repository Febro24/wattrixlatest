import { useQuery } from 'react-query'
import { prosumerAPI } from '../../services/api'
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

function EnergyForecast({ prosumerId }) {
  const { theme } = useTheme()
  const isDark = theme === 'dark'

  const { data, isLoading } = useQuery(
    ['forecast', prosumerId],
    () => prosumerAPI.getForecast(prosumerId, 24),
    {
      enabled: !!prosumerId,
      refetchOnWindowFocus: true,
      refetchInterval: 30000, // poll every 30s for near-real-time updates
      staleTime: 15000, // keep UI responsive while polling
    }
  )

  if (isLoading) {
    return (
      <div className="bg-transparent">
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-black/5 dark:bg-white/5 rounded-xl w-1/3"></div>
          <div className="h-64 bg-black/5 dark:bg-white/5 rounded-2xl"></div>
        </div>
      </div>
    )
  }

  if (!data || !data.forecast) {
    return (
      <div className="bg-transparent text-center py-8">
        <p className="text-sm font-bold text-slate-500 uppercase tracking-widest">
          {data?.error || 'Neural forecast data unavailable'}
        </p>
      </div>
    )
  }

  const forecast = data.forecast
  const chartData = forecast.timestamp.map((ts, idx) => ({
    time: format(parseISO(ts), 'HH:mm'),
    timestamp: ts,
    predicted_generation: parseFloat(forecast.predicted_generation[idx] || 0),
    predicted_consumption: parseFloat(forecast.predicted_consumption[idx] || 0),
    predicted_surplus: parseFloat(forecast.predicted_surplus[idx] || 0),
  }))

  const summary = data.summary || {}

  return (
    <div className="bg-transparent">
      <div className="flex justify-between items-center mb-10">
        <div>
          <p className="text-[10px] font-black text-primary-500 uppercase tracking-[0.2em] mb-1">
            {data.forecast_type === 'ai_model'
              ? 'LSTM Neural Engine'
              : data.forecast_type === 'realtime_regression'
                ? 'Realtime Regression Engine'
                : data.forecast_type === 'profile_fallback'
                  ? 'Profile Fallback'
                  : 'Statistical Model'}
          </p>
          <h2 className="text-xl font-black text-slate-900 dark:text-white uppercase tracking-tight flex items-center">
            <span className="w-1.5 h-6 bg-sky-500 rounded-full mr-3"></span>
            24H Projection
          </h2>
        </div>
        <div className="text-right bg-black/5 dark:bg-white/5 px-4 py-2 rounded-2xl border border-black/5 dark:border-white/5">
          <div className="text-[10px] text-slate-500 uppercase font-black tracking-widest">Avg Surplus</div>
          <div className={`text-lg font-black ${summary.avg_surplus >= 0 ? 'text-emerald-500' : 'text-rose-500'
            }`}>
            {summary.avg_surplus?.toFixed(2) || '0.00'} <span className="text-xs font-medium opacity-60">kWh</span>
          </div>
        </div>
      </div>

      <div className="h-[300px] w-full mb-8">
        {chartData.length > 0 && (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData} margin={{ top: 0, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={isDark ? "rgba(255,255,255,0.03)" : "rgba(0,0,0,0.05)"} vertical={false} />
              <XAxis
                dataKey="time"
                stroke={isDark ? "rgba(255,255,255,0.2)" : "rgba(0,0,0,0.3)"}
                fontSize={10}
                fontWeight={700}
                tickLine={false}
                axisLine={false}
                dy={10}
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
                itemStyle={{ fontSize: '10px', fontWeight: 800, textTransform: 'uppercase' }}
                labelStyle={{ color: '#94a3b8', fontSize: '10px', fontWeight: 700, marginBottom: '4px' }}
              />
              <Legend verticalAlign="top" align="right" wrapperStyle={{ paddingBottom: '20px', fontSize: '9px', fontWeight: 900, textTransform: 'uppercase' }} />
              <Line
                type="monotone"
                dataKey="predicted_generation"
                stroke="#10b981"
                strokeWidth={3}
                name="Gen"
                dot={false}
                activeDot={{ r: 4, strokeWidth: 0 }}
              />
              <Line
                type="monotone"
                dataKey="predicted_consumption"
                stroke="#f59e0b"
                strokeWidth={3}
                name="Cons"
                dot={false}
                activeDot={{ r: 4, strokeWidth: 0 }}
              />
              <Line
                type="monotone"
                dataKey="predicted_surplus"
                stroke="#3b82f6"
                strokeWidth={2}
                name="Surplus"
                strokeDasharray="4 4"
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>

      {summary && (
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: 'Avg Gen', value: summary.avg_generation, color: 'text-emerald-500', bg: 'bg-emerald-500/10' },
            { label: 'Avg Cons', value: summary.avg_consumption, color: 'text-amber-500', bg: 'bg-amber-500/10' },
            { label: 'Avg Net', value: summary.avg_surplus, color: summary.avg_surplus >= 0 ? 'text-emerald-500' : 'text-rose-500', bg: 'bg-blue-500/10' }
          ].map((item, i) => (
            <div key={i} className={`${item.bg} rounded-2xl p-5 border border-black/5 dark:border-white/5 transition-colors`}>
              <div className="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-black tracking-widest mb-2">{item.label}</div>
              <div className={`text-xl font-black ${item.color}`}>
                {item.value?.toFixed(1)} <span className="text-xs opacity-60 font-medium">kWh</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default EnergyForecast
