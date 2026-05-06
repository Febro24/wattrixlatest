import { useState, useEffect } from 'react'
import { createPortal } from 'react-dom'
import { useMutation, useQueryClient } from 'react-query'
import { energyRequestAPI } from '../../services/api'

function EnergyRequestModal({ isOpen, onClose, buyerId, suggestedAmount, maxPrice: suggestedMaxPrice }) {
  const [requiredUnits, setRequiredUnits] = useState('')
  const [maxPrice, setMaxPrice] = useState('0.001') // Default: 0.001 ETH
  const [error, setError] = useState(null)
  const queryClient = useQueryClient()

  // Update form when modal opens with new suggestions
  useEffect(() => {
    if (isOpen) {
      if (suggestedAmount) setRequiredUnits(suggestedAmount)
      if (suggestedMaxPrice) setMaxPrice((suggestedMaxPrice / 1e18).toString())
      setError(null) // Clear errors when opening
    }
  }, [isOpen, suggestedAmount, suggestedMaxPrice])

  const requestMutation = useMutation(
    () => energyRequestAPI.request(
      buyerId,
      parseFloat(requiredUnits),
      parseFloat(maxPrice) * 1e18 // Convert ETH to wei
    ),
    {
      onSuccess: () => {
        // Invalidate queries to refresh data (lightweight conditional polling approach)
        // This ensures data updates immediately after trade completion without fixed polling intervals
        queryClient.invalidateQueries('prosumers')
        queryClient.invalidateQueries('listings')
        queryClient.invalidateQueries('transactions')
        queryClient.invalidateQueries('wallet') // Refresh wallet balance after trade
        queryClient.invalidateQueries('wallet-transactions') // Refresh wallet transaction history
        queryClient.invalidateQueries(['prosumerStats', buyerId])

        // Reset form and close
        setRequiredUnits('')
        setMaxPrice('1000000000000000')
        setError(null)
        onClose()

        // Show success message
        alert('Energy trade completed successfully!')
      },
      onError: (err) => {
        setError(err.response?.data?.error || 'Failed to request energy')
      },
    }
  )

  const handleSubmit = (e) => {
    e.preventDefault()
    setError(null)

    if (!requiredUnits || parseFloat(requiredUnits) <= 0) {
      setError('Required units must be greater than 0')
      return
    }

    if (!maxPrice || parseFloat(maxPrice) <= 0) {
      setError('Max price must be greater than 0')
      return
    }

    requestMutation.mutate()
  }

  if (!isOpen) return null

  return createPortal(
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-start justify-end z-[9999] p-6 transition-all">
      <div className="glass-card max-w-sm w-full p-8 border-none slide-in-right overflow-hidden shadow-2xl">
        <h2 className="text-xl font-black text-slate-900 dark:text-white mb-6 uppercase tracking-tight">
          Request Energy
        </h2>

        <form onSubmit={handleSubmit}>
          <div className="mb-6">
            <label
              htmlFor="requiredUnits"
              className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1"
            >
              Required Units (kWh)
            </label>
            <input
              type="number"
              id="requiredUnits"
              step="0.1"
              min="0.1"
              value={requiredUnits}
              onChange={(e) => setRequiredUnits(e.target.value)}
              className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              required
            />
          </div>

          <div className="mb-6">
            <label
              htmlFor="maxPrice"
              className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1"
            >
              Max Price per kWh (ETH)
            </label>
            <input
              type="number"
              id="maxPrice"
              step="0.000001"
              min="0.000001"
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              required
            />
            <p className="mt-2 text-[10px] text-slate-500 dark:text-slate-400 font-bold uppercase tracking-tight">
              {suggestedMaxPrice ? `Listing: ${(suggestedMaxPrice / 1e18).toFixed(6)} ETH/kWh` : 'Default: 0.001 ETH'}
            </p>
          </div>

          {requiredUnits && (
            <div className="mb-6 p-4 bg-primary-500/10 border border-primary-500/20 rounded-xl">
              <div className="flex justify-between items-center mb-1">
                <span className="text-[10px] font-black text-primary-500 uppercase tracking-widest">Estimated Cost</span>
                <span className="text-lg font-black text-primary-600 dark:text-primary-400">
                  {(() => {
                    const u = parseFloat(requiredUnits);
                    let total = 0;
                    if (u <= 50) total = u * 3.35;
                    else if (u <= 100) total = (50 * 3.35) + ((u - 50) * 4.25);
                    else if (u <= 150) total = (50 * 3.35) + (50 * 4.25) + ((u - 100) * 5.35);
                    else total = (50 * 3.35) + (50 * 4.25) + (50 * 5.35) + ((u - 150) * 7.20);
                    return total.toFixed(2);
                  })()} ●
                </span>
              </div>
              <p className="text-[9px] text-slate-500 font-bold uppercase tracking-tighter">
                Calculated via Domestic Slabs (Progressive)
              </p>
            </div>
          )}

          {error && (
            <div className="mb-6 bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 px-4 py-3 rounded-xl text-[10px] font-black uppercase tracking-tight">
              {error}
            </div>
          )}

          <div className="flex justify-end space-x-4">
            <button
              type="button"
              onClick={onClose}
              className="px-6 py-3 glass text-slate-600 dark:text-slate-400 hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10 text-[10px] font-black uppercase tracking-widest"
              disabled={requestMutation.isLoading}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-6 py-3 bg-primary-500 hover:bg-primary-600 text-white rounded-xl shadow-lg shadow-primary-500/20 transition-all transform active:scale-95 disabled:opacity-30 disabled:grayscale text-[10px] font-black uppercase tracking-widest"
              disabled={requestMutation.isLoading}
            >
              {requestMutation.isLoading ? 'Processing...' : 'Deploy Request'}
            </button>
          </div>
        </form>
      </div>
    </div>,
    document.body
  )
}

export default EnergyRequestModal
