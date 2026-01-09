import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import { prosumerAPI, energyDataAPI, listingsAPI } from '../services/api'
import Header from '../components/layout/Header'
import EnergyOverview from '../components/dashboard/EnergyOverview'
import HouseList from '../components/dashboard/HouseList'
import EnergyChart from '../components/dashboard/EnergyChart'
import ListingPanel from '../components/dashboard/ListingPanel'
import StatsCards from '../components/dashboard/StatsCards'
import EnergyRequestModal from '../components/dashboard/EnergyRequestModal'
import TransactionHistory from '../components/dashboard/TransactionHistory'
import EnergyForecast from '../components/dashboard/EnergyForecast'

function Dashboard() {
  const [selectedHouseId, setSelectedHouseId] = useState(null)
  const [timeRange, setTimeRange] = useState('7d') // 7d, 30d, 90d
  const [showRequestModal, setShowRequestModal] = useState(false)

  // Fetch prosumers (houses)
  // NOTE: Removed fixed refetchInterval - data will refresh on:
  // 1. Manual refresh (user action)
  // 2. After mutations (trade execution, listing creation)
  // 3. Window focus (if needed, can add refetchOnWindowFocus)
  const { data: prosumersData, isLoading: prosumersLoading } = useQuery(
    'prosumers',
    () => prosumerAPI.getAll(),
    {
      // Only refetch on window focus, not on fixed interval
      refetchOnWindowFocus: true,
      staleTime: 60000, // Consider data fresh for 60 seconds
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
      refetchOnWindowFocus: true,
      staleTime: 60000, // Consider data fresh for 60 seconds
    }
  )

  // Fetch active listings
  // NOTE: Listings change more frequently (trades), so shorter stale time
  const { data: listingsData, isLoading: listingsLoading } = useQuery(
    'listings',
    () => listingsAPI.getAll({ active_only: 'true' }),
    {
      refetchOnWindowFocus: true,
      staleTime: 30000, // Consider data fresh for 30 seconds (shorter for listings)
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
                <div className="flex justify-between items-center">
                  <h2 className="text-2xl font-bold text-gray-900">
                    House {selectedHouseId} Details
                  </h2>
                  <button
                    onClick={() => setShowRequestModal(true)}
                    className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
                  >
                    Request Energy
                  </button>
                </div>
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
                <EnergyForecast prosumerId={selectedHouseId} />
                <TransactionHistory prosumerId={selectedHouseId} />
              </>
            )}
          </div>
        </div>

        {/* Energy Request Modal */}
        {selectedHouseId && (
          <EnergyRequestModal
            isOpen={showRequestModal}
            onClose={() => setShowRequestModal(false)}
            buyerId={selectedHouseId}
          />
        )}
      </main>
    </div>
  )
}

export default Dashboard

