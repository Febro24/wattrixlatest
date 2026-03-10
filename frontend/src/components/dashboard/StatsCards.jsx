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
      earnings: statsData.total_earnings_tokens || 0,
      genChange: statsData.gen_change_pct || 0,
      conChange: statsData.con_change_pct || 0,
      co2Change: statsData.co2_change_pct || 0,
      earningsChange: statsData.earnings_change_pct || 0,
      // Breakdown details for tooltips
      recentGenerated: statsData.recent_generated || 0,
      recentConsumed: statsData.recent_consumed || 0,
      prevGenerated: statsData.prev_generated || 0,
      prevConsumed: statsData.prev_consumed || 0,
      currentCo2: statsData.current_co2_saved || 0,
      prevCo2: statsData.prev_co2_saved || 0,
      currentEarnings: statsData.current_earnings_tokens || 0,
      prevEarnings: statsData.prev_earnings_tokens || 0,
      currentSoldKwh: statsData.current_sold_kwh || 0,
      currentBoughtKwh: statsData.current_bought_kwh || 0,
      co2PerKwh: statsData.co2_per_kwh || 0.5,
      tokensPerKwh: statsData.tokens_per_kwh || 10.0,
      totalTransactions: statsData.total_transactions || 0,
      currentPeriodTransactions: statsData.current_period_transactions || 0,
      activeListings: statsData.active_listings || 0,
      recentTransactions: statsData.recent_transactions || [],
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
            label: 'Energy bought (30d)',
            value: `${(stats.currentBoughtKwh || 0).toFixed(2)} kWh`,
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
      value: `${stats.earnings.toFixed(2)} tokens`,
      change: formatChange(stats.earningsChange),
      icon: '💰',
      color: 'bg-blue-500',
      tooltipTitle: 'Earnings Breakdown',
      tooltip: {
        sections: [
          {
            label: 'All-time Earnings',
            value: `${stats.earnings.toFixed(2)} tokens`,
          },
          {
            label: 'Last 30 days',
            value: `${(stats.currentEarnings || 0).toFixed(2)} tokens`,
          },
          {
            label: 'Previous 30 days',
            value: `${(stats.prevEarnings || 0).toFixed(2)} tokens`,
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
          className="relative bg-white rounded-lg shadow p-6 hover:shadow-xl transition-all duration-300 cursor-pointer group"
          onMouseEnter={() => setHoveredCard(card.id)}
          onMouseLeave={() => setHoveredCard(null)}
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">{card.title}</p>
              <p className="mt-2 text-2xl font-semibold text-gray-900">
                {card.value}
              </p>
              <p className={`mt-1 text-sm font-medium ${card.change.color}`}>
                {card.change.text}
                <span className="text-gray-400 text-xs ml-1">vs prev 30d</span>
              </p>
            </div>
            <div
              className={`${card.color} w-12 h-12 rounded-full flex items-center justify-center text-2xl group-hover:scale-110 transition-transform duration-300`}
            >
              {card.icon}
            </div>
          </div>

          {/* Hover Tooltip */}
          {hoveredCard === card.id && card.tooltip && (
            <div
              className="absolute z-50 left-1/2 -translate-x-1/2 top-full mt-2 w-72 bg-gray-900 text-white rounded-xl shadow-2xl p-4 pointer-events-none"
              style={{ animation: 'tooltipFadeIn 0.2s ease-out' }}
            >
              {/* Arrow */}
              <div className="absolute -top-2 left-1/2 -translate-x-1/2 w-4 h-4 bg-gray-900 rotate-45 rounded-sm" />
              <h4 className="text-sm font-bold text-emerald-400 mb-3 border-b border-gray-700 pb-2">
                {card.tooltipTitle}
              </h4>
              <div className="space-y-2">
                {card.tooltip.sections.map((section, idx) => (
                  <div
                    key={idx}
                    className={`flex justify-between items-center text-xs ${section.highlight
                      ? 'bg-gray-800 rounded-lg px-2 py-1.5 font-semibold'
                      : ''
                      } ${section.isNote ? 'opacity-70 italic' : ''}`}
                  >
                    <span className="text-gray-400">{section.label}</span>
                    <span
                      className={`font-medium ${section.highlight
                        ? stats[
                          card.id === 'generated'
                            ? 'genChange'
                            : card.id === 'consumed'
                              ? 'conChange'
                              : card.id === 'co2'
                                ? 'co2Change'
                                : 'earningsChange'
                        ] >= 0
                          ? 'text-green-400'
                          : 'text-red-400'
                        : 'text-white'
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
                  <div className="mt-3 pt-2 border-t border-gray-700">
                    <p className="text-xs font-semibold text-gray-400 mb-1">
                      Recent Trades:
                    </p>
                    {stats.recentTransactions.slice(0, 3).map((tx, i) => (
                      <div
                        key={i}
                        className="flex justify-between text-xs py-0.5"
                      >
                        <span
                          className={
                            tx.type === 'Sell'
                              ? 'text-green-400'
                              : 'text-blue-400'
                          }
                        >
                          {tx.type} {tx.energy_kwh.toFixed(2)} kWh
                        </span>
                        <span className="text-gray-400">
                          {tx.tokens.toFixed(1)} tokens
                        </span>
                      </div>
                    ))}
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
            transform: translateX(-50%) translateY(4px);
          }
          to {
            opacity: 1;
            transform: translateX(-50%) translateY(0);
          }
        }
      `}</style>
    </div>
  )
}

export default StatsCards
