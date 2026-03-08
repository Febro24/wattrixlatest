import { useState, useEffect } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { prosumerAPI, energyDataAPI, listingsAPI, simulationAPI, authAPI } from '../services/api'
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
  const [linkWalletLoading, setLinkWalletLoading] = useState(false)
  const [linkWalletError, setLinkWalletError] = useState('')

  const handleLinkWallet = async () => {
    setLinkWalletError('')
    setLinkWalletLoading(true)
    try {
      await authAPI.linkWallet()
      queryClient.invalidateQueries('prosumerCurrent')
      queryClient.invalidateQueries('currentProsumer')
    } catch (err) {
      setLinkWalletError(err.response?.data?.error || err.message || 'Failed to link wallet')
    } finally {
      setLinkWalletLoading(false)
    }
  }

  const handleRefresh = () => {
    queryClient.invalidateQueries('prosumers')
    queryClient.invalidateQueries('prosumerCurrent')
    queryClient.invalidateQueries('simulationCurrentState')
    queryClient.invalidateQueries('energyData')
    queryClient.invalidateQueries('listings')
    queryClient.invalidateQueries('transactions')
    queryClient.invalidateQueries('wallet')
    queryClient.invalidateQueries('wallet-transactions')
  }

  // Live simulation state for house cards (auto-refresh every 8s)
  const { data: simulationState } = useQuery(
    'simulationCurrentState',
    () => simulationAPI.getCurrentState(),
    {
      refetchOnWindowFocus: true,
      refetchInterval: 8000,
      staleTime: 4000,
    }
  )
  const liveHouses = simulationState?.houses ?? []

  // Fetch current user's prosumer (API returns only logged-in user's data)
  const { data: currentProsumer } = useQuery(
    'prosumerCurrent',
    () => prosumerAPI.getCurrent(),
    { refetchOnWindowFocus: true }
  )
  const currentProsumerId = currentProsumer?.id ?? null

  // Fetch prosumers (houses) - backend returns only current user's prosumer
  const { data: prosumersData, isLoading: prosumersLoading } = useQuery(
    'prosumers',
    () => prosumerAPI.getAll(),
    {
      refetchOnWindowFocus: true,
      staleTime: 15000,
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
  const isOwnProsumer = currentProsumerId != null && selectedHouseId === currentProsumerId

  const needsWallet = currentProsumer && !currentProsumer.wallet_address

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {needsWallet && (
          <div className="mb-4 p-4 bg-amber-50 border border-amber-200 rounded-lg">
            <p className="text-amber-800 font-medium">
              Link your blockchain wallet to create energy listings and request energy.
            </p>
            <p className="text-amber-700 text-sm mt-1">
              Connect MetaMask and sign the message to associate your wallet with this account.
            </p>
            {linkWalletError && (
              <p className="text-red-600 text-sm mt-2">{linkWalletError}</p>
            )}
            <button
              type="button"
              onClick={handleLinkWallet}
              disabled={linkWalletLoading}
              className="mt-3 px-4 py-2 bg-amber-600 text-white text-sm font-medium rounded-md hover:bg-amber-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-amber-500 disabled:opacity-50"
            >
              {linkWalletLoading ? 'Linking...' : 'Connect MetaMask & link wallet'}
            </button>
          </div>
        )}
        <div className="flex justify-between items-center mb-4">
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <button
            onClick={handleRefresh}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 shadow-sm"
          >
            Refresh Data
          </button>
        </div>
        {/* User-specific: no admin/global controls; editable form only for own prosumer */}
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
              liveHouses={liveHouses}
              onEditHouse={true}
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
                    {selectedHouse?.username || `House ${selectedHouseId}`} Details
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

