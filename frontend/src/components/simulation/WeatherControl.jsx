import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';

const Container = styled(motion.div)`
  background: rgba(25, 25, 25, 0.6);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 24px;
`;

const Title = styled.h2`
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 24px;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 12px;
`;

const FormGroup = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
`;

const InputWrapper = styled.div`
  display: flex;
  flex-direction: column;
  gap: 8px;
`;

const Label = styled.label`
  font-size: 0.85rem;
  color: #888;
  font-weight: 500;
`;

const Input = styled.input`
  background: rgba(0, 0, 0, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 12px 16px;
  color: #fff;
  font-family: inherit;
  font-size: 1rem;
  transition: all 0.2s ease;

  &:focus {
    outline: none;
    border-color: #4CAF50;
    box-shadow: 0 0 0 2px rgba(76, 175, 80, 0.1);
  }
`;

const Button = styled(motion.button)`
  background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 12px 24px;
  font-weight: 600;
  cursor: pointer;
  width: 100%;
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;

function WeatherControl({ weather, onUpdate }) {
    const [values, setValues] = useState({
        solar_radiation: 0,
        temperature: 0,
        cloud_coverage: 0
    });

    useEffect(() => {
        if (weather) {
            setValues({
                solar_radiation: weather.solar_radiation || 0,
                temperature: weather.temperature || 0,
                cloud_coverage: weather.cloud_coverage || 0
            });
        }
    }, [weather]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setValues(prev => ({
            ...prev,
            [name]: parseFloat(value)
        }));
    };

    const handleSubmit = () => {
        onUpdate(values);
    };

    return (
        <Container>
            <Title>Weather Overrides</Title>
            <FormGroup>
                <InputWrapper>
                    <Label>Solar Radiation (W/m²)</Label>
                    <Input
                        type="number"
                        name="solar_radiation"
                        value={values.solar_radiation}
                        onChange={handleChange}
                    />
                </InputWrapper>
                <InputWrapper>
                    <Label>Temperature (°C)</Label>
                    <Input
                        type="number"
                        name="temperature"
                        value={values.temperature}
                        onChange={handleChange}
                    />
                </InputWrapper>
                <InputWrapper>
                    <Label>Cloud Coverage (0-1)</Label>
                    <Input
                        type="number"
                        name="cloud_coverage"
                        value={values.cloud_coverage}
                        step="0.1"
                        max="1"
                        min="0"
                        onChange={handleChange}
                    />
                </InputWrapper>
            </FormGroup>
            <Button
                onClick={handleSubmit}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
            >
                Apply Weather Override
            </Button>
        </Container>
    );
}

export default WeatherControl;
