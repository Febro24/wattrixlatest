/**
 * API configuration for backend endpoints
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

export const API_ENDPOINTS = {
  // Energy Trading
  PROSUMERS: '/energy/prosumers/',
  PROSUMER_CURRENT: '/energy/prosumers/current/',
  PROSUMER_STATS: (id) => `/energy/prosumers/${id}/stats/`,
  PROSUMER_FORECAST: (id) => `/energy/prosumers/${id}/forecast/`,
  ENERGY_DATA: '/energy/energy-data/',
  ENERGY_DATA_SUMMARY: '/energy/energy-data/summary/',
  SIMULATION_DATA: '/energy/simulation-data/',
  SIMULATION_DATA_SUMMARY: '/energy/simulation-data/summary/',
  LISTINGS: '/energy/listings/',
  TRANSACTIONS: '/energy/transactions/',
  ENERGY_REQUEST: '/energy/request/',
  ALL_DATA: '/energy/all-data/',
  TRADE_INVOICE: (tradeId) => `/energy/trades/${tradeId}/invoice/`,

  // Wallet
  WALLET: '/energy/wallet/',
  WALLET_TRANSACTIONS: '/energy/wallet/transactions/',
  WALLET_TOPUP: '/energy/wallet/topup/',

  // Authentication
  AUTH_TOKEN: '/users/api-token-auth/',
  AUTH_SIGNUP: '/users/signup/',
  AUTH_METAMASK_MESSAGE: '/users/login/metamask/message/',
  AUTH_METAMASK_LOGIN: '/users/login/metamask/',
  AUTH_LINK_WALLET: '/users/link-wallet/',
  AUTH_DELETE_ACCOUNT: '/users/delete-account/',


  // Blockchain
  BLOCKCHAIN_STATUS: '/blockchain/status/',
  BLOCKCHAIN_PROSUMER_ID: '/blockchain/prosumer-id/',

  // Live simulation state (real-time editable)
  SIMULATION_CURRENT_STATE: '/simulation/current-state/',
  SIMULATION_UPDATE_HOUSE: '/simulation/update-house/',
}

export default API_BASE_URL

