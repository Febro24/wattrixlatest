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
    <div className="fixed inset-0 z-50 overflow-y-auto" aria-modal="true" role="dialog">
      <div className="flex min-h-screen items-center justify-center p-4">
        <div className="fixed inset-0 bg-black/50" aria-hidden="true" onClick={onClose} />
        <div className="relative z-10 w-full max-w-md rounded-lg bg-white shadow-xl">
          <div className="p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-1">
              Edit simulation – House {house?.id}
            </h2>
            <p className="text-sm text-gray-500 mb-4">
              Changes apply to the live simulation only; historical data is not modified.
            </p>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Solar capacity (kW)</label>
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={form.solar_capacity_kw}
                  onChange={(e) => handleChange('solar_capacity_kw', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Base load (kW)</label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={form.base_load_kw}
                  onChange={(e) => handleChange('base_load_kw', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Battery capacity (kWh)</label>
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={form.battery_capacity_kwh}
                  onChange={(e) => handleChange('battery_capacity_kwh', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={updateMutation.isLoading}
                  className="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-md hover:bg-primary-700 disabled:opacity-50"
                >
                  {updateMutation.isLoading ? 'Saving...' : 'Save'}
                </button>
              </div>
              {updateMutation.isError && (
                <p className="text-sm text-red-600">
                  {updateMutation.error?.response?.data?.error || 'Save failed'}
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
