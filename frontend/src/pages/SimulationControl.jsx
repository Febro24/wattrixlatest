import React, { useState, useEffect, useCallback } from 'react';
import styled, { createGlobalStyle } from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { simulationControlAPI } from '../services/simulationControl';
import WeatherControl from '../components/simulation/WeatherControl';
import HouseControlGrid from '../components/simulation/HouseControlGrid';

const GlobalStyles = createGlobalStyle`
  body {
    background: #080808;
    overflow-x: hidden;
  }
`;

const PageContainer = styled.div`
  min-height: 100vh;
  padding: 60px 40px;
  max-width: 1400px;
  margin: 0 auto;
  position: relative;
  z-index: 1;

  &::before {
    content: '';
    position: fixed;
    top: -20%;
    left: -10%;
    width: 60%;
    height: 80%;
    background: radial-gradient(circle, rgba(76, 175, 80, 0.05) 0%, transparent 70%);
    z-index: -1;
    pointer-events: none;
  }

  &::after {
    content: '';
    position: fixed;
    bottom: -20%;
    right: -10%;
    width: 60%;
    height: 80%;
    background: radial-gradient(circle, rgba(46, 125, 50, 0.05) 0%, transparent 70%);
    z-index: -1;
    pointer-events: none;
  }
`;

const Header = styled.div`
  margin-bottom: 60px;
  display: flex;
  flex-direction: column;
  gap: 12px;
`;

const Badge = styled.div`
  background: rgba(76, 175, 80, 0.1);
  color: #4CAF50;
  border: 1px solid rgba(76, 175, 80, 0.2);
  padding: 6px 12px;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 700;
  width: fit-content;
  text-transform: uppercase;
  letter-spacing: 1px;
`;

const Title = styled.h1`
  font-size: 3.5rem;
  font-weight: 800;
  margin: 0;
  background: linear-gradient(135deg, #fff 0%, #aaa 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -1.5px;
`;

const Subtitle = styled.p`
  color: #666;
  font-size: 1.1rem;
  font-weight: 400;
  max-width: 600px;
  line-height: 1.6;
`;

const Grid = styled.div`
  display: grid;
  gap: 48px;
`;

const SectionTitle = styled.h2`
  font-size: 1.25rem;
  font-weight: 600;
  color: #fff;
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 12px;
  opacity: 0.8;

  &::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(255, 255, 255, 0.1), transparent);
  }
`;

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

    if (loading) return <PageContainer>Loading...</PageContainer>;

    return (
        <PageContainer>
            <GlobalStyles />
            <Header>
                <Badge>Real-time Simulation Engine</Badge>
                <Title>Control Panel</Title>
                <Subtitle>
                    Tweak environmental and local parameters to observe the impact on grid reliability and trade efficiency.
                </Subtitle>
            </Header>

            <Grid>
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
                    <SectionTitle>Grid Node Configuration</SectionTitle>
                    <HouseControlGrid
                        houses={state.houses}
                        onUpdateHouse={handleUpdateHouse}
                    />
                </motion.div>
            </Grid>
        </PageContainer>
    );
}

export default SimulationControl;

