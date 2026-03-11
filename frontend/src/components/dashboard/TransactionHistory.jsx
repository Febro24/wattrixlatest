import { useState } from 'react'
import { useQuery } from 'react-query'
import { transactionsAPI } from '../../services/api'
import { format, parseISO } from 'date-fns'
import TradeInvoiceModal from './TradeInvoiceModal'

function TransactionHistory({ prosumerId }) {
  const [selectedTradeId, setSelectedTradeId] = useState(null)
  const [showInvoice, setShowInvoice] = useState(false)
  // NOTE: Removed fixed refetchInterval - transactions refresh on window focus or after trades
  const { data, isLoading } = useQuery(
    ['transactions', prosumerId],
    () => transactionsAPI.getAll({ prosumer_id: prosumerId }),
    {
      enabled: !!prosumerId,
      refetchOnWindowFocus: true,
      staleTime: 30000, // Consider data fresh for 30 seconds
    }
  )

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-gray-200 rounded w-1/3"></div>
          <div className="h-32 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  const transactions = data?.results || []

  return (
    <div className="bg-transparent">
      {transactions.length === 0 ? (
        <div className="text-center py-8 text-slate-500 dark:text-slate-400 font-medium">
          No transactions detected in ledger
        </div>
      ) : (
        <div className="overflow-x-auto custom-scrollbar">
          <table className="min-w-full divide-y divide-black/5 dark:divide-white/5">
            <thead>
              <tr className="border-b border-black/5 dark:border-white/5">
                {[
                  'Time', 'Type', 'Counterparty', 'Amount (kWh)', 'Price', 'Total', 'CO₂ Saved', 'Invoice'
                ].map((header) => (
                  <th key={header} className="px-4 py-4 text-left text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest bg-black/5 dark:bg-white/5 first:rounded-l-xl last:rounded-r-xl">
                    {header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-black/5 dark:divide-white/5">
              {transactions.map((tx) => {
                const isBuyer = tx.buyer_id === prosumerId
                const counterparty = isBuyer ? tx.seller_username : tx.buyer_username
                const type = isBuyer ? 'Buy' : 'Sell'
                const typeColor = isBuyer ? 'text-emerald-600 dark:text-emerald-400' : 'text-sky-600 dark:text-sky-400'
                const hasTradeId = !!tx.trade_id

                return (
                  <tr key={tx.id} className="hover:bg-black/5 dark:hover:bg-white/5 transition-colors group">
                    <td className="px-4 py-4 whitespace-nowrap text-xs font-medium text-slate-600 dark:text-slate-300">
                      {format(parseISO(tx.timestamp), 'MMM dd, HH:mm')}
                    </td>
                    <td className={`px-4 py-4 whitespace-nowrap text-xs font-black uppercase tracking-tight ${typeColor}`}>
                      {type}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-xs font-bold text-slate-900 dark:text-white">
                      {counterparty}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-xs font-medium text-slate-600 dark:text-slate-300">
                      {parseFloat(tx.energy_amount).toFixed(2)}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-xs text-slate-500 dark:text-slate-400">
                      {parseFloat(tx.price_per_kwh).toLocaleString()}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-xs font-bold text-slate-900 dark:text-white">
                      {parseFloat(tx.total_price).toLocaleString()}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-xs text-emerald-600 dark:text-emerald-400 font-bold">
                      {tx.co2_saved ? `${parseFloat(tx.co2_saved).toFixed(3)} kg` : '-'}
                    </td>
                    <td className="px-4 py-4 whitespace-nowrap text-sm">
                      {hasTradeId ? (
                        <button
                          onClick={() => {
                            setSelectedTradeId(tx.trade_id)
                            setShowInvoice(true)
                          }}
                          className="px-3 py-1 text-[10px] font-black uppercase tracking-widest bg-primary-500/10 text-primary-600 dark:text-primary-400 border border-primary-500/20 rounded-lg hover:bg-primary-500 hover:text-white transition-all"
                        >
                          View
                        </button>
                      ) : (
                        <span className="text-slate-300 dark:text-slate-700">-</span>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Trade Invoice Modal */}
      {showInvoice && selectedTradeId && (
        <TradeInvoiceModal
          tradeId={selectedTradeId}
          isOpen={showInvoice}
          onClose={() => {
            setShowInvoice(false)
            setSelectedTradeId(null)
          }}
        />
      )}
    </div>
  )
}


export default TransactionHistory
