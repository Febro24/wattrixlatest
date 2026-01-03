import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import { prosumerAPI, energyDataAPI, listingsAPI } from '../services/api'
import Header from '../components/layout/Header'
import EnergyOverview from '../components/dashboard/EnergyOverview'
import HouseList from '../components/dashboard/HouseList'
import EnergyChart from '../components/dashboard/EnergyChart'
import ListingPanel from '../components/dashboard/ListingPanel'
import StatsCards from '../components/dashboard/StatsCards'

function Dashboard() {
  const [selectedHouseId, setSelectedHouseId] = useState(null)
  const [timeRange, setTimeRange] = useState('7d') // 7d, 30d, 90d

  // Fetch prosumers (houses)
  const { data: prosumersData, isLoading: prosumersLoading } = useQuery(
    'prosumers',
    () => prosumerAPI.getAll(),
    {
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  )

  // Fetch energy data for selected house
  const { data: energyData, isLoading: energyLoading } = useQuery(
    ['energyData', selectedHouseId, timeRange],
    () => {
      const endDate = new Date()
      const startDate = new Date()
      startDate.setDate(startDate.getDate() - parseInt(timeRange))

      return energyDataAPI.getAll({
        prosumer_id: selectedHouseId,
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString(),
      })
    },
    {
      enabled: !!selectedHouseId,
      refetchInterval: 30000,
    }
  )

  // Fetch active listings
  const { data: listingsData, isLoading: listingsLoading } = useQuery(
    'listings',
    () => listingsAPI.getAll({ active_only: 'true' }),
    {
      refetchInterval: 15000, // Refetch every 15 seconds
    }
  )

  // Set first house as selected by default
  useEffect(() => {
    if (prosumersData?.results && !selectedHouseId) {
      setSelectedHouseId(prosumersData.results[0]?.id)
    }
  }, [prosumersData, selectedHouseId])

  const selectedHouse = prosumersData?.results?.find(
    (p) => p.id === selectedHouseId
  )

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <StatsCards prosumers={prosumersData?.results || []} />

        <div className="mt-8 grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Houses and Listings */}
          <div className="lg:col-span-1 space-y-6">
            <HouseList
              prosumers={prosumersData?.results || []}
              selectedHouseId={selectedHouseId}
              onSelectHouse={setSelectedHouseId}
              loading={prosumersLoading}
            />
            <ListingPanel
              listings={listingsData?.results || []}
              loading={listingsLoading}
            />
          </div>

          {/* Right Column - Charts and Details */}
          <div className="lg:col-span-2 space-y-6">
            {selectedHouse && (
              <>
                <EnergyOverview
                  house={selectedHouse}
                  houseId={selectedHouseId}
                />
                <EnergyChart
                  data={energyData?.results || []}
                  loading={energyLoading}
                  timeRange={timeRange}
                  onTimeRangeChange={setTimeRange}
                />
              </>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}

export default Dashboard

