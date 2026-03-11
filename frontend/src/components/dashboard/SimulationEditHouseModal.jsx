/**
 * Modal to edit live simulation parameters for a house.
 * Save calls POST /api/simulation/update-house/ and refreshes that house only.
 */
import { useState, useEffect } from 'react'
import { useMutation, useQueryClient } from 'react-query'
import { simulationAPI } from '../../services/api'

function SimulationEditHouseModal({ isOpen, onClose, house, liveMetrics, onSuccess }) {
  const queryClient = useQueryClient()
  const [form, setForm] = useState({
    solar_capacity_kw: '',
    base_load_kw: '',
    battery_capacity_kwh: '',
  })

  useEffect(() => {
    if (isOpen && house) {
      const s = liveMetrics || {}
      setForm({
        solar_capacity_kw: String(s.solar_capacity_kw ?? ''),
        base_load_kw: String(s.base_load_kw ?? ''),
        battery_capacity_kwh: String(s.battery_capacity_kwh ?? ''),
      })
    }
  }, [isOpen, house, liveMetrics])

  const updateMutation = useMutation(
    (data) => simulationAPI.updateHouse(house?.id, data),
    {
      onSuccess: (data) => {
        queryClient.invalidateQueries('simulationCurrentState')
        onSuccess?.(data)
        onClose()
      },
    }
  )

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    updateMutation.mutate({
      solar_capacity_kw: form.solar_capacity_kw ? parseFloat(form.solar_capacity_kw) : undefined,
      base_load_kw: form.base_load_kw ? parseFloat(form.base_load_kw) : undefined,
      battery_capacity_kwh: form.battery_capacity_kwh ? parseFloat(form.battery_capacity_kwh) : undefined,
    })
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-[1000] overflow-y-auto" aria-modal="true" role="dialog">
      <div className="flex min-h-screen items-center justify-center p-4">
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm" aria-hidden="true" onClick={onClose} />
        <div className="relative z-10 w-full max-w-md glass-card border-none scale-in-center overflow-hidden">
          <div className="p-8">
            <h2 className="text-xl font-black text-slate-900 dark:text-white mb-2 uppercase tracking-tight">
              Edit Simulation Node {house?.id}
            </h2>
            <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mb-8">
              Live simulation throughput adjustments.
            </p>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1">Solar capacity (kW)</label>
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={form.solar_capacity_kw}
                  onChange={(e) => handleChange('solar_capacity_kw', e.target.value)}
                  className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
                />
              </div>
              <div>
                <label className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1">Base load (kW)</label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={form.base_load_kw}
                  onChange={(e) => handleChange('base_load_kw', e.target.value)}
                  className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
                />
              </div>
              <div>
                <label className="block text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 px-1">Battery capacity (kWh)</label>
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={form.battery_capacity_kwh}
                  onChange={(e) => handleChange('battery_capacity_kwh', e.target.value)}
                  className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
                />
              </div>
              <div className="flex justify-end gap-4 pt-6">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-6 py-3 glass text-slate-600 dark:text-slate-400 hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10 text-[10px] font-black uppercase tracking-widest"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={updateMutation.isLoading}
                  className="px-6 py-3 bg-primary-500 hover:bg-primary-600 text-white rounded-xl shadow-lg shadow-primary-500/20 transition-all transform active:scale-95 disabled:opacity-30 disabled:grayscale text-[10px] font-black uppercase tracking-widest"
                >
                  {updateMutation.isLoading ? 'Syncing...' : 'Save Parameters'}
                </button>
              </div>
              {updateMutation.isError && (
                <p className="text-[10px] font-black text-rose-500 uppercase tracking-tight mt-4 text-center">
                  SYNC_ERROR: {updateMutation.error?.response?.data?.error || 'Save failed'}
                </p>
              )}
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}

export default SimulationEditHouseModal
