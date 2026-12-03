// SPDX-License-Identifier: Apache-2.0
pragma solidity ^0.8.24;

import {Script, console2} from "forge-std/Script.sol";
import {SisoulEnsRegistry} from "../src/SisoulEnsRegistry.sol";

/// @title DeployEnsRegistry — Ethereum Sepolia (chain id 11155111) deploy script.
/// @notice Local simulation only in this round. Do NOT broadcast from CI / agents.
///         Target is Ethereum Sepolia, NOT optimism-sepolia (11155420).
///
/// Usage (later, by a human with a funded Sepolia key — not run in Day-1):
///   forge script script/DeployEnsRegistry.s.sol --rpc-url sepolia --broadcast --private-key $PK
///
/// Local (no RPC, no key, no broadcast):
///   forge script script/DeployEnsRegistry.s.sol
contract DeployEnsRegistry is Script {
    uint256 internal constant ETHEREUM_SEPOLIA_CHAIN_ID = 11_155_111;
    uint256 internal constant ANVIL_CHAIN_ID = 31_337;
    uint256 internal constant OPTIMISM_SEPOLIA_CHAIN_ID = 11_155_420;

    error WrongChain(uint256 chainId);

    function run() external returns (SisoulEnsRegistry registry) {
        uint256 chainId = block.chainid;
        if (chainId == OPTIMISM_SEPOLIA_CHAIN_ID || chainId == 1 || chainId == 10) {
            revert WrongChain(chainId);
        }
        if (chainId != ETHEREUM_SEPOLIA_CHAIN_ID && chainId != ANVIL_CHAIN_ID) {
            revert WrongChain(chainId);
        }

        vm.startBroadcast();
        registry = new SisoulEnsRegistry();
        vm.stopBroadcast();

        console2.log("SisoulEnsRegistry:", address(registry));
        console2.log("chainId:", chainId);
        if (chainId == ANVIL_CHAIN_ID) {
            console2.log("NOTE: local simulation only; not deployed to Ethereum Sepolia.");
        }
    }
}
