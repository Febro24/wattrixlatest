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
      <div className="bg-black/5 dark:bg-white/5 rounded-2xl p-4 border border-black/5 dark:border-white/5 hover:bg-black/10 dark:hover:bg-white/10 transition-all group mb-3">
        <div className="flex justify-between items-start">
          <div className="flex-1">
            <div className="flex items-center space-x-3 mb-2">
              <div className="w-8 h-8 rounded-lg bg-indigo-500/20 flex items-center justify-center border border-indigo-500/30 text-indigo-400 font-bold text-xs ring-2 ring-indigo-500/10">
                {listing.username ? listing.username.charAt(0).toUpperCase() : 'U'}
              </div>
              <h4 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-tight">
                {listing.username || `User ${listing.prosumer_id}`}
              </h4>
              {listing.is_active && (
                <span className="px-2 py-0.5 text-[10px] bg-emerald-500/10 text-emerald-400 font-bold rounded-full border border-emerald-500/20 uppercase tracking-widest">
                  Live
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500 font-medium mb-3 truncate w-full">{listing.house_address}</p>
            <div className="flex items-center space-x-4">
              <div className="flex flex-col">
                <span className="text-[10px] text-slate-500 uppercase tracking-widest font-bold">Available</span>
                <span className="text-sm font-bold text-emerald-400">{availableKwh} <span className="text-[10px] font-medium opacity-60">kWh</span></span>
              </div>
              <div className="w-px h-6 bg-black/10 dark:bg-white/10"></div>
              <div className="flex flex-col">
                <span className="text-[10px] text-slate-500 uppercase tracking-widest font-bold">Total</span>
                <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">{totalKwh} <span className="text-[10px] font-medium opacity-60">kWh</span></span>
              </div>
            </div>
          </div>
          <div className="text-right flex flex-col items-end">
            <div className="bg-primary-500/10 px-3 py-1.5 rounded-xl border border-primary-500/20 mb-3">
              <p className="text-xs font-black text-primary-400">{priceInEth} ETH</p>
              <p className="text-[8px] text-primary-500/70 font-bold uppercase tracking-tighter">Per kWh</p>
            </div>
            <button
              onClick={() => setShowBuyModal(true)}
              disabled={!currentBuyerId || listing.prosumer_id === currentBuyerId}
              className="px-6 py-2 text-xs font-black bg-primary-500 hover:bg-primary-600 text-white rounded-xl shadow-lg shadow-primary-500/30 hover:shadow-primary-500/50 transition-all transform active:scale-95 disabled:opacity-30 disabled:grayscale disabled:cursor-not-allowed uppercase tracking-widest"
            >
              Buy Now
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

  const { data: currentProsumer } = useQuery(
    'currentProsumer',
    () => prosumerAPI.getCurrent(),
    {
      retry: false,
      refetchOnWindowFocus: false,
    }
  )

  if (loading) {
    return (
      <div className="glass-card p-6 border-none">
        <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-6">Active Listings</h2>
        <div className="space-y-4 animate-pulse">
          {[1, 2].map(i => <div key={i} className="h-24 glass rounded-2xl" />)}
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="glass-card p-6 border-none">
        <div className="flex justify-between items-center mb-8">
          <h2 className="text-xl font-bold text-slate-900 dark:text-white flex items-center">
            <span className="w-2 h-2 rounded-full bg-indigo-500 mr-3 shadow-[0_0_8px_rgba(99,102,241,0.8)]"></span>
            Marketplace
          </h2>
          <button
            onClick={() => setShowCreateModal(true)}
            className="px-4 py-2 text-xs font-black text-slate-900 dark:text-white glass hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10 shadow-sm uppercase tracking-widest"
          >
            + Create
          </button>
        </div>

        <div className="max-h-[500px] overflow-y-auto pr-2 custom-scrollbar">
          {listings.length > 0 ? (
            listings.map((listing) => (
              <ListingItem
                key={listing.id}
                listing={listing}
                currentBuyerId={currentProsumer?.id}
              />
            ))
          ) : (
            <div className="text-center py-12 glass rounded-2xl border border-dashed border-white/10">
              <p className="text-sm font-bold text-slate-500 uppercase tracking-widest">No active listings</p>
              <p className="text-xs text-slate-600 mt-2">Check back later or create your own</p>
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

