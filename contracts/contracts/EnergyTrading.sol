// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title EnergyTrading
 * @notice Smart contract for peer-to-peer renewable energy trading system
 * @dev Allows houses to register as prosumers, list energy surplus, and trade energy
 */
contract EnergyTrading {
    // ============ State Variables ============
    
    /// @notice Counter for unique prosumer IDs
    uint256 private _prosumerIdCounter;
    
    /// @notice Counter for unique listing IDs
    uint256 private _listingIdCounter;
    
    /// @notice Counter for unique transaction IDs
    uint256 private _transactionIdCounter;
    
    /// @notice Address of the contract owner (for administrative functions)
    address public owner;
    
    /// @notice Minimum energy amount that can be listed (in kWh, scaled by 1e18)
    uint256 public constant MIN_ENERGY_AMOUNT = 0.1 ether; // 0.1 kWh
    
    /// @notice Maximum energy amount that can be listed in a single transaction (in kWh, scaled by 1e18)
    uint256 public constant MAX_ENERGY_AMOUNT = 10000 ether; // 10000 kWh
    
    // ============ Structs ============
    
    /**
     * @notice Prosumer (house) information
     * @param id Unique identifier for the prosumer
     * @param houseAddress Physical address of the house
     * @param registeredAt Timestamp when the prosumer was registered
     * @param isActive Whether the prosumer is currently active
     * @param totalEnergySold Total energy sold by this prosumer (in kWh)
     * @param totalEnergyBought Total energy bought by this prosumer (in kWh)
     */
    struct Prosumer {
        uint256 id;
        string houseAddress;
        uint256 registeredAt;
        bool isActive;
        uint256 totalEnergySold;
        uint256 totalEnergyBought;
    }
    
    /**
     * @notice Energy listing information
     * @param id Unique identifier for the listing
     * @param sellerId ID of the prosumer selling energy
     * @param sellerAddress Address of the seller
     * @param energyAmount Amount of energy available (in kWh, scaled by 1e18)
     * @param pricePerKWh Price per kWh (in wei)
     * @param createdAt Timestamp when the listing was created
     * @param expiresAt Timestamp when the listing expires (0 for no expiration)
     * @param isActive Whether the listing is currently active
     * @param availableAmount Remaining energy available for purchase
     */
    struct EnergyListing {
        uint256 id;
        uint256 sellerId;
        address sellerAddress;
        uint256 energyAmount;
        uint256 pricePerKWh;
        uint256 createdAt;
        uint256 expiresAt;
        bool isActive;
        uint256 availableAmount;
    }
    
    /**
     * @notice Transaction record
     * @param id Unique identifier for the transaction
     * @param listingId ID of the listing that was purchased
     * @param buyerId ID of the prosumer buying energy
     * @param sellerId ID of the prosumer selling energy
     * @param buyerAddress Address of the buyer
     * @param sellerAddress Address of the seller
     * @param energyAmount Amount of energy traded (in kWh, scaled by 1e18)
     * @param totalPrice Total price paid (in wei)
     * @param timestamp Timestamp when the transaction occurred
     */
    struct Transaction {
        uint256 id;
        uint256 listingId;
        uint256 buyerId;
        uint256 sellerId;
        address buyerAddress;
        address sellerAddress;
        uint256 energyAmount;
        uint256 totalPrice;
        uint256 timestamp;
    }
    
    // ============ Mappings ============
    
    /// @notice Maps user address to their prosumer ID
    mapping(address => uint256) public addressToProsumerId;
    
    /// @notice Maps prosumer ID to Prosumer struct
    mapping(uint256 => Prosumer) public prosumers;
    
    /// @notice Maps listing ID to EnergyListing struct
    mapping(uint256 => EnergyListing) public listings;
    
    /// @notice Maps transaction ID to Transaction struct
    mapping(uint256 => Transaction) public transactions;
    
    /// @notice Maps prosumer ID to array of listing IDs they created
    mapping(uint256 => uint256[]) public prosumerListings;
    
    /// @notice Maps prosumer ID to array of transaction IDs (both as buyer and seller)
    mapping(uint256 => uint256[]) public prosumerTransactions;
    
    /// @notice Active listing IDs (for browsing available listings)
    uint256[] public activeListingIds;
    
    // ============ Events ============
    
    /**
     * @notice Emitted when a new prosumer is registered
     * @param prosumerId Unique ID of the registered prosumer
     * @param userAddress Address of the registered user
     * @param houseAddress Physical address of the house
     * @param timestamp Registration timestamp
     */
    event ProsumerRegistered(
        uint256 indexed prosumerId,
        address indexed userAddress,
        string houseAddress,
        uint256 timestamp
    );
    
    /**
     * @notice Emitted when a new energy listing is created
     * @param listingId Unique ID of the listing
     * @param sellerId ID of the seller
     * @param sellerAddress Address of the seller
     * @param energyAmount Amount of energy listed (in kWh)
     * @param pricePerKWh Price per kWh (in wei)
     * @param timestamp Creation timestamp
     */
    event EnergyListingCreated(
        uint256 indexed listingId,
        uint256 indexed sellerId,
        address indexed sellerAddress,
        uint256 energyAmount,
        uint256 pricePerKWh,
        uint256 timestamp
    );
    
    /**
     * @notice Emitted when energy is purchased
     * @param transactionId Unique ID of the transaction
     * @param listingId ID of the listing that was purchased
     * @param buyerId ID of the buyer
     * @param sellerId ID of the seller
     * @param buyerAddress Address of the buyer
     * @param sellerAddress Address of the seller
     * @param energyAmount Amount of energy traded (in kWh)
     * @param totalPrice Total price paid (in wei)
     * @param timestamp Transaction timestamp
     */
    event EnergyTraded(
        uint256 indexed transactionId,
        uint256 indexed listingId,
        uint256 indexed buyerId,
        uint256 sellerId,
        address buyerAddress,
        address sellerAddress,
        uint256 energyAmount,
        uint256 totalPrice,
        uint256 timestamp
    );
    
    /**
     * @notice Emitted when a listing is cancelled or deactivated
     * @param listingId ID of the listing
     * @param reason Reason for deactivation
     */
    event ListingDeactivated(uint256 indexed listingId, string reason);
    
    // ============ Modifiers ============
    
    /// @notice Ensures the caller is the contract owner
    modifier onlyOwner() {
        require(msg.sender == owner, "EnergyTrading: caller is not the owner");
        _;
    }
    
    /// @notice Ensures the caller is a registered prosumer
    modifier onlyProsumer() {
        require(
            addressToProsumerId[msg.sender] != 0,
            "EnergyTrading: caller is not a registered prosumer"
        );
        _;
    }
    
    /// @notice Ensures a listing exists and is active
    modifier validListing(uint256 listingId) {
        require(listingId != 0 && listingId <= _listingIdCounter, "EnergyTrading: invalid listing ID");
        EnergyListing storage listing = listings[listingId];
        require(listing.isActive, "EnergyTrading: listing is not active");
        require(listing.availableAmount > 0, "EnergyTrading: listing has no available energy");
        require(
            listing.expiresAt == 0 || block.timestamp <= listing.expiresAt,
            "EnergyTrading: listing has expired"
        );
        _;
    }
    
    // ============ Constructor ============
    
    /**
     * @notice Initializes the contract
     * @dev Sets the contract owner to the deployer
     */
    constructor() {
        owner = msg.sender;
        _prosumerIdCounter = 0;
        _listingIdCounter = 0;
        _transactionIdCounter = 0;
    }
    
    // ============ External Functions ============
    
    /**
     * @notice Registers a new prosumer (house)
     * @dev Each address can only register once
     * @param houseAddress Physical address of the house
     * @return prosumerId The unique ID assigned to the prosumer
     */
    function registerProsumer(string memory houseAddress) external returns (uint256 prosumerId) {
        return _registerProsumer(msg.sender, houseAddress);
    }
    
    /**
     * @notice Registers a prosumer on behalf of an address (only owner)
     * @param userAddress Address to register
     * @param houseAddress Physical address of the house
     * @return prosumerId The unique ID assigned
     */
    function registerProsumerFor(address userAddress, string memory houseAddress) external onlyOwner returns (uint256 prosumerId) {
        return _registerProsumer(userAddress, houseAddress);
    }
    
    /**
     * @notice Internal registration logic
     */
    function _registerProsumer(address userAddress, string memory houseAddress) internal returns (uint256 prosumerId) {
        require(
            addressToProsumerId[userAddress] == 0,
            "EnergyTrading: address already registered"
        );
        require(
            bytes(houseAddress).length > 0,
            "EnergyTrading: house address cannot be empty"
        );
        require(
            bytes(houseAddress).length <= 200,
            "EnergyTrading: house address too long"
        );
        
        _prosumerIdCounter++;
        prosumerId = _prosumerIdCounter;
        
        prosumers[prosumerId] = Prosumer({
            id: prosumerId,
            houseAddress: houseAddress,
            registeredAt: block.timestamp,
            isActive: true,
            totalEnergySold: 0,
            totalEnergyBought: 0
        });
        
        addressToProsumerId[userAddress] = prosumerId;
        
        emit ProsumerRegistered(prosumerId, userAddress, houseAddress, block.timestamp);
        
        return prosumerId;
    }
    
    /**
     * @notice Creates a new energy surplus listing
     * @dev Only registered prosumers can create listings
     * @param energyAmount Amount of energy to list (in kWh, scaled by 1e18)
     * @param pricePerKWh Price per kWh (in wei)
     * @param expiresInHours Number of hours until listing expires (0 for no expiration)
     * @return listingId The unique ID of the created listing
     */
    function createEnergyListing(
        uint256 energyAmount,
        uint256 pricePerKWh,
        uint256 expiresInHours
    ) external onlyProsumer returns (uint256 listingId) {
        require(
            energyAmount >= MIN_ENERGY_AMOUNT,
            "EnergyTrading: energy amount below minimum"
        );
        require(
            energyAmount <= MAX_ENERGY_AMOUNT,
            "EnergyTrading: energy amount above maximum"
        );
        require(pricePerKWh > 0, "EnergyTrading: price must be greater than zero");
        
        uint256 prosumerId = addressToProsumerId[msg.sender];
        require(prosumers[prosumerId].isActive, "EnergyTrading: prosumer is not active");
        
        _listingIdCounter++;
        listingId = _listingIdCounter;
        
        uint256 expiresAt = expiresInHours > 0
            ? block.timestamp + (expiresInHours * 1 hours)
            : 0;
        
        listings[listingId] = EnergyListing({
            id: listingId,
            sellerId: prosumerId,
            sellerAddress: msg.sender,
            energyAmount: energyAmount,
            pricePerKWh: pricePerKWh,
            createdAt: block.timestamp,
            expiresAt: expiresAt,
            isActive: true,
            availableAmount: energyAmount
        });
        
        prosumerListings[prosumerId].push(listingId);
        activeListingIds.push(listingId);
        
        emit EnergyListingCreated(
            listingId,
            prosumerId,
            msg.sender,
            energyAmount,
            pricePerKWh,
            block.timestamp
        );
        
        return listingId;
    }
    
    /**
     * @notice Creates a new energy surplus listing on behalf of a prosumer (only owner)
     * @param sellerAddress Address of the prosumer listing energy
     * @param energyAmount Amount of energy to list (in kWh, scaled by 1e18)
     * @param pricePerKWh Price per kWh (in wei)
     * @param expiresInHours Number of hours until listing expires (0 for no expiration)
     * @return listingId The unique ID of the created listing
     */
    function createEnergyListingFor(
        address sellerAddress,
        uint256 energyAmount,
        uint256 pricePerKWh,
        uint256 expiresInHours
    ) external onlyOwner returns (uint256 listingId) {
        require(
            addressToProsumerId[sellerAddress] != 0,
            "EnergyTrading: seller is not a registered prosumer"
        );
        require(
            energyAmount >= MIN_ENERGY_AMOUNT,
            "EnergyTrading: energy amount below minimum"
        );
        require(
            energyAmount <= MAX_ENERGY_AMOUNT,
            "EnergyTrading: energy amount above maximum"
        );
        require(pricePerKWh > 0, "EnergyTrading: price must be greater than zero");
        
        uint256 prosumerId = addressToProsumerId[sellerAddress];
        require(prosumers[prosumerId].isActive, "EnergyTrading: prosumer is not active");
        
        _listingIdCounter++;
        listingId = _listingIdCounter;
        
        uint256 expiresAt = expiresInHours > 0
            ? block.timestamp + (expiresInHours * 1 hours)
            : 0;
        
        listings[listingId] = EnergyListing({
            id: listingId,
            sellerId: prosumerId,
            sellerAddress: sellerAddress,
            energyAmount: energyAmount,
            pricePerKWh: pricePerKWh,
            createdAt: block.timestamp,
            expiresAt: expiresAt,
            isActive: true,
            availableAmount: energyAmount
        });
        
        prosumerListings[prosumerId].push(listingId);
        activeListingIds.push(listingId);
        
        emit EnergyListingCreated(
            listingId,
            prosumerId,
            sellerAddress,
            energyAmount,
            pricePerKWh,
            block.timestamp
        );
        
        return listingId;
    }
    
    /**
     * @notice Purchases energy from a listing
     * @dev Prevents double spending by updating availableAmount and deactivating listing if sold out
     * @param listingId ID of the listing to purchase from
     * @param energyAmount Amount of energy to purchase (in kWh, scaled by 1e18)
     */
    function buyEnergy(uint256 listingId, uint256 energyAmount)
        external
        payable
        onlyProsumer
        validListing(listingId)
    {
        EnergyListing storage listing = listings[listingId];
        
        require(
            energyAmount >= MIN_ENERGY_AMOUNT,
            "EnergyTrading: purchase amount below minimum"
        );
        require(
            energyAmount <= listing.availableAmount,
            "EnergyTrading: requested amount exceeds available energy"
        );
        require(
            msg.sender != listing.sellerAddress,
            "EnergyTrading: cannot buy from own listing"
        );
        
        uint256 buyerId = addressToProsumerId[msg.sender];
        require(prosumers[buyerId].isActive, "EnergyTrading: buyer is not active");
        
        // Calculate total price and check payment
        uint256 totalPrice = (energyAmount * listing.pricePerKWh) / 1e18;
        require(msg.value >= totalPrice, "EnergyTrading: insufficient payment");
        
        // Update listing available amount (prevents double spending)
        listing.availableAmount -= energyAmount;
        
        // Deactivate listing if all energy is sold
        if (listing.availableAmount == 0) {
            listing.isActive = false;
            _removeFromActiveListings(listingId);
            emit ListingDeactivated(listingId, "All energy sold");
        }
        
        // Update prosumer statistics
        prosumers[buyerId].totalEnergyBought += energyAmount;
        prosumers[listing.sellerId].totalEnergySold += energyAmount;
        
        // Record transaction
        _transactionIdCounter++;
        uint256 transactionId = _transactionIdCounter;
        
        transactions[transactionId] = Transaction({
            id: transactionId,
            listingId: listingId,
            buyerId: buyerId,
            sellerId: listing.sellerId,
            buyerAddress: msg.sender,
            sellerAddress: listing.sellerAddress,
            energyAmount: energyAmount,
            totalPrice: totalPrice,
            timestamp: block.timestamp
        });
        
        // Add transaction to both prosumers' transaction lists
        prosumerTransactions[buyerId].push(transactionId);
        prosumerTransactions[listing.sellerId].push(transactionId);
        
        // Transfer payment to seller
        (bool success, ) = payable(listing.sellerAddress).call{value: totalPrice}("");
        require(success, "EnergyTrading: payment transfer failed");
        
        // Refund excess payment
        if (msg.value > totalPrice) {
            (success, ) = payable(msg.sender).call{value: msg.value - totalPrice}("");
            require(success, "EnergyTrading: refund transfer failed");
        }
        
        emit EnergyTraded(
            transactionId,
            listingId,
            buyerId,
            listing.sellerId,
            msg.sender,
            listing.sellerAddress,
            energyAmount,
            totalPrice,
            block.timestamp
        );
    }
    
    /**
     * @notice Purchases energy on behalf of a prosumer (only owner)
     * @param buyerAddress Address of the prosumer buying energy
     * @param listingId ID of the listing to purchase from
     * @param energyAmount Amount of energy to purchase
     */
    function buyEnergyFor(
        address buyerAddress,
        uint256 listingId,
        uint256 energyAmount
    ) external payable onlyOwner validListing(listingId) {
        require(
            addressToProsumerId[buyerAddress] != 0,
            "EnergyTrading: buyer is not a registered prosumer"
        );
        
        EnergyListing storage listing = listings[listingId];
        
        require(
            energyAmount >= MIN_ENERGY_AMOUNT,
            "EnergyTrading: purchase amount below minimum"
        );
        require(
            energyAmount <= listing.availableAmount,
            "EnergyTrading: requested amount exceeds available energy"
        );
        require(
            buyerAddress != listing.sellerAddress,
            "EnergyTrading: cannot buy from own listing"
        );
        
        uint256 buyerId = addressToProsumerId[buyerAddress];
        require(prosumers[buyerId].isActive, "EnergyTrading: buyer is not active");
        
        // Calculate total price and check payment
        uint256 totalPrice = (energyAmount * listing.pricePerKWh) / 1e18;
        require(msg.value >= totalPrice, "EnergyTrading: insufficient payment");
        
        // Update listing available amount
        listing.availableAmount -= energyAmount;
        
        // Deactivate listing if all energy is sold
        if (listing.availableAmount == 0) {
            listing.isActive = false;
            _removeFromActiveListings(listingId);
            emit ListingDeactivated(listingId, "All energy sold");
        }
        
        // Update prosumer statistics
        prosumers[buyerId].totalEnergyBought += energyAmount;
        prosumers[listing.sellerId].totalEnergySold += energyAmount;
        
        // Record transaction
        _transactionIdCounter++;
        uint256 transactionId = _transactionIdCounter;
        
        transactions[transactionId] = Transaction({
            id: transactionId,
            listingId: listingId,
            buyerId: buyerId,
            sellerId: listing.sellerId,
            buyerAddress: buyerAddress,
            sellerAddress: listing.sellerAddress,
            energyAmount: energyAmount,
            totalPrice: totalPrice,
            timestamp: block.timestamp
        });
        
        // Add transaction to both prosumers' transaction lists
        prosumerTransactions[buyerId].push(transactionId);
        prosumerTransactions[listing.sellerId].push(transactionId);
        
        // Transfer payment to seller
        (bool success, ) = payable(listing.sellerAddress).call{value: totalPrice}("");
        require(success, "EnergyTrading: payment transfer failed");
        
        // Refund excess payment to the CALLER (backend) since they are the ones who paid
        if (msg.value > totalPrice) {
            (success, ) = payable(msg.sender).call{value: msg.value - totalPrice}("");
            require(success, "EnergyTrading: refund transfer failed");
        }
        
        emit EnergyTraded(
            transactionId,
            listingId,
            buyerId,
            listing.sellerId,
            buyerAddress,
            listing.sellerAddress,
            energyAmount,
            totalPrice,
            block.timestamp
        );
    }
    
    /**
     * @notice Cancels an active listing created by the caller
     * @dev Only the listing creator can cancel their listing
     * @param listingId ID of the listing to cancel
     */
    function cancelListing(uint256 listingId) external onlyProsumer {
        require(listingId != 0 && listingId <= _listingIdCounter, "EnergyTrading: invalid listing ID");
        EnergyListing storage listing = listings[listingId];
        
        require(listing.isActive, "EnergyTrading: listing is not active");
        require(
            msg.sender == listing.sellerAddress,
            "EnergyTrading: only seller can cancel listing"
        );
        
        listing.isActive = false;
        _removeFromActiveListings(listingId);
        
        emit ListingDeactivated(listingId, "Cancelled by seller");
    }
    
    /**
     * @notice Deactivates a prosumer account
     * @dev Only the prosumer themselves or the owner can deactivate
     * @param prosumerId ID of the prosumer to deactivate
     */
    function deactivateProsumer(uint256 prosumerId) external {
        require(prosumerId != 0 && prosumerId <= _prosumerIdCounter, "EnergyTrading: invalid prosumer ID");
        Prosumer storage prosumer = prosumers[prosumerId];
        
        // Only the prosumer themselves or the owner can deactivate
        if (msg.sender != owner) {
            require(
                addressToProsumerId[msg.sender] == prosumerId,
                "EnergyTrading: can only deactivate own account"
            );
        }
        
        prosumer.isActive = false;
    }
    
    // ============ View Functions ============
    
    /**
     * @notice Gets the total number of registered prosumers
     * @return Total number of prosumers
     */
    function getTotalProsumers() external view returns (uint256) {
        return _prosumerIdCounter;
    }
    
    /**
     * @notice Gets the total number of listings
     * @return Total number of listings
     */
    function getTotalListings() external view returns (uint256) {
        return _listingIdCounter;
    }
    
    /**
     * @notice Gets the total number of transactions
     * @return Total number of transactions
     */
    function getTotalTransactions() external view returns (uint256) {
        return _transactionIdCounter;
    }
    
    /**
     * @notice Gets the number of active listings
     * @return Number of active listings
     */
    function getActiveListingCount() external view returns (uint256) {
        return activeListingIds.length;
    }
    
    /**
     * @notice Gets a prosumer's listing IDs
     * @param prosumerId ID of the prosumer
     * @return Array of listing IDs
     */
    function getProsumerListings(uint256 prosumerId)
        external
        view
        returns (uint256[] memory)
    {
        return prosumerListings[prosumerId];
    }
    
    /**
     * @notice Gets a prosumer's transaction IDs
     * @param prosumerId ID of the prosumer
     * @return Array of transaction IDs
     */
    function getProsumerTransactions(uint256 prosumerId)
        external
        view
        returns (uint256[] memory)
    {
        return prosumerTransactions[prosumerId];
    }
    
    /**
     * @notice Gets active listing IDs with pagination
     * @param offset Starting index
     * @param limit Maximum number of listings to return
     * @return listingIds Array of active listing IDs
     * @return total Total number of active listings
     */
    function getActiveListings(uint256 offset, uint256 limit)
        external
        view
        returns (uint256[] memory listingIds, uint256 total)
    {
        total = activeListingIds.length;
        if (offset >= total) {
            return (new uint256[](0), total);
        }
        
        uint256 end = offset + limit;
        if (end > total) {
            end = total;
        }
        
        uint256 length = end - offset;
        listingIds = new uint256[](length);
        
        for (uint256 i = 0; i < length; i++) {
            listingIds[i] = activeListingIds[offset + i];
        }
        
        return (listingIds, total);
    }
    
    // ============ Internal Functions ============
    
    /**
     * @notice Removes a listing ID from the active listings array
     * @dev Gas-efficient removal by swapping with last element
     * @param listingId ID of the listing to remove
     */
    function _removeFromActiveListings(uint256 listingId) internal {
        uint256 length = activeListingIds.length;
        for (uint256 i = 0; i < length; i++) {
            if (activeListingIds[i] == listingId) {
                // Swap with last element and pop
                activeListingIds[i] = activeListingIds[length - 1];
                activeListingIds.pop();
                break;
            }
        }
    }
    
    // ============ Owner Functions ============
    
    /**
     * @notice Updates the minimum energy amount (only owner)
     * @dev This function is intentionally left empty as constants cannot be changed
     * @notice Constants cannot be modified, this is for documentation purposes
     */
    function updateMinEnergyAmount() external onlyOwner {
        // Constants cannot be modified in Solidity
        revert("EnergyTrading: constants cannot be modified");
    }
    
    /**
     * @notice Emergency function to withdraw stuck funds (only owner)
     * @dev Should not be needed in normal operation
     */
    function emergencyWithdraw() external onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "EnergyTrading: no funds to withdraw");
        (bool success, ) = payable(owner).call{value: balance}("");
        require(success, "EnergyTrading: withdrawal failed");
    }
}

