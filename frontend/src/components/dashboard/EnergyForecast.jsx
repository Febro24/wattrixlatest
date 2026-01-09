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

function EnergyForecast({ prosumerId }) {
  const { data, isLoading } = useQuery(
    ['forecast', prosumerId],
    () => prosumerAPI.getForecast(prosumerId, 24),
    {
      enabled: !!prosumerId,
      refetchOnWindowFocus: false, // Forecasts don't change frequently
      staleTime: 300000, // 5 minutes
    }
  )

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-gray-200 rounded w-1/3"></div>
          <div className="h-64 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  if (!data || !data.forecast) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">
          Energy Forecast
        </h2>
        <div className="text-center py-8 text-gray-500">
          {data?.error || 'No forecast data available'}
        </div>
      </div>
    )
  }

  const forecast = data.forecast
  const chartData = forecast.timestamp.map((ts, idx) => ({
    time: format(parseISO(ts), 'MMM dd HH:mm'),
    timestamp: ts,
    predicted_generation: parseFloat(forecast.predicted_generation[idx] || 0),
    predicted_consumption: parseFloat(forecast.predicted_consumption[idx] || 0),
    predicted_surplus: parseFloat(forecast.predicted_surplus[idx] || 0),
  }))

  const summary = data.summary || {}

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex justify-between items-center mb-4">
        <div>
          <h2 className="text-xl font-bold text-gray-900">
            Energy Forecast (Next 24 Hours)
          </h2>
          <p className="text-sm text-gray-500 mt-1">
            {data.forecast_type === 'ai_model' ? 'AI-Powered Forecast' : 'Simple Average Forecast'}
          </p>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-600">Avg Surplus</div>
          <div className={`text-lg font-bold ${
            summary.avg_surplus >= 0 ? 'text-green-600' : 'text-red-600'
          }`}>
            {summary.avg_surplus?.toFixed(2) || '0.00'} kWh
          </div>
        </div>
      </div>

      {chartData.length > 0 ? (
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="time"
              angle={-45}
              textAnchor="end"
              height={80}
              interval="preserveStartEnd"
            />
            <YAxis />
            <Tooltip
              contentStyle={{ backgroundColor: 'rgba(255, 255, 255, 0.95)' }}
            />
            <Legend />
            <Line
              type="monotone"
              dataKey="predicted_generation"
              stroke="#10b981"
              strokeWidth={2}
              name="Predicted Generation (kWh)"
              dot={false}
            />
            <Line
              type="monotone"
              dataKey="predicted_consumption"
              stroke="#f59e0b"
              strokeWidth={2}
              name="Predicted Consumption (kWh)"
              dot={false}
            />
            <Line
              type="monotone"
              dataKey="predicted_surplus"
              stroke="#3b82f6"
              strokeWidth={2}
              name="Predicted Surplus (kWh)"
              strokeDasharray="5 5"
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      ) : (
        <div className="h-64 flex items-center justify-center text-gray-500">
          No forecast data available
        </div>
      )}

      {summary && (
        <div className="mt-4 grid grid-cols-3 gap-4 text-sm">
          <div className="text-center p-3 bg-green-50 rounded">
            <div className="text-gray-600">Avg Generation</div>
            <div className="font-bold text-green-600">
              {summary.avg_generation?.toFixed(2) || '0.00'} kWh
            </div>
          </div>
          <div className="text-center p-3 bg-orange-50 rounded">
            <div className="text-gray-600">Avg Consumption</div>
            <div className="font-bold text-orange-600">
              {summary.avg_consumption?.toFixed(2) || '0.00'} kWh
            </div>
          </div>
          <div className="text-center p-3 bg-blue-50 rounded">
            <div className="text-gray-600">Avg Surplus</div>
            <div className={`font-bold ${
              summary.avg_surplus >= 0 ? 'text-green-600' : 'text-red-600'
            }`}>
              {summary.avg_surplus?.toFixed(2) || '0.00'} kWh
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default EnergyForecast
