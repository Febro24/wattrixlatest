import { useState, useEffect } from 'react'
import { useQuery, useQueryClient } from 'react-query'
import { prosumerAPI, simulationDataAPI, listingsAPI, simulationAPI, authAPI, energyDataAPI } from '../services/api'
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
    queryClient.invalidateQueries('simulationData')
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

  // Fetch enriched simulation data for charts and stats
  const { data: simulationData, isLoading: simulationLoading } = useQuery(
    ['simulationData', selectedHouseId, timeRange],
    () => {
      const endDate = new Date()
      const startDate = new Date()
      startDate.setDate(startDate.getDate() - parseInt(timeRange))

      return simulationDataAPI.getAll({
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
    <div className="min-h-screen bg-transparent text-slate-900 dark:text-slate-200 selection:bg-primary-500/30 transition-colors duration-300">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        {needsWallet && (
          <div className="mb-8 p-6 glass border-amber-500/20 rounded-2xl relative overflow-hidden group">
            <div className="absolute top-0 left-0 w-1 h-full bg-amber-500 shadow-[0_0_15px_rgba(245,158,11,0.5)]"></div>
            <div className="flex items-start space-x-4">
              <div className="w-12 h-12 rounded-xl bg-amber-500/10 flex items-center justify-center text-2xl border border-amber-500/20 group-hover:scale-110 transition-transform">
                🦊
              </div>
              <div className="flex-1">
                <h3 className="text-lg font-bold text-slate-900 dark:text-white tracking-tight">Wallet Connection Required</h3>
                <p className="text-amber-800 dark:text-amber-200/70 text-sm mt-1 leading-relaxed">
                  Link your blockchain wallet to unlock full marketplace capabilities. This allows you to create energy listings and trade segments on-chain.
                </p>
                {linkWalletError && (
                  <div className="mt-4 p-3 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-xs font-bold">
                    Error: {linkWalletError}
                  </div>
                )}
                <button
                  type="button"
                  onClick={handleLinkWallet}
                  disabled={linkWalletLoading}
                  className="mt-5 px-6 py-2.5 bg-amber-500 hover:bg-amber-600 text-slate-900 text-xs font-black rounded-xl transition-all shadow-lg shadow-amber-500/20 active:scale-95 disabled:opacity-50 uppercase tracking-widest"
                >
                  {linkWalletLoading ? 'Establishing Connection...' : 'Connect MetaMask'}
                </button>
              </div>
            </div>
          </div>
        )}

        <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-10 gap-6">
          <div>
            <div className="flex items-center space-x-2 mb-2">
              <span className="px-3 py-1 bg-black/5 dark:bg-white/5 border border-black/5 dark:border-white/5 rounded-full text-[10px] font-black text-slate-500 uppercase tracking-widest">System Overview</span>
            </div>
            <h1 className="text-4xl font-black text-slate-900 dark:text-white tracking-tighter">
              Control <span className="bg-gradient-to-r from-primary-400 to-primary-600 bg-clip-text text-transparent">Center</span>
            </h1>
          </div>
          <button
            onClick={handleRefresh}
            className="px-5 py-2.5 text-xs font-black text-white glass hover:bg-white/10 rounded-xl transition-all border border-white/10 shadow-sm flex items-center space-x-2 uppercase tracking-widest group"
          >
            <span className="group-hover:rotate-180 transition-transform duration-500 inline-block">🔄</span>
            <span>Sync Data</span>
          </button>
        </div>
        {/* Stats Section */}
        <section className="mb-12 relative z-[500]">
          <StatsCards prosumers={prosumersData?.results || []} />
        </section>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start relative">
          {/* Left Column - Assets & Marketplace */}
          <div className="lg:col-span-4 space-y-8 h-full">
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

          {/* Right Column - Analytics & Operations */}
          <div className="lg:col-span-8 space-y-8">
            {selectedHouse ? (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                  <div>
                    <h2 className="text-3xl font-black text-slate-900 dark:text-white tracking-tight">
                      Asset Analytics
                    </h2>
                    <p className="text-slate-500 text-sm font-medium mt-1">
                      Granular data for <span className="text-primary-400 font-bold">{selectedHouse?.username}</span>
                    </p>
                  </div>
                  <button
                    onClick={() => setShowRequestModal(true)}
                    className="btn-primary flex items-center space-x-2 uppercase text-xs tracking-widest px-8"
                  >
                    <span>Request Energy</span>
                    <span>⚡</span>
                  </button>
                </div>

                <EnergyOverview
                  house={selectedHouse}
                  houseId={selectedHouseId}
                />

                <div className="glass-card p-1 border-none bg-white/5">
                  <EnergyChart
                    data={Array.isArray(simulationData) ? simulationData : (simulationData?.results || [])}
                    loading={simulationLoading}
                    timeRange={timeRange}
                    onTimeRangeChange={setTimeRange}
                  />
                </div>

                <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
                  <div className="glass-card p-6 border-none">
                    <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-6 flex items-center">
                      <span className="w-1.5 h-6 bg-sky-500 rounded-full mr-3"></span>
                      Neural Forecast
                    </h3>
                    <EnergyForecast prosumerId={selectedHouseId} />
                  </div>
                  <div className="glass-card p-6 border-none">
                    <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-6 flex items-center">
                      <span className="w-1.5 h-6 bg-indigo-500 rounded-full mr-3"></span>
                      Ledger Activity
                    </h3>
                    <TransactionHistory prosumerId={selectedHouseId} />
                  </div>
                </div>
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center py-20 glass-card border-dashed border-black/10 dark:border-white/10 opacity-50">
                <span className="text-6xl mb-4">🏚️</span>
                <p className="text-xl font-bold text-slate-900 dark:text-white">No Asset Selected</p>
                <p className="text-slate-500 text-sm">Select a smart house from the left panel to view metrics</p>
              </div>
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

      <footer className="max-w-7xl mx-auto px-4 py-12 border-t border-black/5 dark:border-white/5 flex flex-col md:flex-row justify-between items-center text-slate-500 text-xs font-bold uppercase tracking-widest gap-6">
        <div className="flex items-center space-x-2">
          <div className="w-6 h-6 rounded bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 flex items-center justify-center transition-colors">W</div>
          <span>Wattrix Protocol v2.4.0</span>
        </div>
        <div className="flex space-x-8">
          <a href="#" className="hover:text-primary-400 transition-colors">Privacy</a>
          <a href="#" className="hover:text-primary-400 transition-colors">Terms</a>
          <a href="#" className="hover:text-primary-400 transition-colors">Nodes</a>
        </div>
        <p>© 2026 Decentralized Energy Network</p>
      </footer>
    </div>
  )
}

export default Dashboard

