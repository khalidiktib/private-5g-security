// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
// Proposition EVM: registre de clés publiques; signature vérifiée hors chaîne.
contract DeviceRegistry {
    address public immutable admin = msg.sender;
    mapping(bytes32 => bool) public active;
    event Authorization(bytes32 indexed keyHash, bool enabled);
    function setAuthorization(bytes32 keyHash, bool enabled) external {
        require(msg.sender == admin, "admin only");
        active[keyHash] = enabled;
        emit Authorization(keyHash, enabled);
    }
}
