import { useQuery } from 'react-query'
import { prosumerAPI } from '../../services/api'

function EnergyOverview({ house, houseId }) {
  const { data: stats, isLoading } = useQuery(
    ['prosumerStats', houseId],
    () => prosumerAPI.getStats(houseId),
    {
      enabled: !!houseId,
      refetchOnWindowFocus: true,
      staleTime: 60000,
    }
  )

  if (isLoading) {
    return (
      <div className="glass-card p-6 border-none animate-pulse">
        <div className="h-8 glass rounded-xl w-1/3 mb-6"></div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="h-48 glass rounded-2xl"></div>
          <div className="h-48 glass rounded-2xl"></div>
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
  const co2Saved = parseFloat(stats?.total_co2_saved || 0)
  const totalEarnings = parseFloat(stats?.total_earnings_tokens || 0)
  const activeListings = stats?.active_listings || 0
  const recentGenerated = parseFloat(stats?.recent_generated || 0)
  const recentConsumed = parseFloat(stats?.recent_consumed || 0)
  const currentSoldKwh = parseFloat(stats?.current_sold_kwh || 0)
  const currentBoughtKwh = parseFloat(stats?.current_bought_kwh || 0)

  return (
    <div className="glass-card p-8 border-none relative overflow-hidden">
      <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary-500 via-sky-500 to-indigo-500 opacity-50" />

      <div className="flex flex-col md:flex-row md:items-center justify-between mb-10 gap-4">
        <div>
          <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight flex items-center transition-colors">
            <span className="w-3 h-3 rounded-full bg-primary-500 mr-3 shadow-[0_0_12px_rgba(16,185,129,0.8)]"></span>
            {house?.username || `House ${houseId}`} Insights
          </h2>
          <p className="text-slate-500 dark:text-slate-400 text-sm font-medium mt-1">Live performance and trading metrics from your energy assets.</p>
        </div>
        <div className="flex -space-x-2">
          {[1, 2, 3].map(i => (
            <div key={i} className="w-10 h-10 rounded-full border-2 border-white dark:border-slate-900 bg-slate-100 dark:bg-slate-800 flex items-center justify-center text-xs font-bold text-slate-500 dark:text-slate-400 shadow-sm transition-colors">
              {String.fromCharCode(64 + i)}
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
        {/* Generation vs Consumption */}
        <div className="space-y-8">
          <div className="flex items-center space-x-2 text-slate-500 dark:text-slate-400">
            <span className="text-xs font-black uppercase tracking-widest">Efficiency Balance</span>
            <div className="h-px flex-1 bg-black/5 dark:bg-white/5"></div>
          </div>

          <div className="space-y-10">
            <div className="relative">
              <div className="flex justify-between items-end mb-3">
                <div className="flex flex-col">
                  <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Generation</span>
                  <span className="text-xl font-black text-emerald-400">{totalGenerated.toFixed(1)} <span className="text-xs opacity-60 font-medium">kWh</span></span>
                </div>
                <span className="text-[10px] text-slate-500 dark:text-slate-400 font-bold bg-black/5 dark:bg-white/5 px-2 py-1 rounded-lg border border-black/5 dark:border-white/5">
                  30d: {recentGenerated.toFixed(1)} kWh
                </span>
              </div>
              <div className="w-full bg-slate-200 dark:bg-slate-800/50 rounded-full h-3 overflow-hidden ring-1 ring-black/5 dark:ring-white/5">
                <div
                  className="bg-gradient-to-r from-emerald-600 to-emerald-400 h-full rounded-full transition-all duration-1000 shadow-[0_0_12px_rgba(16,185,129,0.4)]"
                  style={{
                    width: `${Math.min((totalGenerated / Math.max(totalConsumed, 1)) * 100, 100)}%`,
                  }}
                />
              </div>
            </div>

            <div className="relative">
              <div className="flex justify-between items-end mb-3">
                <div className="flex flex-col">
                  <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Consumption</span>
                  <span className="text-xl font-black text-amber-400">{totalConsumed.toFixed(1)} <span className="text-xs opacity-60 font-medium">kWh</span></span>
                </div>
                <span className="text-[10px] text-slate-500 dark:text-slate-400 font-bold bg-black/5 dark:bg-white/5 px-2 py-1 rounded-lg border border-black/5 dark:border-white/5">
                  30d: {recentConsumed.toFixed(1)} kWh
                </span>
              </div>
              <div className="w-full bg-slate-200 dark:bg-slate-800/50 rounded-full h-3 overflow-hidden ring-1 ring-black/5 dark:ring-white/5">
                <div
                  className="bg-gradient-to-r from-amber-600 to-amber-400 h-full rounded-full transition-all duration-1000 shadow-[0_0_12px_rgba(245,158,11,0.4)]"
                  style={{ width: '85%' }}
                />
              </div>
            </div>
          </div>

          <div className="bg-primary-500/10 rounded-2xl p-4 border border-primary-500/20 flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-xl bg-primary-500/20 flex items-center justify-center text-xl">🌱</div>
              <div>
                <p className="text-xs font-black text-primary-400 uppercase tracking-tight">Environmental Impact</p>
                <p className="text-[10px] text-primary-500/70 font-medium">{co2Saved.toFixed(2)}kg CO₂ suppressed</p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-lg font-black text-slate-900 dark:text-white">{(totalGenerated * 0.716).toFixed(1)}</p>
              <p className="text-[8px] text-slate-500 font-bold uppercase tracking-widest">Units Saved</p>
            </div>
          </div>
        </div>

        {/* Trading Stats */}
        <div className="grid grid-cols-2 gap-4">
          {[
            { label: 'Energy Sold', value: totalSold, unit: 'kWh', color: 'text-sky-600 dark:text-sky-400', icon: '↗️', sub: `${currentSoldKwh.toFixed(1)} 30d` },
            { label: 'Energy Bought', value: totalBought, unit: 'kWh', color: 'text-rose-600 dark:text-rose-400', icon: '↙️', sub: `${currentBoughtKwh.toFixed(1)} 30d` },
            { label: 'Market Balance', value: energyBalance, unit: 'kWh', color: 'text-indigo-600 dark:text-indigo-400', icon: '⚖️', sub: 'Net surplus' },
            { label: 'Net Export', value: netEnergy, unit: 'kWh', color: netEnergy >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400', icon: '🌍', sub: 'To grid' },
            { label: 'Active Trade', value: activeListings, unit: 'Listings', color: 'text-primary-600 dark:text-primary-400', icon: '💎', sub: 'In market' },
            { label: 'Total Revenue', value: totalEarnings, unit: 'Tokens', color: 'text-amber-600 dark:text-amber-400', icon: '💰', sub: 'All time' }
          ].map((stat, i) => (
            <div key={i} className="bg-black/5 dark:bg-white/5 rounded-2xl p-4 border border-black/5 dark:border-white/5 hover:bg-black/10 dark:hover:bg-white/10 transition-all group">
              <div className="flex justify-between items-start mb-3">
                <div className="p-2 bg-black/5 dark:bg-white/5 rounded-lg text-sm border border-black/5 dark:border-white/5 group-hover:scale-110 transition-transform">{stat.icon}</div>
                <span className="text-[10px] font-bold text-slate-500 dark:text-slate-600 uppercase tracking-widest">{stat.unit}</span>
              </div>
              <p className="text-[10px] font-bold text-slate-600 dark:text-slate-500 uppercase tracking-widest mb-1">{stat.label}</p>
              <p className={`text-lg font-black ${stat.color}`}>{parseFloat(stat.value || 0).toFixed(1)}</p>
              <p className="text-[9px] text-slate-500 dark:text-slate-600 font-bold mt-1 opacity-0 group-hover:opacity-100 transition-opacity">● {stat.sub}</p>
            </div>
          ))}
        </div>

      </div>
    </div>
  )
}


export default EnergyOverview
