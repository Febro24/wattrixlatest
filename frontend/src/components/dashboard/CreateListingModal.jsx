import { useState } from 'react'
import { useMutation, useQueryClient } from 'react-query'
import { listingsAPI } from '../../services/api'

function CreateListingModal({ onClose }) {
  const [energyAmount, setEnergyAmount] = useState('')
  const [pricePerKwh, setPricePerKwh] = useState('')
  const [error, setError] = useState('')
  const queryClient = useQueryClient()

  const { mutate: createListing, isLoading } = useMutation(
    (data) => listingsAPI.create(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('listings')
        onClose()
      },
      onError: (err) => {
        setError(err.response?.data?.message || 'Failed to create listing')
      },
    }
  )

  const handleSubmit = (e) => {
    e.preventDefault()
    setError('')

    // Convert price to wei (assuming price is in ETH)
    const priceInWei = (parseFloat(pricePerKwh) * 1e18).toString()

    createListing({
      prosumer: 1, // This should come from the current user's prosumer ID
      energy_amount: parseFloat(energyAmount),
      price_per_kwh: priceInWei,
    })
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Create Energy Listing</h2>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            {error}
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
              min="0.1"
              required
              value={energyAmount}
              onChange={(e) => setEnergyAmount(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              placeholder="10.5"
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
              disabled={isLoading}
              className="flex-1 px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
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

