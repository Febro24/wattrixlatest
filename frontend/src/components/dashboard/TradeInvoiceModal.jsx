import { useQuery } from 'react-query'
import { tradeAPI } from '../../services/api'
import { format, parseISO } from 'date-fns'

function TradeInvoiceModal({ tradeId, isOpen, onClose }) {
  const { data: invoice, isLoading } = useQuery(
    ['trade-invoice', tradeId],
    () => tradeAPI.getInvoice(tradeId),
    {
      enabled: isOpen && !!tradeId,
      staleTime: 300000, // Invoice data doesn't change
    }
  )

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-start mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Trade Invoice</h2>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 text-2xl"
            >
              ×
            </button>
          </div>

          {isLoading ? (
            <div className="animate-pulse space-y-4">
              <div className="h-32 bg-gray-200 rounded"></div>
            </div>
          ) : invoice ? (
            <div className="space-y-6">
              {/* Header */}
              <div className="border-b pb-4">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="text-sm text-gray-500">Trade ID</p>
                    <p className="text-lg font-semibold text-gray-900">{invoice.trade_id}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-gray-500">Invoice Date</p>
                    <p className="text-sm font-medium text-gray-900">
                      {format(parseISO(invoice.invoice_date), 'MMM dd, yyyy HH:mm')}
                    </p>
                  </div>
                </div>
              </div>

              {/* Buyer & Seller */}
              <div className="grid grid-cols-2 gap-4">
                <div className="border rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-500 mb-2">Buyer</h3>
                  <p className="text-sm font-semibold text-gray-900">
                    {invoice.buyer.username}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">{invoice.buyer.house_address}</p>
                </div>
                <div className="border rounded-lg p-4">
                  <h3 className="text-sm font-medium text-gray-500 mb-2">Seller</h3>
                  <p className="text-sm font-semibold text-gray-900">
                    {invoice.seller.username}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">{invoice.seller.house_address}</p>
                </div>
              </div>

              {/* Energy Details */}
              <div className="border rounded-lg p-4">
                <h3 className="text-sm font-medium text-gray-500 mb-3">Energy Details</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-600">Energy Amount</span>
                    <span className="text-sm font-semibold text-gray-900">
                      {parseFloat(invoice.energy_details.amount_kwh).toFixed(3)} kWh
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-600">Price per kWh</span>
                    <span className="text-sm font-semibold text-gray-900">
                      {parseFloat(invoice.energy_details.price_per_kwh_wei).toLocaleString()} wei
                    </span>
                  </div>
                  <div className="flex justify-between border-t pt-2">
                    <span className="text-sm font-medium text-gray-700">Total Price</span>
                    <span className="text-sm font-bold text-gray-900">
                      {parseFloat(invoice.energy_details.total_price_wei).toLocaleString()} wei
                    </span>
                  </div>
                </div>
              </div>

              {/* Payment Details */}
              <div className="border rounded-lg p-4">
                <h3 className="text-sm font-medium text-gray-500 mb-3">Payment Details</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-600">Tokens per kWh</span>
                    <span className="text-sm font-semibold text-gray-900">
                      {parseFloat(invoice.payment_details.tokens_per_kwh).toFixed(2)}
                    </span>
                  </div>
                  <div className="flex justify-between border-t pt-2">
                    <span className="text-sm font-medium text-gray-700">Tokens Spent</span>
                    <span className="text-sm font-bold text-primary-600">
                      {parseFloat(invoice.payment_details.tokens_spent).toFixed(2)} tokens
                    </span>
                  </div>
                </div>
              </div>

              {/* Environmental Impact */}
              <div className="border rounded-lg p-4 bg-green-50 border-green-200">
                <h3 className="text-sm font-medium text-green-800 mb-3">
                  🌱 Environmental Impact
                </h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-sm text-green-700">
                      {invoice.environmental_impact.description}
                    </span>
                    <span className="text-lg font-bold text-green-800">
                      {parseFloat(invoice.environmental_impact.co2_saved_kg).toFixed(3)} kg CO₂
                    </span>
                  </div>
                  <p className="text-xs text-green-600 mt-2">
                    Equivalent to saving {parseFloat(invoice.environmental_impact.co2_saved_kg * 2.20462).toFixed(3)} lbs of CO₂ emissions
                  </p>
                </div>
              </div>

              {/* Blockchain Info (if available) */}
              {invoice.blockchain?.transaction_hash && (
                <div className="border rounded-lg p-4 bg-gray-50">
                  <h3 className="text-sm font-medium text-gray-500 mb-2">Blockchain</h3>
                  <p className="text-xs text-gray-600 break-all">
                    TX Hash: {invoice.blockchain.transaction_hash}
                  </p>
                </div>
              )}

              {/* Close Button */}
              <div className="flex justify-end pt-4 border-t">
                <button
                  onClick={onClose}
                  className="px-6 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
                >
                  Close
                </button>
              </div>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              Invoice not found
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default TradeInvoiceModal
