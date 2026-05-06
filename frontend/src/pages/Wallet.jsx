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
    <div className="min-h-screen bg-slate-50 dark:bg-[#020617] text-slate-900 dark:text-slate-200 selection:bg-primary-500/30 transition-colors">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-10">
          <div className="flex items-center space-x-2 mb-2">
            <span className="px-3 py-1 bg-black/5 dark:bg-white/5 border border-black/5 dark:border-white/5 rounded-full text-[10px] font-black text-slate-500 uppercase tracking-widest">Financial Node</span>
          </div>
          <h1 className="text-4xl font-black text-slate-900 dark:text-white tracking-tighter">
            Assets <span className="bg-gradient-to-r from-primary-500 to-primary-600 bg-clip-text text-transparent">& Wallet</span>
          </h1>
          <p className="mt-2 text-sm text-slate-500 font-medium">
            Manage your digital energy credits and track all secondary market settlements.
          </p>
        </div>

        {/* Wallet Balance Card */}
        <div className="glass-card p-10 border-none mb-10 relative overflow-hidden group">
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary-500/5 blur-[100px] rounded-full -mr-32 -mt-32 group-hover:bg-primary-500/10 transition-colors duration-1000"></div>
          {walletLoading ? (
            <div className="animate-pulse space-y-6">
              <div className="h-4 glass rounded-full w-1/4"></div>
              <div className="h-16 glass rounded-2xl w-1/2"></div>
            </div>
          ) : (
            <>
              <div className="flex flex-col md:flex-row justify-between items-start md:items-center relative z-10 gap-8">
                <div>
                  <h2 className="text-xs font-black text-slate-500 uppercase tracking-widest mb-4 flex items-center">
                    <span className="w-1.5 h-1.5 rounded-full bg-primary-500 mr-2 shadow-[0_0_8px_rgba(16,185,129,0.8)]"></span>
                    Available Liquidity
                  </h2>
                  <div className="flex items-baseline space-x-3">
                    <p className="text-6xl font-black text-slate-900 dark:text-white tracking-tighter">
                      {parseFloat(wallet.token_balance || 0).toFixed(2)}
                    </p>
                    <span className="text-xl font-bold bg-gradient-to-r from-slate-500 to-slate-700 bg-clip-text text-transparent uppercase tracking-widest">WTX Tokens</span>
                  </div>
                  <div className="mt-6 flex items-center space-x-4">
                    <p className="text-sm font-bold text-slate-500 dark:text-slate-400 bg-black/5 dark:bg-white/5 px-3 py-1.5 rounded-xl border border-black/5 dark:border-white/5">
                      ≈ ₹{parseFloat(wallet.inr_balance || 0).toLocaleString()} <span className="text-[10px] opacity-50 ml-1">Est. Value</span>
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => setShowTopupModal(true)}
                  className="btn-primary flex items-center space-x-3 px-10 py-4 shadow-primary-500/20"
                >
                  <span className="text-xl">💳</span>
                  <span className="uppercase tracking-widest text-xs font-black">Refill Wallet</span>
                </button>
              </div>
              <div className="mt-10 pt-8 border-t border-white/5 flex items-center space-x-2 opacity-40">
                <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Operational Mode:</span>
                <span className="text-[10px] font-black text-amber-500 uppercase tracking-widest bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">Sandboxed Environment</span>
              </div>
            </>
          )}
        </div>

        {/* Transaction History */}
        <div className="glass-card p-0 border-none overflow-hidden">
          <div className="px-8 py-6 border-b border-black/5 dark:border-white/5 flex justify-between items-center">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white uppercase tracking-tight flex items-center">
              <span className="w-2 h-2 rounded-full bg-indigo-500 mr-3"></span>
              Settlement History
            </h2>
            <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest bg-black/5 dark:bg-white/5 px-3 py-1 rounded-full border border-black/5 dark:border-white/5">{transactions.length} Records Detected</span>
          </div>

          {transactionsLoading ? (
            <div className="p-8 space-y-4 animate-pulse">
              {[1, 2, 3].map(i => <div key={i} className="h-12 glass rounded-xl" />)}
            </div>
          ) : transactions.length === 0 ? (
            <div className="text-center py-20">
              <div className="text-4xl mb-4 opacity-20">📜</div>
              <p className="text-sm font-bold text-slate-500 uppercase tracking-widest">No transaction state found</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead>
                  <tr className="bg-black/5 dark:bg-white/[0.02]">
                    <th className="px-8 py-4 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Timestamp</th>
                    <th className="px-8 py-4 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Activity Type</th>
                    <th className="px-8 py-4 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Asset Flow</th>
                    <th className="px-8 py-4 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Reference Hash</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-black/5 dark:divide-white/[0.03]">
                  {transactions.map((tx) => {
                    const isCredit = tx.transaction_type === 'CREDIT'
                    const isTopup = tx.transaction_type === 'TOPUP'
                    const typeColor = isCredit || isTopup ? 'text-emerald-400' : 'text-rose-400'
                    const typeBg = isCredit || isTopup ? 'bg-emerald-500/10 border-emerald-500/20' : 'bg-rose-500/10 border-rose-500/20'
                    const sign = isCredit || isTopup ? '+' : '-'
                    const hasTrade = !!tx.linked_trade_id

                    return (
                      <tr
                        key={tx.id}
                        className={`hover:bg-white/[0.03] transition-colors group ${hasTrade ? 'cursor-pointer' : ''}`}
                        onClick={() => hasTrade && handleTransactionClick(tx.linked_trade_id)}
                      >
                        <td className="px-8 py-6 whitespace-nowrap text-xs font-bold text-slate-400">
                          {format(parseISO(tx.timestamp), 'MMM dd, yyyy · HH:mm')}
                        </td>
                        <td className="px-8 py-6 whitespace-nowrap">
                          <span className={`px-3 py-1 rounded-lg border text-[10px] font-black uppercase tracking-widest ${typeBg} ${typeColor}`}>
                            {isTopup ? 'Inbound Topup' : tx.transaction_type}
                          </span>
                        </td>
                        <td className={`px-8 py-6 whitespace-nowrap text-sm font-black tracking-tight ${typeColor}`}>
                          {sign} {Math.abs(parseFloat(tx.amount)).toFixed(2)} WTX
                        </td>
                        <td className="px-8 py-6 whitespace-nowrap text-xs text-slate-500 font-medium">
                          {hasTrade ? (
                            <span className="text-indigo-400 font-bold group-hover:underline flex items-center">
                              HASH: {tx.linked_trade_id.startsWith('TRADE-') ? tx.linked_trade_id : `TRADE-${tx.linked_trade_id}`}
                              <span className="ml-2 opacity-0 group-hover:opacity-100 transition-opacity">↗️</span>
                            </span>
                          ) : (
                            <span className="opacity-40 font-mono tracking-tighter">{tx.reference_id || 'SYSTEM_INTERNAL'}</span>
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
          <div className="fixed inset-0 bg-black/40 dark:bg-[#020617]/90 backdrop-blur-sm flex items-center justify-center z-[100] p-4 scale-in-center transition-all">
            <div className="glass-card p-10 max-w-lg w-full border-none shadow-2xl">
              <div className="flex justify-between items-start mb-8">
                <div>
                  <h3 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight">Refill Assets</h3>
                  <p className="text-slate-500 text-sm font-medium mt-1">Specify top-up amount for simulation nodes.</p>
                </div>
                <button onClick={() => setShowTopupModal(false)} className="text-slate-400 hover:text-slate-600 dark:hover:text-white transition-colors text-2xl">✕</button>
              </div>

              <div className="space-y-6">
                <div>
                  <label className="block text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] mb-3">
                    Quantity (WTX Tokens)
                  </label>
                  <div className="relative">
                    <span className="absolute left-4 top-1/2 -translate-y-1/2 text-primary-500 font-black">●</span>
                    <input
                      type="number"
                      value={topupAmount}
                      onChange={(e) => setTopupAmount(e.target.value)}
                      placeholder="0.00"
                      className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-2xl px-10 py-4 text-xl font-black text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700"
                      min="0.01"
                      step="0.01"
                    />
                  </div>
                </div>

                <div className="p-4 bg-amber-500/10 border border-amber-500/20 rounded-2xl">
                  <p className="text-[11px] text-amber-200/80 leading-relaxed font-medium">
                    <span className="font-black text-amber-400 uppercase tracking-widest block mb-1">Security Notice</span>
                    Transactions in this mode utilize simulated gas and are recorded on the local development ledger only.
                  </p>
                </div>

                <div className="flex space-x-4 pt-4">
                  <button
                    onClick={() => {
                      setShowTopupModal(false)
                      setTopupAmount('')
                    }}
                    className="flex-1 py-4 text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest glass hover:bg-black/5 dark:hover:bg-white/10 rounded-2xl transition-all border border-black/10 dark:border-white/10"
                  >
                    Discard
                  </button>
                  <button
                    onClick={handleTopup}
                    disabled={topupMutation.isLoading}
                    className="flex-[2] py-4 text-[10px] font-black text-white uppercase tracking-widest bg-primary-500 hover:bg-primary-600 rounded-2xl transition-all shadow-lg shadow-primary-500/20 disabled:opacity-50"
                  >
                    {topupMutation.isLoading ? 'Processing Registry...' : 'Authorize Refill'}
                  </button>
                </div>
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
