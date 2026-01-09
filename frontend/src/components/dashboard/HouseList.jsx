import { useQuery } from 'react-query'
import { prosumerAPI } from '../../services/api'

function HouseCard({ house, isSelected, onSelect }) {
  // NOTE: Removed fixed refetchInterval - stats refresh on window focus or after mutations
  const { data: stats } = useQuery(
    ['prosumerStats', house.id],
    () => prosumerAPI.getStats(house.id),
    {
      refetchOnWindowFocus: true,
      staleTime: 60000, // Consider data fresh for 60 seconds
    }
  )

  return (
    <div
      onClick={() => onSelect(house.id)}
      className={`bg-white rounded-lg shadow p-4 cursor-pointer transition-all ${
        isSelected
          ? 'ring-2 ring-primary-500 border-primary-500'
          : 'hover:shadow-md'
      }`}
    >
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900">
            House {house.id}
          </h3>
          <p className="text-sm text-gray-500 truncate">{house.house_address}</p>
        </div>
        <div
          className={`w-3 h-3 rounded-full ${
            house.is_active ? 'bg-green-500' : 'bg-gray-400'
          }`}
          title={house.is_active ? 'Active' : 'Inactive'}
        />
      </div>

      {stats && (
        <div className="mt-4 grid grid-cols-2 gap-2 text-sm">
          <div>
            <p className="text-gray-600">Generated</p>
            <p className="font-semibold text-green-600">
              {parseFloat(stats.total_energy_generated || 0).toFixed(1)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Consumed</p>
            <p className="font-semibold text-orange-600">
              {parseFloat(stats.total_energy_consumed || 0).toFixed(1)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Sold</p>
            <p className="font-semibold text-blue-600">
              {parseFloat(stats.total_energy_sold || 0).toFixed(1)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Bought</p>
            <p className="font-semibold text-purple-600">
              {parseFloat(stats.total_energy_bought || 0).toFixed(1)} kWh
            </p>
          </div>
        </div>
      )}
    </div>
  )
}

function HouseList({ prosumers, selectedHouseId, onSelectHouse, loading }) {
  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Houses</h2>
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-24 bg-gray-200 rounded animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold text-gray-900 mb-4">Smart Houses</h2>
      <div className="space-y-4">
        {prosumers.map((house) => (
          <HouseCard
            key={house.id}
            house={house}
            isSelected={house.id === selectedHouseId}
            onSelect={onSelectHouse}
          />
        ))}
      </div>
    </div>
  )
}

export default HouseList

