import React, { useState } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';

const TableContainer = styled(motion.div)`
  background: rgba(25, 25, 25, 0.6);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  overflow: hidden;
  margin-top: 24px;
`;

const Table = styled.table`
  width: 100%;
  border-collapse: collapse;
`;

const Th = styled.th`
  text-align: left;
  padding: 16px;
  color: #888;
  font-weight: 500;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
`;

const Td = styled.td`
  padding: 16px;
  color: #fff;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
`;

const Input = styled.input`
  background: rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 8px 12px;
  color: #fff;
  width: 100px;
  
  &:focus {
    outline: none;
    border-color: #4CAF50;
  }
`;

const UpdateButton = styled.button`
  background: rgba(76, 175, 80, 0.2);
  color: #4CAF50;
  border: 1px solid rgba(76, 175, 80, 0.3);
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    background: rgba(76, 175, 80, 0.3);
  }
`;

function HouseRow({ house, onUpdate }) {
    const [params, setParams] = useState({
        solar_capacity_kw: house.solar_capacity_kw,
        base_load_kw: house.base_load_kw,
        battery_capacity_kwh: house.battery_capacity_kwh
    });

    const handleChange = (e) => {
        setParams({
            ...params,
            [e.target.name]: parseFloat(e.target.value)
        });
    };

    return (
        <tr>
            <Td>{house.house_id}</Td>
            <Td>{house.house_address}</Td>
            <Td>
                <Input
                    type="number"
                    name="solar_capacity_kw"
                    value={params.solar_capacity_kw}
                    onChange={handleChange}
                />
            </Td>
            <Td>
                <Input
                    type="number"
                    name="base_load_kw"
                    value={params.base_load_kw}
                    onChange={handleChange}
                />
            </Td>
            <Td>
                <Input
                    type="number"
                    name="battery_capacity_kwh"
                    value={params.battery_capacity_kwh}
                    onChange={handleChange}
                />
            </Td>
            <Td>{house.energy_generated?.toFixed(2)}</Td>
            <Td>{house.energy_consumed?.toFixed(2)}</Td>
            <Td>
                <UpdateButton onClick={() => onUpdate(house.house_id, params)}>
                    Update
                </UpdateButton>
            </Td>
        </tr>
    );
}

function HouseControlTable({ houses, onUpdateHouse }) {
    return (
        <TableContainer>
            <Table>
                <thead>
                    <tr>
                        <Th>ID</Th>
                        <Th>Address</Th>
                        <Th>Solar (kW)</Th>
                        <Th>Base Load (kW)</Th>
                        <Th>Battery (kWh)</Th>
                        <Th>Gen (kWh)</Th>
                        <Th>Cons (kWh)</Th>
                        <Th>Actions</Th>
                    </tr>
                </thead>
                <tbody>
                    {houses.map(house => (
                        <HouseRow
                            key={house.house_id}
                            house={house}
                            onUpdate={onUpdateHouse}
                        />
                    ))}
                </tbody>
            </Table>
        </TableContainer>
    );
}

export default HouseControlTable;
