import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from 'react-query'
import { listingsAPI, prosumerAPI, energyRequestAPI } from '../../services/api'
import CreateListingModal from './CreateListingModal'
import EnergyRequestModal from './EnergyRequestModal'

function ListingItem({ listing, currentBuyerId }) {
  const priceInEth = (listing.price_per_kwh / 1e18).toFixed(6)
  const availableKwh = parseFloat(listing.available_amount || 0).toFixed(2)
  const totalKwh = parseFloat(listing.energy_amount || 0).toFixed(2)
  const [showBuyModal, setShowBuyModal] = useState(false)

  return (
    <>
      <div className="border-b border-gray-200 py-3 last:border-b-0">
        <div className="flex justify-between items-start">
          <div className="flex-1">
            <div className="flex items-center space-x-2">
              <span className="text-sm font-medium text-gray-900">
                House {listing.prosumer_id}
              </span>
              {listing.is_active && (
                <span className="px-2 py-1 text-xs bg-green-100 text-green-800 rounded">
                  Active
                </span>
              )}
            </div>
            <p className="text-sm text-gray-600 mt-1">{listing.house_address}</p>
            <div className="mt-2 flex space-x-4 text-sm">
              <span className="text-gray-600">
                Available: <span className="font-semibold">{availableKwh} kWh</span>
              </span>
              <span className="text-gray-600">
                Total: <span className="font-semibold">{totalKwh} kWh</span>
              </span>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm font-semibold text-gray-900">{priceInEth} ETH/kWh</p>
            <button 
              onClick={() => setShowBuyModal(true)}
              disabled={!currentBuyerId || listing.prosumer_id === currentBuyerId}
              className="mt-2 px-3 py-1 text-xs bg-primary-600 text-white rounded hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Buy
            </button>
          </div>
        </div>
      </div>

      {showBuyModal && currentBuyerId && listing.prosumer_id !== currentBuyerId && (
        <EnergyRequestModal
          isOpen={showBuyModal}
          onClose={() => setShowBuyModal(false)}
          buyerId={currentBuyerId}
          suggestedAmount={availableKwh}
          maxPrice={listing.price_per_kwh}
        />
      )}
    </>
  )
}

function ListingPanel({ listings, loading }) {
  const [showCreateModal, setShowCreateModal] = useState(false)
  const queryClient = useQueryClient()

  // Get current user's prosumer ID for Buy button
  const { data: currentProsumer } = useQuery(
    'currentProsumer',
    () => prosumerAPI.getCurrent(),
    {
      retry: false,
      refetchOnWindowFocus: false,
    }
  )

  const { mutate: cancelListing } = useMutation(
    (id) => listingsAPI.cancel(id),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('listings')
      },
    }
  )

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-gray-200 rounded w-1/2"></div>
          <div className="h-24 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold text-gray-900">Active Listings</h2>
          <button
            onClick={() => setShowCreateModal(true)}
            className="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded hover:bg-primary-700"
          >
            + Create Listing
          </button>
        </div>

        <div className="max-h-96 overflow-y-auto">
          {listings.length > 0 ? (
            listings.map((listing) => (
              <ListingItem 
                key={listing.id} 
                listing={listing}
                currentBuyerId={currentProsumer?.id}
              />
            ))
          ) : (
            <div className="text-center py-8 text-gray-500">
              No active listings
            </div>
          )}
        </div>
      </div>

      {showCreateModal && (
        <CreateListingModal onClose={() => setShowCreateModal(false)} />
      )}
    </>
  )
}

export default ListingPanel

