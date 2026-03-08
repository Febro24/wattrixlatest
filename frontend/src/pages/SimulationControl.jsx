import React, { useState, useEffect, useCallback } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { simulationControlAPI } from '../services/simulationControl';
import WeatherControl from '../components/simulation/WeatherControl';
import HouseControlTable from '../components/simulation/HouseControlTable';

const PageContainer = styled.div`
  min-height: 100vh;
  background: #000;
  padding: 40px;
  color: #fff;
`;

const Header = styled.div`
  margin-bottom: 40px;
`;

const Title = styled.h1`
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #fff 0%, #888 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
`;

const Subtitle = styled.p`
  color: #888;
  font-size: 1.1rem;
`;

const Grid = styled.div`
  display: grid;
  gap: 32px;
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
        // Poll every 5 seconds to keep up with background simulation steps
        const interval = setInterval(fetchState, 5000);
        return () => clearInterval(interval);
    }, [fetchState]);

    const handleUpdateWeather = async (values) => {
        try {
            const newWeather = await simulationControlAPI.updateWeather(values);
            setState(prev => ({ ...prev, weather: { ...prev.weather, ...newWeather } }));
            fetchState(); // Refresh full state to see impact on houses
        } catch (err) {
            console.error("Failed to update weather:", err);
            alert("Failed to update weather");
        }
    };

    const handleUpdateHouse = async (houseId, values) => {
        try {
            await simulationControlAPI.updateHouse(houseId, values);
            fetchState();
        } catch (err) {
            console.error("Failed to update house:", err);
            alert("Failed to update house");
        }
    };

    if (loading) return <PageContainer>Loading...</PageContainer>;

    return (
        <PageContainer>
            <Header>
                <Title>Simulation Control Panel</Title>
                <Subtitle>Manage and override simulation parameters in real-time</Subtitle>
            </Header>

            <Grid>
                <WeatherControl
                    weather={state.weather}
                    onUpdate={handleUpdateWeather}
                />

                <HouseControlTable
                    houses={state.houses}
                    onUpdateHouse={handleUpdateHouse}
                />
            </Grid>
        </PageContainer>
    );
}

export default SimulationControl;
