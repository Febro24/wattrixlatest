/**
 * API configuration for backend endpoints
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

export const API_ENDPOINTS = {
  // Energy Trading
  PROSUMERS: '/energy/prosumers/',
  PROSUMER_STATS: (id) => `/energy/prosumers/${id}/stats/`,
  ENERGY_DATA: '/energy/energy-data/',
  ENERGY_DATA_SUMMARY: '/energy/energy-data/summary/',
  LISTINGS: '/energy/listings/',
  TRANSACTIONS: '/energy/transactions/',
  
  // Authentication
  AUTH_TOKEN: '/users/api-token-auth/',
  
  // Blockchain
  BLOCKCHAIN_STATUS: '/blockchain/status/',
  BLOCKCHAIN_PROSUMER_ID: '/blockchain/prosumer-id/',
}

export default API_BASE_URL

