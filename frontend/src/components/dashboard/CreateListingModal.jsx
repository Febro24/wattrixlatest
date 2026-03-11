import { useState } from 'react'
import { createPortal } from 'react-dom'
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
    return createPortal(
      <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-[9999]">
        <div className="glass-card max-w-md w-full p-8 border-none scale-in-center">
          <div className="animate-pulse text-slate-500 font-bold uppercase tracking-widest text-xs text-center">Initializing...</div>
        </div>
      </div>,
      document.body
    )
  }

  return createPortal(
    <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-[9999] transition-all">
      <div className="glass-card max-w-md w-full p-8 border-none scale-in-center overflow-hidden">
        <h2 className="text-xl font-black text-slate-900 dark:text-white mb-6 uppercase tracking-tight">Create Energy Listing</h2>

        {/* Current surplus: same source as House card (live simulation when available) */}
        <div className="mb-6 bg-primary-500/5 dark:bg-primary-500/10 border border-primary-500/10 dark:border-primary-500/20 text-slate-700 dark:text-slate-300 px-4 py-4 rounded-2xl">
          <div className="text-[10px] font-black uppercase tracking-widest mb-2 text-primary-500">Current Energy Status</div>
          <div className="text-sm">
            <div className="flex justify-between items-center">
              <span className="font-bold">Current Surplus:</span>
              <span className="font-black text-emerald-600 dark:text-emerald-400">{currentSurplus.toFixed(3)} kWh</span>
            </div>
            <div className="text-[10px] mt-2 text-slate-500 dark:text-slate-400 font-medium">
              {currentSurplus > 0
                ? `Limit: ${currentSurplus.toFixed(3)} kWh (min ${MIN_LISTING_KWH} kWh)`
                : 'No surplus detected. Activate simulation node.'}
            </div>
            {currentSurplus > 0 && currentSurplus < MIN_LISTING_KWH && (
              <div className="text-[10px] mt-2 text-rose-500 font-bold uppercase tracking-tight">
                CRITICAL: MINIMUM {MIN_LISTING_KWH} kWh REQUIRED
              </div>
            )}
          </div>
        </div>

        {error && (
          <div className="mb-6 bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 px-4 py-3 rounded-xl text-[10px] font-black uppercase tracking-tight">
            LISTING_ERROR: {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="energyAmount"
              className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1"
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
              className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              placeholder="e.g. 0.5"
              title={`Minimum ${MIN_LISTING_KWH} kWh (blockchain requirement)`}
            />
          </div>

          <div>
            <label
              htmlFor="pricePerKwh"
              className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1"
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
              className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              placeholder="0.001"
            />
          </div>

          <div className="flex space-x-4 pt-6">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-3 glass text-slate-600 dark:text-slate-400 hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10 text-[10px] font-black uppercase tracking-widest"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isLoading || currentSurplus < MIN_LISTING_KWH}
              className="flex-1 px-4 py-3 bg-primary-500 hover:bg-primary-600 text-white rounded-xl shadow-lg shadow-primary-500/20 transition-all transform active:scale-95 disabled:opacity-30 disabled:grayscale text-[10px] font-black uppercase tracking-widest"
              title={currentSurplus < MIN_LISTING_KWH ? `Need at least ${MIN_LISTING_KWH} kWh surplus` : undefined}
            >
              {isLoading ? 'Encrypting...' : 'Deploy Listing'}
            </button>
          </div>
        </form>
      </div>
    </div>,
    document.body
  )
}

export default CreateListingModal

