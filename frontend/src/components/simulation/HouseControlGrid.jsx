import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';

const GridContainer = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 24px;
  margin-top: 32px;
`;

const HouseCard = styled(motion.div)`
  background: var(--bg-card);
  backdrop-filter: blur(24px);
  border: 1px solid var(--border-color);
  border-radius: 28px;
  padding: 30px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);

  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
    border-color: var(--accent);
  }
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 6px;
    height: 100%;
    background: ${props => props.isNetProducer ? '#4CAF50' : '#FF5252'};
    opacity: 0.6;
  }
`;

const CardHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
`;

const HouseInfo = styled.div`
  display: flex;
  flex-direction: column;
  gap: 4px;
`;

const HouseID = styled.span`
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.75rem;
  color: var(--text-secondary);
  letter-spacing: 1px;
`;

const HouseAddress = styled.h3`
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 200px;
`;

const StatusBadge = styled.div`
  padding: 4px 10px;
  border-radius: 100px;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  background: ${props => props.isNetProducer ? 'rgba(76, 175, 80, 0.15)' : 'rgba(255, 82, 82, 0.15)'};
  color: ${props => props.isNetProducer ? '#4CAF50' : '#FF5252'};
  border: 1px solid ${props => props.isNetProducer ? 'rgba(76, 175, 80, 0.2)' : 'rgba(255, 82, 82, 0.2)'};
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
`;

const StatItem = styled.div`
  display: flex;
  flex-direction: column;
  gap: 4px;
`;

const StatLabel = styled.span`
  font-size: 0.75rem;
  color: var(--text-secondary);
`;

const StatValue = styled.span`
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 4px;
`;

const ControlGroup = styled.div`
  display: flex;
  flex-direction: column;
  gap: 16px;
`;

const SliderWrapper = styled.div`
  display: flex;
  flex-direction: column;
  gap: 8px;
`;

const SliderLabel = styled.div`
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
  color: var(--text-secondary);
`;

const Slider = styled.input`
  -webkit-appearance: none;
  width: 100%;
  height: 6px;
  background: rgba(0, 0, 0, 0.1);
  .dark & {
    background: rgba(255, 255, 255, 0.05);
  }
  border-radius: 10px;
  outline: none;

  &::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 16px;
    height: 16px;
    background: var(--accent);
    border: 3px solid #fff;
    .dark & {
      border-color: #0f172a;
    }
    border-radius: 50%;
    cursor: pointer;
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.3);
  }
`;

const UpdateButton = styled(motion.button)`
  background: ${props => props.hasChanges ? 'rgba(76, 175, 80, 0.15)' : 'transparent'};
  color: ${props => props.hasChanges ? '#4CAF50' : 'var(--text-secondary)'};
  border: 1px solid ${props => props.hasChanges ? 'rgba(76, 175, 80, 0.3)' : 'var(--border-color)'};
  padding: 10px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  width: 100%;
  margin-top: 8px;

  &:hover {
    background: ${props => props.hasChanges ? 'rgba(76, 175, 80, 0.25)' : 'transparent'};
    border-color: ${props => props.hasChanges ? '#4CAF50' : 'rgba(255, 255, 255, 0.1)'};
  }
`;

