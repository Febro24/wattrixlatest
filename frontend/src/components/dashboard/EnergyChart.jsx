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

function EnergyChart({ data, loading, timeRange, onTimeRangeChange }) {
  const chartData = useMemo(() => {
    if (!data || data.length === 0) return []

    return [...data].reverse().map((item) => ({
      time: format(parseISO(item.timestamp), 'MMM dd HH:mm'),
      timestamp: item.timestamp,
      generated: parseFloat(item.energy_generated || 0),
      consumed: parseFloat(item.energy_consumed || 0),
      surplus: Math.max(0, parseFloat(item.energy_surplus || 0)),
    }))
  }, [data])

  const timeRangeOptions = [
    { value: '7d', label: '7 Days' },
    { value: '30d', label: '30 Days' },
    { value: '90d', label: '90 Days' },
  ]

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="h-80 bg-gray-200 rounded animate-pulse"></div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-bold text-gray-900">Energy Trends</h2>
        <div className="flex space-x-2">
          {timeRangeOptions.map((option) => (
            <button
              key={option.value}
              onClick={() => onTimeRangeChange(option.value)}
              className={`px-3 py-1 text-sm rounded ${timeRange === option.value
                ? 'bg-primary-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      {chartData.length > 0 ? (
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="time"
              angle={-45}
              textAnchor="end"
              height={100}
              interval="preserveStartEnd"
            />
            <YAxis />
            <Tooltip
              contentStyle={{ backgroundColor: 'rgba(255, 255, 255, 0.95)' }}
            />
            <Legend />
            <Line
              type="monotone"
              dataKey="generated"
              stroke="#10b981"
              strokeWidth={2}
              name="Generated (kWh)"
              dot={false}
            />
            <Line
              type="monotone"
              dataKey="consumed"
              stroke="#f59e0b"
              strokeWidth={2}
              name="Consumed (kWh)"
              dot={false}
            />
            <Line
              type="monotone"
              dataKey="surplus"
              stroke="#3b82f6"
              strokeWidth={2}
              name="Surplus (kWh)"
              strokeDasharray="5 5"
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      ) : (
        <div className="h-80 flex items-center justify-center text-gray-500">
          No data available for the selected time range
        </div>
      )}
    </div>
  )
}

export default EnergyChart

