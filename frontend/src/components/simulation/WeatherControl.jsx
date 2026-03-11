import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';

const Container = styled(motion.div)`
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: 32px;
  padding: 40px;
  box-shadow: 0 40px 100px rgba(0, 0, 0, 0.4);
  position: relative;
  overflow: hidden;

  &::after {
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    width: 200px;
    height: 200px;
    background: radial-gradient(circle, var(--accent) 0%, transparent 70%);
    opacity: 0.05;
    pointer-events: none;
  }
`;

const Header = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
`;

const Title = styled.h2`
  font-size: 1.75rem;
  font-weight: 800;
  color: var(--text-primary);
  letter-spacing: -1px;
  display: flex;
  align-items: center;
  gap: 16px;
  text-transform: uppercase;

  &::before {
    content: '';
    display: block;
    width: 6px;
    height: 28px;
    background: var(--accent);
    border-radius: 4px;
    box-shadow: 0 0 15px var(--accent);
  }
`;

const ValuesGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
`;

const ControlCard = styled(motion.div)`
  background: rgba(0, 0, 0, 0.05);
  .dark & {
    background: rgba(255, 255, 255, 0.02);
  }
  border: 1px solid var(--border-color);
  border-radius: 24px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);

  &:hover {
    background: rgba(0, 0, 0, 0.08);
    .dark & {
      background: rgba(255, 255, 255, 0.05);
      border-color: rgba(255, 255, 255, 0.1);
    }
    transform: translateY(-4px) scale(1.02);
  }
`;

const LabelGroup = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
`;

const CardLabel = styled.span`
  color: var(--text-secondary);
  font-size: 0.9rem;
  font-weight: 500;
`;

const CardValue = styled.span`
  color: var(--text-primary);
  font-family: 'JetBrains Mono', monospace;
  font-weight: 600;
  font-size: 1.1rem;
`;

const Slider = styled.input`
  -webkit-appearance: none;
  width: 100%;
  height: 8px;
  background: rgba(0, 0, 0, 0.1);
  .dark & {
    background: rgba(255, 255, 255, 0.05);
  }
  border-radius: 10px;
  outline: none;
  cursor: pointer;

  &::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 22px;
    height: 22px;
    background: var(--accent);
    border: 3px solid #fff;
    .dark & {
      border-color: #0f172a;
    }
    border-radius: 50%;
    cursor: pointer;
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.4);
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  }

  &::-webkit-slider-thumb:hover {
    transform: scale(1.2);
    box-shadow: 0 0 30px rgba(16, 185, 129, 0.6);
  }
`;

const ApplyButton = styled(motion.button)`
  background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 16px 24px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  width: 100%;
  box-shadow: 0 10px 20px rgba(76, 175, 80, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

// Helper for icons if needed (SVG)
const WeatherIcon = ({ type }) => {
    switch (type) {
        case 'solar':
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFA726" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="5" /><line x1="12" y1="1" x2="12" y2="3" /><line x1="12" y1="21" x2="12" y2="23" /><line x1="4.22" y1="4.22" x2="5.64" y2="5.64" /><line x1="18.36" y1="18.36" x2="19.78" y2="19.78" /><line x1="1" y1="12" x2="3" y2="12" /><line x1="21" y1="12" x2="23" y2="12" /><line x1="4.22" y1="19.78" x2="5.64" y2="18.36" /><line x1="18.36" y1="5.64" x2="19.78" y2="4.22" />
                </svg>
            );
        case 'temp':
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FF5252" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z" />
                </svg>
            );
        case 'cloud':
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#90CAF9" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z" />
                </svg>
            );
        default: return null;
    }
}

function WeatherControl({ weather, onUpdate }) {
    const [values, setValues] = useState({
        solar_radiation: 0,
        temperature: 0,
        cloud_coverage: 0
    });
    const [isChanged, setIsChanged] = useState(false);

    useEffect(() => {
        if (weather) {
            setValues({
                solar_radiation: weather.solar_radiation || 0,
                temperature: weather.temperature || 0,
                cloud_coverage: weather.cloud_coverage || 0
            });
            setIsChanged(false);
        }
    }, [weather]);

    const handleSliderChange = (name, value) => {
        setValues(prev => ({
            ...prev,
            [name]: parseFloat(value)
        }));
        setIsChanged(true);
    };

    const handleSubmit = () => {
        onUpdate(values);
        setIsChanged(false);
    };

    return (
        <Container
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
        >
            <Header>
                <Title>Atmospheric Control</Title>
            </Header>

            <ValuesGrid>
                <ControlCard>
                    <LabelGroup>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <WeatherIcon type="solar" />
                            <CardLabel>Solar Radiation</CardLabel>
                        </div>
                        <CardValue>{values.solar_radiation.toFixed(0)} W/m²</CardValue>
                    </LabelGroup>
                    <Slider
                        type="range"
                        min="0"
                        max="1000"
                        step="1"
                        value={values.solar_radiation}
                        onChange={(e) => handleSliderChange('solar_radiation', e.target.value)}
                    />
                </ControlCard>

                <ControlCard>
                    <LabelGroup>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <WeatherIcon type="temp" />
                            <CardLabel>Temperature</CardLabel>
                        </div>
                        <CardValue>{values.temperature.toFixed(1)} °C</CardValue>
                    </LabelGroup>
                    <Slider
                        type="range"
                        min="-10"
                        max="50"
                        step="0.1"
                        value={values.temperature}
                        onChange={(e) => handleSliderChange('temperature', e.target.value)}
                    />
                </ControlCard>

                <ControlCard>
                    <LabelGroup>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <WeatherIcon type="cloud" />
                            <CardLabel>Cloud Coverage</CardLabel>
                        </div>
                        <CardValue>{(values.cloud_coverage * 100).toFixed(0)}%</CardValue>
                    </LabelGroup>
                    <Slider
                        type="range"
                        min="0"
                        max="1"
                        step="0.01"
                        value={values.cloud_coverage}
                        onChange={(e) => handleSliderChange('cloud_coverage', e.target.value)}
                    />
                </ControlCard>
            </ValuesGrid>

            <ApplyButton
                onClick={handleSubmit}
                disabled={!isChanged}
                whileHover={isChanged ? { scale: 1.02, boxShadow: '0 15px 30px rgba(76, 175, 80, 0.3)' } : {}}
                whileTap={isChanged ? { scale: 0.98 } : {}}
            >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="23 4 23 10 17 10" /><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
                </svg>
                Apply Atmosphere Overrides
            </ApplyButton>
        </Container>
    );
}

export default WeatherControl;
