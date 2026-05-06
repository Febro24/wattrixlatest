import { useState, useMemo } from 'react'
import { useQuery } from 'react-query'
import { prosumerAPI } from '../../services/api'

function StatsCards({ prosumers }) {
  const [hoveredCard, setHoveredCard] = useState(null)

  // Get the current prosumer's ID
  const prosumerId = prosumers?.[0]?.id

  // Fetch real stats from the enhanced stats API
  const { data: statsData } = useQuery(
    ['prosumerStats', prosumerId],
    () => prosumerAPI.getStats(prosumerId),
    {
      enabled: !!prosumerId,
      refetchOnWindowFocus: true,
      staleTime: 30000,
    }
  )

  const stats = useMemo(() => {
    if (!statsData) {
      // Fallback to prosumer model data if stats endpoint hasn't loaded
      if (!prosumers || prosumers.length === 0) {
        return {
          totalGenerated: 0,
          totalConsumed: 0,
          co2Saved: 0,
          earnings: 0,
          genChange: 0,
          conChange: 0,
          co2Change: 0,
          earningsChange: 0,
        }
      }
      const p = prosumers[0]
      return {
        totalGenerated: parseFloat(p.total_energy_generated || 0),
        totalConsumed: parseFloat(p.total_energy_consumed || 0),
        co2Saved: parseFloat(p.total_energy_generated || 0) * 0.5,
        earnings: parseFloat(p.total_energy_sold || 0) * 0.1,
        genChange: 0,
        conChange: 0,
        co2Change: 0,
        earningsChange: 0,
      }
    }

    return {
      totalGenerated: statsData.total_energy_generated || 0,
      totalConsumed: statsData.total_energy_consumed || 0,
      co2Saved: statsData.total_co2_saved || 0,
      earnings: statsData.total_earnings_wei || 0,
      earningsTokens: statsData.total_earnings_tokens || 0,
      genChange: statsData.gen_change_pct || 0,
      conChange: statsData.con_change_pct || 0,
      co2Change: statsData.co2_change_pct || 0,
      earningsChange: statsData.earnings_change_pct || 0,
      earningsChangeWei: statsData.earnings_change_wei_pct || 0,
      // Breakdown details for tooltips
      recentGenerated: statsData.recent_generated || 0,
      recentConsumed: statsData.recent_consumed || 0,
      prevGenerated: statsData.prev_generated || 0,
      prevConsumed: statsData.prev_consumed || 0,
      currentCo2: statsData.current_co2_saved || 0,
      prevCo2: statsData.prev_co2_saved || 0,
      currentEarnings: statsData.current_earnings_wei || 0,
      prevEarnings: statsData.prev_earnings_wei || 0,
      currentSoldKwh: statsData.current_sold_kwh || 0,
      currentBoughtKwh: statsData.current_bought_kwh || 0,
      co2PerKwh: statsData.co2_per_kwh || 0.5,
      tokensPerKwh: statsData.tokens_per_kwh || 10.0,
      totalTransactions: statsData.total_transactions || 0,
      currentPeriodTransactions: statsData.current_period_transactions || 0,
      activeListings: statsData.active_listings || 0,
      recentTransactions: statsData.recent_transactions || [],
      // Excess Distribution
      currentExportedGrid: statsData.current_exported_grid || 0,
      currentImportedGrid: statsData.current_imported_grid || 0,
      currentBatteryStored: statsData.current_battery_stored || 0,
      currentBatteryUsed: statsData.current_battery_used || 0,
    }
  }, [prosumers, statsData])

  const formatChange = (value) => {
    if (value === 0) return { text: '0%', color: 'text-gray-500' }
    const sign = value > 0 ? '+' : ''
    const color = value > 0 ? 'text-green-600' : 'text-red-500'
    return { text: `${sign}${value}%`, color }
  }

  const cards = [
    {
      id: 'generated',
      title: 'Total Energy Generated',
      value: `${stats.totalGenerated.toFixed(2)} kWh`,
      change: formatChange(stats.genChange),
      icon: '⚡',
      color: 'bg-green-500',
      tooltipTitle: 'Energy Generation Breakdown',
      tooltip: {
        sections: [
          {
            label: 'All-time Generated',
            value: `${stats.totalGenerated.toFixed(2)} kWh`,
          },
          {
            label: 'Last 30 days',
            value: `${(stats.recentGenerated || 0).toFixed(2)} kWh`,
          },
          {
            label: 'Previous 30 days',
            value: `${(stats.prevGenerated || 0).toFixed(2)} kWh`,
          },
          {
            label: 'Period change',
            value: formatChange(stats.genChange).text,
            highlight: true,
          },
          {
            label: 'Active listings',
            value: `${stats.activeListings || 0}`,
          },
          {
            label: '--- Excess Used ---',
            value: '',
            isNote: true,
          },
          {
            label: 'Sold P2P (30d)',
            value: `${(stats.currentSoldKwh || 0).toFixed(2)} kWh`,
          },
          {
            label: 'To Grid (30d)',
            value: `${(stats.currentExportedGrid || 0).toFixed(2)} kWh`,
          },
          {
            label: 'To Battery (30d)',
            value: `${(stats.currentBatteryStored || 0).toFixed(2)} kWh`,
          },
        ],
      },
    },
    {
      id: 'consumed',
      title: 'Total Energy Consumed',
      value: `${stats.totalConsumed.toFixed(2)} kWh`,
      change: formatChange(stats.conChange),
      icon: '🏠',
      color: 'bg-orange-500',
      tooltipTitle: 'Energy Consumption Breakdown',
      tooltip: {
        sections: [
          {
            label: 'All-time Consumed',
            value: `${stats.totalConsumed.toFixed(2)} kWh`,
          },
          {
            label: 'Last 30 days',
            value: `${(stats.recentConsumed || 0).toFixed(2)} kWh`,
          },
          {
            label: 'Previous 30 days',
            value: `${(stats.prevConsumed || 0).toFixed(2)} kWh`,
          },
          {
            label: 'Period change',
            value: formatChange(stats.conChange).text,
            highlight: true,
          },
          {
            label: '--- Source Mix ---',
            value: '',
            isNote: true,
          },
          {
            label: 'Bought P2P (30d)',
            value: `${(stats.currentBoughtKwh || 0).toFixed(2)} kWh`,
          },
          {
            label: 'From Grid (30d)',
            value: `${(stats.currentImportedGrid || 0).toFixed(2)} kWh`,
          },
          {
            label: 'From Battery (30d)',
            value: `${(stats.currentBatteryUsed || 0).toFixed(2)} kWh`,
          },
        ],
      },
    },
    {
      id: 'co2',
      title: 'CO₂ Saved',
      value: `${stats.co2Saved.toFixed(2)} kg`,
      change: formatChange(stats.co2Change),
      icon: '🌱',
      color: 'bg-emerald-500',
      tooltipTitle: 'CO₂ Savings Breakdown',
      tooltip: {
        sections: [
          {
            label: 'All-time CO₂ Saved',
            value: `${stats.co2Saved.toFixed(2)} kg`,
          },
          {
            label: 'Last 30 days',
            value: `${(stats.currentCo2 || 0).toFixed(2)} kg`,
          },
          {
            label: 'Previous 30 days',
            value: `${(stats.prevCo2 || 0).toFixed(2)} kg`,
          },
          {
            label: 'Period change',
            value: formatChange(stats.co2Change).text,
            highlight: true,
          },
          {
            label: 'Emission factor',
            value: `${(stats.co2PerKwh || 0.716)} kg/kWh`,
          },
          {
            label: 'Formula',
            value: 'Generated × factor',
            isNote: true,
          },
          {
            label: 'Source',
            value: 'CEA India 2022-23',
            isNote: true,
          },
        ],
      },
    },
    {
      id: 'earnings',
      title: 'Total Earnings',
      value: `${(stats.earnings / 1e18).toFixed(4)} ETH`,
      change: formatChange(stats.earningsChangeWei),
      icon: '💰',
      color: 'bg-blue-500',
      tooltipTitle: 'Earnings Breakdown',
      tooltip: {
        sections: [
          {
            label: 'All-time Earnings',
            value: `${(stats.earnings / 1e18).toFixed(4)} ETH`,
          },
          {
            label: 'Last 30 days',
            value: `${((stats.currentEarnings || 0) / 1e18).toFixed(4)} ETH`,
          },
          {
            label: 'Previous 30 days',
            value: `${((stats.prevEarnings || 0) / 1e18).toFixed(4)} ETH`,
          },
          {
            label: 'Period change',
            value: formatChange(stats.earningsChange).text,
            highlight: true,
          },
          {
            label: 'Energy sold (30d)',
            value: `${(stats.currentSoldKwh || 0).toFixed(2)} kWh`,
          },
          {
            label: 'Token rate',
            value: `${(stats.tokensPerKwh || 10)} tokens/kWh`,
          },
          {
            label: 'Total transactions',
            value: `${stats.totalTransactions || 0}`,
          },
        ],
      },
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card) => (
        <div
          key={card.id}
          className={`relative glass-card p-6 cursor-pointer group hover:scale-[1.02] active:scale-[0.98] transition-all duration-300 ${hoveredCard === card.id ? 'z-50' : 'z-0'}`}
          onMouseEnter={() => setHoveredCard(card.id)}
          onMouseLeave={() => setHoveredCard(null)}
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-500 dark:text-slate-400 group-hover:text-primary-500 dark:group-hover:text-primary-400 transition-colors uppercase tracking-wider">{card.title}</p>
              <div className="mt-2 flex items-baseline space-x-2">
                <span className="text-3xl font-bold text-slate-900 dark:text-white tracking-tight">
                  {card.value.split(' ')[0]}
                </span>
                <span className="text-sm text-slate-500 font-medium">{card.value.split(' ')[1]}</span>
              </div>
              <div className={`mt-2 inline-flex items-center px-2 py-1 rounded-full text-xs font-bold ${card.change.color.replace('text-', 'bg-opacity-10 bg-')} ${card.change.color}`}>
                {card.change.text}
                <span className="text-[10px] opacity-70 ml-1 font-normal">vs prev 30d</span>
              </div>
            </div>
            <div
              className={`w-14 h-14 rounded-2xl flex items-center justify-center text-3xl shadow-lg transition-all duration-500 group-hover:rotate-12 ${card.color} bg-opacity-20 dark:bg-opacity-20 shadow-primary-500/10 text-primary-600 dark:text-primary-400 border border-black/5 dark:border-white/10`}
            >
              <span className="drop-shadow-glow">{card.icon}</span>
            </div>
          </div>

          {/* Hover Tooltip */}
          {hoveredCard === card.id && card.tooltip && (
            <div
              className="absolute z-[1000] left-1/2 -translate-x-1/2 top-full mt-4 w-72 bg-white dark:bg-slate-900 rounded-2xl shadow-xl dark:shadow-[0_20px_50px_rgba(0,0,0,0.5)] p-5 border border-slate-200 dark:border-white/20 ring-1 ring-black/5 dark:ring-white/10 pointer-events-none transition-colors duration-300"
              style={{ animation: 'tooltipFadeIn 0.3s cubic-bezier(0.16, 1, 0.3, 1)' }}
            >
              {/* Arrow */}
              <div className="absolute -top-1.5 left-1/2 -translate-x-1/2 w-3 h-3 bg-white dark:bg-slate-900 rotate-45 border-t border-l border-slate-200 dark:border-white/20" />
              <h4 className="text-sm font-bold text-slate-900 dark:text-white mb-4 flex items-center">
                <span className="w-1.5 h-1.5 rounded-full bg-primary-500 mr-2 shadow-[0_0_8px_rgba(16,185,129,0.8)]"></span>
                {card.tooltipTitle}
              </h4>
              <div className="space-y-3">
                {card.tooltip.sections.map((section, idx) => (
                  <div
                    key={idx}
                    className={`flex justify-between items-center text-xs ${section.highlight
                      ? 'bg-white/5 rounded-xl px-3 py-2 border border-white/5'
                      : 'px-1'
                      } ${section.isNote ? 'opacity-40 italic mt-2' : ''}`}
                  >
                    <span className="text-slate-500 dark:text-slate-400 font-medium">{section.label}</span>
                    <span
                      className={`font-bold ${section.highlight
                        ? card.change.text.startsWith('+')
                          ? 'text-emerald-500'
                          : 'text-rose-500'
                        : 'text-slate-900 dark:text-white'
                        }`}
                    >
                      {section.value}
                    </span>
                  </div>
                ))}
              </div>

              {/* Recent Transactions Mini-List */}
              {card.id === 'earnings' &&
                stats.recentTransactions &&
                stats.recentTransactions.length > 0 && (
                  <div className="mt-4 pt-4 border-t border-white/10">
                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-2">
                      Recent Activity
                    </p>
                    <div className="space-y-2">
                      {stats.recentTransactions.slice(0, 3).map((tx, i) => (
                        <div
                          key={i}
                          className="flex justify-between items-center text-[11px] bg-white/5 px-2 py-1.5 rounded-lg border border-white/5"
                        >
                          <span
                            className={`font-semibold ${tx.type === 'Sell'
                              ? 'text-emerald-600 dark:text-emerald-400'
                              : 'text-sky-600 dark:text-sky-400'
                              }`}
                          >
                            {tx.type}
                          </span>
                          <span className="text-slate-900 dark:text-white font-medium">{tx.energy_kwh.toFixed(1)} kWh</span>
                          <span className="text-slate-500 dark:text-slate-400 font-bold">
                            {tx.tokens.toFixed(0)} ●
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
            </div>
          )}
        </div>
      ))}

      {/* Tooltip animation CSS */}
      <style>{`
        @keyframes tooltipFadeIn {
          from {
            opacity: 0;
            transform: translateX(-50%) translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateX(-50%) translateY(0);
          }
        }
        .drop-shadow-glow {
            filter: drop-shadow(0 0 8px currentColor);
        }
      `}</style>
    </div>
  )
}

export default StatsCards