function HouseCardItem({ house, onUpdate }) {
  const [params, setParams] = useState({
    solar_capacity_kw: house.solar_capacity_kw,
    base_load_kw: house.base_load_kw,
    battery_capacity_kwh: house.battery_capacity_kwh
  });

  const [hasChanges, setHasChanges] = useState(false);

  useEffect(() => {
    setParams({
      solar_capacity_kw: house.solar_capacity_kw,
      base_load_kw: house.base_load_kw,
      battery_capacity_kwh: house.battery_capacity_kwh
    });
    setHasChanges(false);
  }, [house.solar_capacity_kw, house.base_load_kw, house.battery_capacity_kwh]);

  const handleSliderChange = (e) => {
    const { name, value } = e.target;
    setParams(prev => ({
      ...prev,
      [name]: parseFloat(value)
    }));
    setHasChanges(true);
  };

  const isNetProducer = (house.energy_generated || 0) > (house.energy_consumed || 0);

  return (
    <HouseCard
      isNetProducer={isNetProducer}
      layout
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
    >
      <CardHeader>
        <HouseInfo>
          <HouseID>
            NODE_{house.house_id.toString().padStart(3, '0')} 
            {house.owner_name && ` • ${house.owner_name}`}
          </HouseID>
          <HouseAddress title={house.house_address}>{house.house_address}</HouseAddress>
        </HouseInfo>
        <StatusBadge isNetProducer={isNetProducer}>
          {isNetProducer ? 'Surplus' : 'Deficit'}
        </StatusBadge>
      </CardHeader>

      <StatsGrid>
        <StatItem>
          <StatLabel>Generation</StatLabel>
          <StatValue style={{ color: '#4CAF50' }}>
            {(house.energy_generated || 0).toFixed(2)} <span style={{ fontSize: '0.7rem', color: '#666' }}>kWh</span>
          </StatValue>
        </StatItem>
        <StatItem>
          <StatLabel>Consumption</StatLabel>
          <StatValue style={{ color: '#FF5252' }}>
            {(house.energy_consumed || 0).toFixed(2)} <span style={{ fontSize: '0.7rem', color: '#666' }}>kWh</span>
          </StatValue>
        </StatItem>
        <StatItem style={{ gridColumn: '1 / -1' }}>
          <StatLabel>Surplus</StatLabel>
          <StatValue style={{ color: (house.energy_surplus || 0) >= 0 ? '#4CAF50' : '#FF5252' }}>
            {(house.energy_surplus || 0).toFixed(2)} <span style={{ fontSize: '0.7rem', color: '#666' }}>kWh</span>
          </StatValue>
        </StatItem>
      </StatsGrid>

      <ControlGroup>
        <SliderWrapper>
          <SliderLabel>
            <span>Solar Capacity</span>
            <span>{params.solar_capacity_kw} kW</span>
          </SliderLabel>
          <Slider
            type="range"
            name="solar_capacity_kw"
            min="0"
            max="20"
            step="0.5"
            value={params.solar_capacity_kw}
            onChange={handleSliderChange}
          />
        </SliderWrapper>

        <SliderWrapper>
          <SliderLabel>
            <span>Base Load</span>
            <span>{params.base_load_kw.toFixed(2)} kW</span>
          </SliderLabel>
          <Slider
            type="range"
            name="base_load_kw"
            min="0"
            max="5"
            step="0.01"
            value={params.base_load_kw}
            onChange={handleSliderChange}
          />
        </SliderWrapper>

        <SliderWrapper>
          <SliderLabel>
            <span>Battery</span>
            <span>{params.battery_capacity_kwh} kWh</span>
          </SliderLabel>
          <Slider
            type="range"
            name="battery_capacity_kwh"
            min="0"
            max="30"
            step="1"
            value={params.battery_capacity_kwh}
            onChange={handleSliderChange}
          />
        </SliderWrapper>

        <UpdateButton
          hasChanges={hasChanges}
          onClick={() => {
            if (hasChanges) {
              onUpdate(house.house_id, params);
              setHasChanges(false);
            }
          }}
          whileHover={hasChanges ? { scale: 1.02 } : {}}
          whileTap={hasChanges ? { scale: 0.98 } : {}}
        >
          {hasChanges ? 'Update Node' : 'No Changes'}
        </UpdateButton>
      </ControlGroup>
    </HouseCard>
  );
}

function HouseControlGrid({ houses, onUpdateHouse }) {
  return (
    <GridContainer>
      <AnimatePresence mode="popLayout">
        {houses.map(house => (
          <HouseCardItem
            key={house.house_id}
            house={house}
            onUpdate={onUpdateHouse}
          />
        ))}
      </AnimatePresence>
    </GridContainer>
  );
}

export default HouseControlGrid;
