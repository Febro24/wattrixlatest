import api from './api';

export const simulationControlAPI = {
    getState: async () => {
        const response = await api.get('simulation/control/state/');
        return response.data;
    },

    updateHouse: async (houseId, data) => {
        // data: { solar_capacity_kw, base_load_kw, battery_capacity_kwh }
        const response = await api.post('simulation/control/update-house/', {
            house_id: houseId,
            ...data
        });
        return response.data;
    },

    updateWeather: async (data) => {
        // data: { solar_radiation, temperature, cloud_coverage }
        const response = await api.post('simulation/control/update-weather/', data);
        return response.data;
    }
};
