import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { walletAPI, tradeAPI } from '../services/api'
import Header from '../components/layout/Header'
import TradeInvoiceModal from '../components/dashboard/TradeInvoiceModal'
import { format, parseISO } from 'date-fns'

function Wallet() {
  const queryClient = useQueryClient()
  const [showTopupModal, setShowTopupModal] = useState(false)
  const [topupAmount, setTopupAmount] = useState('')
  const [selectedTradeId, setSelectedTradeId] = useState(null)
  const [showInvoice, setShowInvoice] = useState(false)

  // Fetch wallet data with conditional polling
  // Uses lightweight polling only when page is active (no fixed intervals)
  const { data: walletData, isLoading: walletLoading } = useQuery(
    'wallet',
    () => walletAPI.getWallet(),
    {
      refetchOnWindowFocus: true,
      staleTime: 10000, // Consider data fresh for 10 seconds (wallet balance changes frequently)
      // Note: No refetchInterval - we rely on refetchOnWindowFocus and manual refetch after mutations
    }
  )

  // Fetch wallet transactions
  const { data: transactionsData, isLoading: transactionsLoading } = useQuery(
    'wallet-transactions',
    () => walletAPI.getTransactions(),
    {
      refetchOnWindowFocus: true,
      staleTime: 30000, // Consider data fresh for 30 seconds
    }
  )

  // Top-up mutation
  const topupMutation = useMutation(
    (amount) => walletAPI.topup(parseFloat(amount), 'SIMULATED'),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('wallet')
        queryClient.invalidateQueries('wallet-transactions')
        setShowTopupModal(false)
        setTopupAmount('')
        alert('Wallet topped up successfully! (Simulated)')
      },
      onError: (error) => {
        alert(`Error: ${error.response?.data?.error || 'Failed to top up wallet'}`)
      },
    }
  )

  const handleTopup = () => {
    const amount = parseFloat(topupAmount)
    if (isNaN(amount) || amount <= 0) {
      alert('Please enter a valid amount')
      return
    }
    topupMutation.mutate(amount)
  }

  const handleTransactionClick = (tradeId) => {
    if (tradeId) {
      setSelectedTradeId(tradeId)
      setShowInvoice(true)
    }
  }

  const wallet = walletData || {}
  const transactions = transactionsData?.results || []

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Wallet</h1>
          <p className="mt-2 text-sm text-gray-600">
            Manage your token balance and view transaction history
          </p>
        </div>

        {/* Wallet Balance Card */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          {walletLoading ? (
            <div className="animate-pulse space-y-4">
              <div className="h-8 bg-gray-200 rounded w-1/3"></div>
              <div className="h-12 bg-gray-200 rounded w-1/2"></div>
            </div>
          ) : (
            <>
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h2 className="text-lg font-medium text-gray-500">Token Balance</h2>
                  <p className="text-4xl font-bold text-gray-900 mt-2">
                    {parseFloat(wallet.token_balance || 0).toFixed(2)}
                    <span className="text-xl text-gray-500 ml-2">tokens</span>
                  </p>
                </div>
                <button
                  onClick={() => setShowTopupModal(true)}
                  className="px-6 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition"
                >
                  Top Up Wallet
                </button>
              </div>
              <div className="border-t pt-4">
                <p className="text-sm text-gray-500">
                  INR Equivalent: ₹{parseFloat(wallet.inr_balance || 0).toFixed(2)}
                </p>
                <p className="text-xs text-gray-400 mt-1">
                  Note: This is a simulated wallet for testing purposes only
                </p>
              </div>
            </>
          )}
        </div>

        {/* Transaction History */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">
            Transaction History
          </h2>

          {transactionsLoading ? (
            <div className="animate-pulse space-y-4">
              <div className="h-32 bg-gray-200 rounded"></div>
            </div>
          ) : transactions.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No wallet transactions yet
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
                      Amount
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Reference
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {transactions.map((tx) => {
                    const isCredit = tx.transaction_type === 'CREDIT'
                    const isTopup = tx.transaction_type === 'TOPUP'
                    const typeColor = isCredit || isTopup ? 'text-green-600' : 'text-red-600'
                    const sign = isCredit || isTopup ? '+' : '-'
                    const hasTrade = !!tx.linked_trade_id

                    return (
                      <tr
                        key={tx.id}
                        className={`hover:bg-gray-50 ${hasTrade ? 'cursor-pointer' : ''}`}
                        onClick={() => hasTrade && handleTransactionClick(tx.linked_trade_id)}
                      >
                        <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                          {format(parseISO(tx.timestamp), 'MMM dd, yyyy HH:mm')}
                        </td>
                        <td className={`px-4 py-3 whitespace-nowrap text-sm font-medium ${typeColor}`}>
                          {isTopup ? 'Top-up' : tx.transaction_type}
                          {hasTrade && (
                            <span className="ml-2 text-xs text-gray-400">
                              (Energy Trade)
                            </span>
                          )}
                        </td>
                        <td className={`px-4 py-3 whitespace-nowrap text-sm font-medium ${typeColor}`}>
                          {sign}{parseFloat(tx.amount).toFixed(2)} tokens
                        </td>
                        <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-500">
                          {hasTrade ? (
                            <span className="text-primary-600 hover:underline">
                              Trade {tx.linked_trade_id}
                            </span>
                          ) : (
                            <span className="text-gray-400">{tx.reference_id || '-'}</span>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Top-up Modal */}
        {showTopupModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Top Up Wallet</h3>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Amount (tokens)
                </label>
                <input
                  type="number"
                  value={topupAmount}
                  onChange={(e) => setTopupAmount(e.target.value)}
                  placeholder="Enter amount"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  min="0.01"
                  step="0.01"
                />
              </div>
              <div className="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
                <p className="text-sm text-yellow-800">
                  <strong>Note:</strong> This is a simulated top-up for testing purposes only.
                  No real payment will be processed.
                </p>
              </div>
              <div className="flex justify-end space-x-3">
                <button
                  onClick={() => {
                    setShowTopupModal(false)
                    setTopupAmount('')
                  }}
                  className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200"
                >
                  Cancel
                </button>
                <button
                  onClick={handleTopup}
                  disabled={topupMutation.isLoading}
                  className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
                >
                  {topupMutation.isLoading ? 'Processing...' : 'Top Up'}
                </button>
              </div>
            </div>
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
      </main>
    </div>
  )
}

export default Wallet
