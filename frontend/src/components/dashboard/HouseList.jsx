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
      onClick={() => onSelect(house.id)}
      className={`glass-card p-5 transition-all cursor-pointer relative overflow-hidden group ${isSelected
        ? 'ring-2 ring-primary-500 bg-primary-500/10 dark:bg-primary-500/5 shadow-lg shadow-primary-500/20'
        : 'hover:bg-black/5 dark:hover:bg-white/10'
        }`}
    >
      {isSelected && (
        <div className="absolute top-0 right-0 w-24 h-24 bg-primary-500/10 blur-2xl -mr-12 -mt-12 rounded-full" />
      )}

      <div className="flex items-center justify-between mb-4 relative z-10">
        <div className="flex-1">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors uppercase tracking-tight">
            {house.username || `House ${house.id}`}
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 font-medium truncate max-w-[180px]">{house.house_address}</p>
        </div>
        <div
          className={`w-2.5 h-2.5 rounded-full ring-4 ${house.is_active
            ? 'bg-emerald-500 ring-emerald-500/20 animate-pulse'
            : 'bg-slate-600 ring-slate-600/20'
            }`}
          title={house.is_active ? 'Active' : 'Inactive'}
        />
      </div>

      {/* Live simulation metrics (current timestep) */}
      <div className="grid grid-cols-2 gap-3 relative z-10">
        {[
          { label: 'Generated', value: live ? live.energy_generated : (stats?.total_energy_generated || 0), color: 'text-emerald-400', suffix: 'kWh' },
          { label: 'Consumed', value: live ? live.energy_consumed : (stats?.total_energy_consumed || 0), color: 'text-amber-400', suffix: 'kWh' },
          { label: 'Battery', value: live ? live.battery_level : 0, color: 'text-sky-400', suffix: 'kWh' },
          { label: 'Surplus', value: live ? live.energy_surplus : 0, color: 'text-indigo-400', suffix: 'kWh' }
        ].map((item, i) => (
          <div key={i} className="bg-black/5 dark:bg-white/5 rounded-xl p-2.5 border border-black/5 dark:border-white/5">
            <p className="text-[10px] font-bold text-slate-600 dark:text-slate-500 uppercase tracking-widest">{item.label}</p>
            <p className={`text-sm font-bold ${item.color}`}>
              {parseFloat(item.value ?? 0).toFixed(2)} <span className="text-[10px] opacity-60 font-medium">{item.suffix}</span>
            </p>
          </div>
        ))}
      </div>

      {onEdit && (
        <button
          type="button"
          onClick={(e) => { e.stopPropagation(); onEdit(house) }}
          className="mt-4 w-full py-2.5 text-xs font-bold text-slate-900 dark:text-white glass hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10 shadow-sm"
        >
          Adjust Parameters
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
      <div className="glass-card p-6 border-none">
        <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-6 flex items-center">
          <span className="w-2 h-2 rounded-full bg-primary-500 mr-3"></span>
          Smart Houses
        </h2>
        <div className="space-y-4">
          {[1, 2].map((i) => (
            <div key={i} className="h-32 glass rounded-2xl animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="glass-card p-6 border-none">
      <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-6 flex items-center">
        <span className="w-2 h-2 rounded-full bg-primary-500 mr-3"></span>
        Smart Houses
      </h2>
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

