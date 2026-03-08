import { useState } from 'react'
import { useQuery } from 'react-query'
import { prosumerAPI } from '../../services/api'
import SimulationEditHouseModal from './SimulationEditHouseModal'

function HouseCard({ house, isSelected, onSelect, liveMetrics, onEdit }) {
  const { data: stats } = useQuery(
    ['prosumerStats', house.id],
    () => prosumerAPI.getStats(house.id),
    { refetchOnWindowFocus: true, staleTime: 60000 }
  )

  const live = liveMetrics

  return (
    <div
      className={`bg-white rounded-lg shadow p-4 transition-all ${isSelected ? 'ring-2 ring-primary-500 border-primary-500' : 'hover:shadow-md'
        }`}
    >
      <div className="flex items-center justify-between cursor-pointer" onClick={() => onSelect(house.id)}>
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900">{house.username || `House ${house.id}`}</h3>
          <p className="text-sm text-gray-500 truncate">{house.house_address}</p>
        </div>
        <div
          className={`w-3 h-3 rounded-full ${house.is_active ? 'bg-green-500' : 'bg-gray-400'}`}
          title={house.is_active ? 'Active' : 'Inactive'}
        />
      </div>

      {/* Live simulation metrics (current timestep) */}
      {live && (
        <div className="mt-4 grid grid-cols-2 gap-2 text-sm">
          <div>
            <p className="text-gray-600">Generated</p>
            <p className="font-semibold text-green-600">
              {parseFloat(live.energy_generated ?? 0).toFixed(2)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Consumed</p>
            <p className="font-semibold text-orange-600">
              {parseFloat(live.energy_consumed ?? 0).toFixed(2)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Surplus</p>
            <p className="font-semibold text-gray-800">
              {parseFloat(live.energy_surplus ?? 0).toFixed(2)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Battery</p>
            <p className="font-semibold text-blue-600">
              {parseFloat(live.battery_level ?? 0).toFixed(2)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Exported</p>
            <p className="font-semibold text-emerald-600">
              {parseFloat(live.exported_to_grid ?? 0).toFixed(2)} kWh
            </p>
          </div>
          <div>
            <p className="text-gray-600">Imported</p>
            <p className="font-semibold text-purple-600">
              {parseFloat(live.imported_from_grid ?? 0).toFixed(2)} kWh
            </p>
          </div>
        </div>
      )}

      {/* Fallback to DB stats when live state not yet loaded */}
      {!live && stats && (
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

      {onEdit && (
        <button
          type="button"
          onClick={(e) => { e.stopPropagation(); onEdit(house) }}
          className="mt-3 w-full px-3 py-1.5 text-sm font-medium text-primary-600 border border-primary-500 rounded-md hover:bg-primary-50"
        >
          Edit simulation
        </button>
      )}
    </div>
  )
}

function HouseList({ prosumers, selectedHouseId, onSelectHouse, loading, liveHouses = [], onEditHouse }) {
  const [editHouse, setEditHouse] = useState(null)
  const editHouseLive = editHouse
    ? liveHouses.find((h) => h.house_id === editHouse.id)
    : null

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
            liveMetrics={liveHouses.find((h) => h.house_id === house.id)}
            onEdit={onEditHouse != null ? setEditHouse : undefined}
          />
        ))}
      </div>
      <SimulationEditHouseModal
        isOpen={editHouse != null}
        onClose={() => setEditHouse(null)}
        house={editHouse}
        liveMetrics={editHouseLive}
        onSuccess={() => setEditHouse(null)}
      />
    </div>
  )
}

export default HouseList

