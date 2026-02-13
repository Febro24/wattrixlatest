import { useState, useEffect } from 'react'
import { useQuery, useQueryClient } from 'react-query'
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
  const queryClient = useQueryClient()
  const [selectedHouseId, setSelectedHouseId] = useState(null)
  const [timeRange, setTimeRange] = useState('7d') // 7d, 30d, 90d
  const [showRequestModal, setShowRequestModal] = useState(false)

  const handleRefresh = () => {
    queryClient.invalidateQueries('prosumers')
    queryClient.invalidateQueries('energyData')
    queryClient.invalidateQueries('listings')
    queryClient.invalidateQueries('transactions')
    queryClient.invalidateQueries('wallet')
    queryClient.invalidateQueries('wallet-transactions')
  }

  // Fetch prosumers (houses)
  // REAL-TIME UPDATES: Using lightweight conditional polling approach (NO fixed polling intervals)
  // Data refreshes on:
  // 1. Window focus (refetchOnWindowFocus: true)
  // 2. After mutations (trade execution, listing creation) via queryClient.invalidateQueries
  // 3. Manual refetch (user action)
  // This approach is more efficient than fixed polling and provides near real-time updates
  const { data: prosumersData, isLoading: prosumersLoading } = useQuery(
    'prosumers',
    () => prosumerAPI.getAll(),
    {
      refetchOnWindowFocus: true, // Refresh when user returns to tab
      staleTime: 15000, // 15 seconds - refresh sooner after simulation runs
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
      staleTime: 15000, // 15 seconds - refresh sooner after simulation
    }
  )

  // Fetch active listings
  // NOTE: Listings change more frequently (trades), so shorter stale time
  const { data: listingsData, isLoading: listingsLoading } = useQuery(
    'listings',
    () => listingsAPI.getAll({ active_only: 'true' }),
    {
      refetchOnWindowFocus: true,
      staleTime: 15000, // 15 seconds - refresh after simulation or trades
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
        <div className="flex justify-between items-center mb-4">
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <button
            onClick={handleRefresh}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 shadow-sm"
          >
            Refresh Data
          </button>
        </div>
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

