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
    <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-[1000] p-4 transition-all">
      <div className="glass-card max-w-2xl w-full max-h-[90vh] overflow-y-auto border-none scale-in-center print-area">
        <div className="p-8">
          <div className="flex justify-between items-start mb-6">
            <h2 className="text-xl font-black text-slate-900 dark:text-white uppercase tracking-tight">Trade Invoice</h2>
            <button
              onClick={onClose}
              className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-3xl transition-colors"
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
              <div className="border-b border-black/5 dark:border-white/5 pb-6">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="text-[10px] text-slate-500 uppercase font-black tracking-widest mb-1">Trade ID</p>
                    <p className="text-lg font-black text-slate-900 dark:text-white">{invoice.trade_id}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-[10px] text-slate-500 uppercase font-black tracking-widest mb-1">Invoice Date</p>
                    <p className="text-sm font-bold text-slate-600 dark:text-slate-300">
                      {format(parseISO(invoice.invoice_date), 'MMM dd, yyyy HH:mm')}
                    </p>
                  </div>
                </div>
              </div>

              {/* Buyer & Seller */}
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-black/5 dark:bg-white/5 border border-black/5 dark:border-white/5 rounded-2xl p-5">
                  <h3 className="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-3">Buyer</h3>
                  <p className="text-sm font-black text-slate-900 dark:text-white mb-1">
                    {invoice.buyer.username}
                  </p>
                  <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">{invoice.buyer.house_address}</p>
                </div>
                <div className="bg-black/5 dark:bg-white/5 border border-black/5 dark:border-white/5 rounded-2xl p-5">
                  <h3 className="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-3">Seller</h3>
                  <p className="text-sm font-black text-slate-900 dark:text-white mb-1">
                    {invoice.seller.username}
                  </p>
                  <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">{invoice.seller.house_address}</p>
                </div>
              </div>

              {/* Energy Details */}
              <div className="bg-black/5 dark:bg-white/5 border border-black/5 dark:border-white/5 rounded-2xl p-5">
                <h3 className="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-4">Energy Details</h3>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-500 uppercase tracking-tight">Energy Amount</span>
                    <span className="text-sm font-black text-slate-900 dark:text-white">
                      {parseFloat(invoice.energy_details.amount_kwh).toFixed(3)} <span className="text-[10px] opacity-60">kWh</span>
                    </span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-500 uppercase tracking-tight">Price per kWh (On-Chain)</span>
                    <span className="text-sm font-black text-slate-600 dark:text-slate-300">
                      {(invoice.energy_details.price_per_kwh_wei / 1e18).toFixed(6)} <span className="text-[10px] opacity-60">ETH</span>
                    </span>
                  </div>
                  <div className="flex justify-between items-center border-t border-black/5 dark:border-white/5 pt-3">
                    <span className="text-xs font-black text-slate-900 dark:text-white uppercase tracking-widest">Total Price (Slab Based)</span>
                    <span className="text-lg font-black text-primary-500">
                      ₹{parseFloat(invoice.payment_details.tokens_spent).toFixed(2)} <span className="text-xs opacity-60 font-medium">INR</span>
                    </span>
                  </div>
                </div>
              </div>

              {/* Payment Details */}
              <div className="bg-black/5 dark:bg-white/5 border border-black/5 dark:border-white/5 rounded-2xl p-5">
                <h3 className="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-4">Network Payment</h3>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-500 uppercase tracking-tight">Rate ({invoice.payment_details.pricing_model === 'DOMESTIC_SLABS' ? 'Slab' : 'Fixed'})</span>
                    <span className="text-sm font-black text-slate-900 dark:text-white">
                      {parseFloat(invoice.payment_details.tokens_per_kwh_base || invoice.payment_details.tokens_per_kwh || 0).toFixed(2)} <span className="text-[10px] opacity-60">TOKENS/kWh</span>
                    </span>
                  </div>
                  <div className="flex justify-between items-center border-t border-black/5 dark:border-white/5 pt-3">
                    <span className="text-xs font-black text-slate-900 dark:text-white uppercase tracking-widest">Settlement</span>
                    <span className="text-lg font-black text-amber-500">
                      {parseFloat(invoice.payment_details.tokens_spent).toFixed(2)} <span className="text-xs opacity-60 uppercase tracking-tighter">tokens</span>
                    </span>
                  </div>
                </div>
              </div>

              {/* Environmental Impact */}
              <div className="bg-emerald-500/5 dark:bg-emerald-500/10 border border-emerald-500/20 rounded-2xl p-5">
                <h3 className="text-[10px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-widest mb-4 flex items-center">
                  <span className="mr-2">🌱</span> Global Impact
                </h3>
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-slate-600 dark:text-slate-300">
                      {invoice.environmental_impact.description}
                    </span>
                    <span className="text-xl font-black text-emerald-600 dark:text-emerald-400">
                      {parseFloat(invoice.environmental_impact.co2_saved_kg).toFixed(3)} <span className="text-xs font-medium uppercase tracking-tighter">kg CO₂</span>
                    </span>
                  </div>
                  <p className="text-[10px] text-emerald-600/70 dark:text-emerald-400/60 font-black uppercase tracking-widest mt-2 overflow-hidden text-ellipsis">
                    Equiv. {parseFloat(invoice.environmental_impact.co2_saved_kg * 2.20462).toFixed(3)} lbs emission reduction
                  </p>
                </div>
              </div>

              {/* Blockchain Info (if available) */}
              {invoice.blockchain?.transaction_hash && (
                <div className="bg-black/5 dark:bg-black/20 border border-black/5 dark:border-white/5 rounded-2xl p-5">
                  <h3 className="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2">Immutable Ledger Proof</h3>
                  <p className="text-[10px] text-slate-600 dark:text-slate-400 break-all font-mono opacity-60">
                    HASH: {invoice.blockchain.transaction_hash}
                  </p>
                </div>
              )}

              {/* Actions */}
              <div className="flex justify-end items-center space-x-4 pt-6 border-t border-black/5 dark:border-white/5 no-print">
                <button
                  onClick={() => {
                    const printContent = document.querySelector('.print-area');
                    const iframe = document.createElement('iframe');
                    iframe.style.position = 'fixed';
                    iframe.style.right = '0';
                    iframe.style.bottom = '0';
                    iframe.style.width = '0';
                    iframe.style.height = '0';
                    iframe.style.border = '0';
                    document.body.appendChild(iframe);
                    
                    const iframeDoc = iframe.contentWindow.document;
                    iframeDoc.open();
                    
                    const styleTags = document.querySelectorAll('style, link[rel="stylesheet"]');
                    let stylesHtml = '';
                    styleTags.forEach(tag => {
                      stylesHtml += tag.outerHTML;
                    });
                    
                    iframeDoc.write(`
                      <html>
                        <head>
                          <title>Trade Invoice - ${invoice.trade_id}</title>
                          ${stylesHtml}
                          <style>
                            @page { margin: 20px; size: auto; }
                            body { background: transparent !important; margin: 0; padding: 20px; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
                            .no-print { display: none !important; }
                            .print-area { position: static !important; max-height: none !important; width: 100% !important; border: 1px solid rgba(0,0,0,0.1) !important; transform: none !important; }
                            .dark .print-area { border: 1px solid rgba(255,255,255,0.1) !important; }
                          </style>
                        </head>
                        <body class="${document.documentElement.className}">
                          ${printContent.outerHTML}
                        </body>
                      </html>
                    `);
                    iframeDoc.close();
                    
                    iframe.onload = () => {
                      setTimeout(() => {
                        iframe.contentWindow.focus();
                        iframe.contentWindow.print();
                        setTimeout(() => document.body.removeChild(iframe), 1000);
                      }, 500);
                    };
                  }}
                  className="px-6 py-3 bg-slate-100 dark:bg-white/10 hover:bg-slate-200 dark:hover:bg-white/20 text-slate-700 dark:text-slate-200 rounded-xl transition-all transform active:scale-95 text-[10px] font-black uppercase tracking-widest flex items-center"
                >
                  <span className="mr-2">📥</span> Download PDF
                </button>
                <button
                  onClick={onClose}
                  className="px-8 py-3 bg-primary-500 hover:bg-primary-600 text-white rounded-xl shadow-lg shadow-primary-500/20 transition-all transform active:scale-95 text-[10px] font-black uppercase tracking-widest"
                >
                  Dismiss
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
