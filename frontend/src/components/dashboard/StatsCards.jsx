import { useMemo } from 'react'
import { format } from 'date-fns'

function StatsCards({ prosumers }) {
  const stats = useMemo(() => {
    if (!prosumers || prosumers.length === 0) {
      return {
        totalGenerated: 0,
        totalConsumed: 0,
        totalSold: 0,
        totalBought: 0,
        co2Saved: 0,
        earnings: 0,
      }
    }

    const totals = prosumers.reduce(
      (acc, prosumer) => ({
        totalGenerated:
          acc.totalGenerated + parseFloat(prosumer.total_energy_generated || 0),
        totalConsumed:
          acc.totalConsumed + parseFloat(prosumer.total_energy_consumed || 0),
        totalSold: acc.totalSold + parseFloat(prosumer.total_energy_sold || 0),
        totalBought: acc.totalBought + parseFloat(prosumer.total_energy_bought || 0),
      }),
      { totalGenerated: 0, totalConsumed: 0, totalSold: 0, totalBought: 0 }
    )

    // CO2 savings calculation (assuming 0.5 kg CO2 per kWh of renewable energy)
    const co2Saved = totals.totalGenerated * 0.5

    // Earnings calculation (assuming average price of $0.10 per kWh sold)
    const earnings = totals.totalSold * 0.1

    return { ...totals, co2Saved, earnings }
  }, [prosumers])

  const cards = [
    {
      title: 'Total Energy Generated',
      value: `${stats.totalGenerated.toFixed(2)} kWh`,
      change: '+12.5%',
      icon: '⚡',
      color: 'bg-green-500',
    },
    {
      title: 'Total Energy Consumed',
      value: `${stats.totalConsumed.toFixed(2)} kWh`,
      change: '+5.2%',
      icon: '🏠',
      color: 'bg-orange-500',
    },
    {
      title: 'CO₂ Saved',
      value: `${stats.co2Saved.toFixed(2)} kg`,
      change: '+12.5%',
      icon: '🌱',
      color: 'bg-emerald-500',
    },
    {
      title: 'Total Earnings',
      value: `$${stats.earnings.toFixed(2)}`,
      change: '+8.3%',
      icon: '💰',
      color: 'bg-blue-500',
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card, index) => (
        <div
          key={index}
          className="bg-white rounded-lg shadow p-6 hover:shadow-lg transition-shadow"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">{card.title}</p>
              <p className="mt-2 text-2xl font-semibold text-gray-900">
                {card.value}
              </p>
              <p className="mt-1 text-sm text-green-600">{card.change}</p>
            </div>
            <div
              className={`${card.color} w-12 h-12 rounded-full flex items-center justify-center text-2xl`}
            >
              {card.icon}
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

export default StatsCards

