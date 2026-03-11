import React, { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { simulationControlAPI } from '../services/simulationControl';
import WeatherControl from '../components/simulation/WeatherControl';
import HouseControlGrid from '../components/simulation/HouseControlGrid';
import Header from '../components/layout/Header';

function SimulationControl() {
  const [state, setState] = useState({
    houses: [],
    weather: {}
  });
  const [loading, setLoading] = useState(true);

  const fetchState = useCallback(async () => {
    try {
      const data = await simulationControlAPI.getState();
      setState(data);
    } catch (err) {
      console.error("Failed to fetch simulation state:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchState();
    const interval = setInterval(fetchState, 5000);
    return () => clearInterval(interval);
  }, [fetchState]);

  const handleUpdateWeather = async (values) => {
    try {
      const newWeather = await simulationControlAPI.updateWeather(values);
      setState(prev => ({ ...prev, weather: { ...prev.weather, ...newWeather } }));
      fetchState();
    } catch (err) {
      console.error("Failed to update weather:", err);
    }
  };

  const handleUpdateHouse = async (houseId, values) => {
    try {
      await simulationControlAPI.updateHouse(houseId, values);
      fetchState();
    } catch (err) {
      console.error("Failed to update house:", err);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-[#020617] flex items-center justify-center transition-colors">
        <div className="w-12 h-12 border-4 border-primary-500/20 border-t-primary-500 rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#020617] text-slate-900 dark:text-slate-200 selection:bg-primary-500/30 transition-colors">
      <Header />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-12">
          <span className="px-3 py-1 bg-primary-500/10 border border-primary-500/20 rounded-full text-[10px] font-black text-primary-500 dark:text-primary-400 uppercase tracking-widest mb-4 inline-block">
            Quantum Engine v4.2
          </span>
          <h1 className="text-5xl font-black text-slate-900 dark:text-white tracking-tighter mb-4">
            Simulation <span className="bg-gradient-to-r from-primary-500 to-indigo-500 bg-clip-text text-transparent">Nexus</span>
          </h1>
          <p className="text-slate-500 dark:text-slate-400 text-lg font-medium max-w-2xl leading-relaxed">
            Orchestrate environmental variables and node behaviors to stress-test grid equilibrium and marketplace liquidity in real-time.
          </p>
        </div>

        <div className="space-y-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <WeatherControl
              weather={state.weather}
              onUpdate={handleUpdateWeather}
            />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <div className="flex items-center space-x-4 mb-8">
              <h2 className="text-xl font-bold text-slate-900 dark:text-white uppercase tracking-tight">Grid Node Configuration</h2>
              <div className="h-px flex-1 bg-black/5 dark:bg-white/5"></div>
            </div>
            <HouseControlGrid
              houses={state.houses}
              onUpdateHouse={handleUpdateHouse}
            />
          </motion.div>
        </div>
      </main>
    </div>
  );
}

export default SimulationControl;
