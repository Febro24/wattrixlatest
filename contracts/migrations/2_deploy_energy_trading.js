// 2_deploy_energy_trading.js
const EnergyTrading = artifacts.require("EnergyTrading");

module.exports = function (deployer) {
  deployer.deploy(EnergyTrading);
};