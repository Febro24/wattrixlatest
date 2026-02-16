import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from 'react-query'
import { listingsAPI, prosumerAPI, energyDataAPI, simulationAPI } from '../../services/api'

function CreateListingModal({ onClose }) {
  const [energyAmount, setEnergyAmount] = useState('')
  const [pricePerKwh, setPricePerKwh] = useState('0.001') // Default: 0.001 ETH
  const [error, setError] = useState('')
  const queryClient = useQueryClient()

  // Get current user's prosumer
  const { data: currentProsumer, isLoading: loadingProsumer } = useQuery(
    'currentProsumer',
    () => prosumerAPI.getCurrent(),
    {
      retry: false,
      onError: (err) => {
        setError(err.response?.data?.error || 'Failed to load prosumer profile')
      },
    }
  )

  // Get current user's stats to show available surplus
  const { data: currentStats } = useQuery(
    ['prosumerStats', currentProsumer?.id],
    () => prosumerAPI.getStats(currentProsumer?.id),
    {
      enabled: !!currentProsumer?.id,
      refetchOnWindowFocus: false,
    }
  )

  // Live simulation state (same source as House card surplus) – prefer over DB for consistency
  const { data: simulationState } = useQuery(
    'simulationCurrentState',
    () => simulationAPI.getCurrentState(),
    { enabled: !!currentProsumer?.id, refetchOnWindowFocus: true }
  )

  // Fallback: latest energy data from DB when live state not available
  const { data: latestEnergyData } = useQuery(
    ['latestEnergyData', currentProsumer?.id],
    () => {
      const endDate = new Date()
      const startDate = new Date()
      startDate.setDate(startDate.getDate() - 1) // Last 24 hours
      return energyDataAPI.getAll({
        prosumer_id: currentProsumer?.id,
        start_date: startDate.toISOString(),
        end_date: endDate.toISOString(),
      })
    },
    {
      enabled: !!currentProsumer?.id,
      refetchOnWindowFocus: false,
    }
  )

  // Surplus: use live simulation (matches House card) when available, else DB
  const liveHouse = simulationState?.houses?.find((h) => h.house_id === currentProsumer?.id)
  const surplusFromDb =
    latestEnergyData?.results?.length > 0
      ? parseFloat(latestEnergyData.results[0].energy_surplus || 0)
      : null
  const currentSurplus =
    liveHouse != null && liveHouse.energy_surplus != null
      ? parseFloat(liveHouse.energy_surplus)
      : (surplusFromDb ?? 0)
  const MIN_LISTING_KWH = 0.1 // Smart contract minimum

  const { mutate: createListing, isLoading } = useMutation(
    (data) => listingsAPI.create(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('listings')
        queryClient.invalidateQueries('currentProsumer')
        queryClient.invalidateQueries(['prosumerStats', currentProsumer?.id])
        onClose()
      },
      onError: (err) => {
        const data = err.response?.data
        let errorMsg = data?.error || data?.message || data?.non_field_errors?.[0]
        if (!errorMsg && data && typeof data === 'object') {
          const fieldErrors = Object.entries(data)
            .filter(([k]) => k !== 'current_surplus' && k !== 'total_available' && k !== 'requested')
            .map(([k, v]) => (Array.isArray(v) ? v.join(' ') : String(v)))
          if (fieldErrors.length) errorMsg = fieldErrors.join('. ')
        }
        setError(errorMsg || 'Failed to create listing')
      },
    }
  )

  const handleSubmit = (e) => {
    e.preventDefault()
    setError('')

    if (!currentProsumer) {
      setError('Prosumer profile not found. Please contact support.')
      return
    }

    const amount = parseFloat(energyAmount)
    if (!energyAmount || amount <= 0) {
      setError('Energy amount must be greater than 0')
      return
    }

    if (amount < MIN_LISTING_KWH) {
      setError(`Energy amount must be at least ${MIN_LISTING_KWH} kWh (blockchain requirement).`)
      return
    }

    if (amount > currentSurplus) {
      setError(
        `Energy amount (${amount} kWh) exceeds your current surplus (${currentSurplus.toFixed(3)} kWh). Enter at most ${currentSurplus.toFixed(3)} kWh.`
      )
      return
    }

    if (!pricePerKwh || parseFloat(pricePerKwh) <= 0) {
      setError('Price per kWh must be greater than 0')
      return
    }

    // Convert price to wei (assuming price is in ETH)
    const priceInWei = (parseFloat(pricePerKwh) * 1e18).toString()

    createListing({
      prosumer: currentProsumer.id,
      energy_amount: parseFloat(energyAmount),
      price_per_kwh: priceInWei,
    })
  }

  if (loadingProsumer) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
          <div className="animate-pulse">Loading...</div>
        </div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Create Energy Listing</h2>

        {/* Current surplus: same source as House card (live simulation when available) */}
        <div className="mb-4 bg-blue-50 border border-blue-200 text-blue-800 px-4 py-3 rounded">
          <div className="text-sm font-medium mb-1">Current Energy Status</div>
          <div className="text-sm">
            <div>
              Current Surplus: <span className="font-semibold">{currentSurplus.toFixed(3)} kWh</span>
            </div>
            <div className="text-xs mt-1 text-blue-600">
              {currentSurplus > 0
                ? `You can create a listing for up to ${currentSurplus.toFixed(3)} kWh (minimum ${MIN_LISTING_KWH} kWh required by contract).`
                : 'No surplus available. Run simulation to generate energy.'}
            </div>
            {currentSurplus > 0 && currentSurplus < MIN_LISTING_KWH && (
              <div className="text-xs mt-2 text-amber-700 font-medium">
                Listing requires at least {MIN_LISTING_KWH} kWh. Your current surplus is {currentSurplus.toFixed(3)} kWh. Run the simulation to generate more.
              </div>
            )}
          </div>
        </div>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            <div className="font-medium mb-1">{error}</div>
            {error.includes('Available:') && (
              <div className="text-xs mt-1 text-red-600">
                Check your current surplus above or run simulation to generate more energy.
              </div>
            )}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="energyAmount"
              className="block text-sm font-medium text-gray-700 mb-1"
            >
              Energy Amount (kWh)
            </label>
            <input
              id="energyAmount"
              type="number"
              step="0.1"
              min={MIN_LISTING_KWH}
              required
              value={energyAmount}
              onChange={(e) => setEnergyAmount(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              placeholder="e.g. 0.5"
              title={`Minimum ${MIN_LISTING_KWH} kWh (blockchain requirement)`}
            />
          </div>

          <div>
            <label
              htmlFor="pricePerKwh"
              className="block text-sm font-medium text-gray-700 mb-1"
            >
              Price per kWh (ETH)
            </label>
            <input
              id="pricePerKwh"
              type="number"
              step="0.000001"
              min="0.000001"
              required
              value={pricePerKwh}
              onChange={(e) => setPricePerKwh(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              placeholder="0.001"
            />
          </div>

          <div className="flex space-x-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isLoading || currentSurplus < MIN_LISTING_KWH}
              className="flex-1 px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
              title={currentSurplus < MIN_LISTING_KWH ? `Need at least ${MIN_LISTING_KWH} kWh surplus` : undefined}
            >
              {isLoading ? 'Creating...' : 'Create Listing'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default CreateListingModal

