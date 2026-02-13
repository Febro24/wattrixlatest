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
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold text-gray-900 mb-4">
        Transaction History
      </h2>

      {transactions.length === 0 ? (
        <div className="text-center py-8 text-gray-500">
          No transactions yet
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Time
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Counterparty
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Amount (kWh)
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Price (wei/kWh)
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Total (wei)
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  CO₂ Saved
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Invoice
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {transactions.map((tx) => {
                const isBuyer = tx.buyer_id === prosumerId
                const counterparty = isBuyer ? tx.seller_username : tx.buyer_username
                const type = isBuyer ? 'Buy' : 'Sell'
                const typeColor = isBuyer ? 'text-green-600' : 'text-blue-600'
                const hasTradeId = !!tx.trade_id

                return (
                  <tr key={tx.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                      {format(parseISO(tx.timestamp), 'MMM dd, HH:mm')}
                    </td>
                    <td className={`px-4 py-3 whitespace-nowrap text-sm font-medium ${typeColor}`}>
                      {type}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                      {counterparty}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                      {parseFloat(tx.energy_amount).toFixed(3)}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                      {parseFloat(tx.price_per_kwh).toLocaleString()}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                      {parseFloat(tx.total_price).toLocaleString()}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-sm text-green-600 font-medium">
                      {tx.co2_saved ? `${parseFloat(tx.co2_saved).toFixed(3)} kg` : '-'}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-sm">
                      {hasTradeId ? (
                        <button
                          onClick={() => {
                            setSelectedTradeId(tx.trade_id)
                            setShowInvoice(true)
                          }}
                          className="text-primary-600 hover:text-primary-800 hover:underline"
                        >
                          View
                        </button>
                      ) : (
                        <span className="text-gray-400">-</span>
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
