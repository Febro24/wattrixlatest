import { useState, useEffect } from 'react'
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

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
        <div className="p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Request Energy
          </h2>

          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label
                htmlFor="requiredUnits"
                className="block text-sm font-medium text-gray-700 mb-2"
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
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
            </div>

            <div className="mb-4">
              <label
                htmlFor="maxPrice"
                className="block text-sm font-medium text-gray-700 mb-2"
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
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
              <p className="mt-1 text-xs text-gray-500">
                {suggestedMaxPrice ? `Listing price: ${(suggestedMaxPrice / 1e18).toFixed(6)} ETH/kWh` : 'Default: 0.001 ETH'}
              </p>
            </div>

            {error && (
              <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
                {error}
              </div>
            )}

            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
                disabled={requestMutation.isLoading}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
                disabled={requestMutation.isLoading}
              >
                {requestMutation.isLoading ? 'Processing...' : 'Request Energy'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export default EnergyRequestModal
