import { useQuery } from 'react-query'
import { prosumerAPI } from '../../services/api'

function EnergyOverview({ house, houseId }) {
  // NOTE: Removed fixed refetchInterval - stats refresh on window focus or after mutations
  const { data: stats, isLoading } = useQuery(
    ['prosumerStats', houseId],
    () => prosumerAPI.getStats(houseId),
    {
      enabled: !!houseId,
      refetchOnWindowFocus: true,
      staleTime: 60000, // Consider data fresh for 60 seconds
    }
  )

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-gray-200 rounded w-1/3"></div>
          <div className="h-32 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  const totalGenerated = parseFloat(stats?.total_energy_generated || 0)
  const totalConsumed = parseFloat(stats?.total_energy_consumed || 0)
  const totalSold = parseFloat(stats?.total_energy_sold || 0)
  const totalBought = parseFloat(stats?.total_energy_bought || 0)
  const energyBalance = parseFloat(stats?.energy_balance || 0)
  const netEnergy = totalGenerated - totalConsumed
  const selfSufficiency = stats?.self_sufficiency || 0

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold text-gray-900 mb-4">
        {house?.username || `House ${houseId}`} - Energy Overview
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Generation vs Consumption */}
        <div>
          <h3 className="text-sm font-medium text-gray-600 mb-3">
            Generation vs Consumption
          </h3>
          <div className="space-y-3">
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-600">Generated</span>
                <span className="font-semibold text-green-600">
                  {totalGenerated.toFixed(2)} kWh
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-4">
                <div
                  className="bg-green-500 h-4 rounded-full"
                  style={{
                    width: `${Math.min((totalGenerated / Math.max(totalConsumed, 1)) * 100, 100)}%`,
                  }}
                />
              </div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-600">Consumed</span>
                <span className="font-semibold text-orange-600">
                  {totalConsumed.toFixed(2)} kWh
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-4">
                <div
                  className="bg-orange-500 h-4 rounded-full"
                  style={{ width: '100%' }}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Trading Stats */}
        <div>
          <h3 className="text-sm font-medium text-gray-600 mb-3">
            Trading Statistics
          </h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3 bg-blue-50 rounded">
              <span className="text-sm text-gray-700">Energy Sold</span>
              <span className="text-lg font-bold text-blue-600">
                {totalSold.toFixed(2)} kWh
              </span>
            </div>
            <div className="flex justify-between items-center p-3 bg-purple-50 rounded">
              <span className="text-sm text-gray-700">Energy Bought</span>
              <span className="text-lg font-bold text-purple-600">
                {totalBought.toFixed(2)} kWh
              </span>
            </div>
            <div className="flex justify-between items-center p-3 bg-indigo-50 rounded">
              <span className="text-sm text-gray-700">Energy Balance</span>
              <span className="text-lg font-bold text-indigo-600">
                {energyBalance.toFixed(2)} kWh
              </span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded">
              <span className="text-sm text-gray-700">Net Export</span>
              <span
                className={`text-lg font-bold ${netEnergy >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}
              >
                {netEnergy.toFixed(2)} kWh
              </span>
            </div>
            <div className="flex justify-between items-center p-3 bg-emerald-50 rounded">
              <span className="text-sm text-gray-700">Self-Sufficiency</span>
              <span className="text-lg font-bold text-emerald-600">
                {selfSufficiency.toFixed(1)}%
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default EnergyOverview

