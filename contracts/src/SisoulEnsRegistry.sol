// SPDX-License-Identifier: Apache-2.0
pragma solidity ^0.8.24;

/// @title SisoulEnsRegistry — ENS namehash → agent identity mapping.
/// @notice Stores `did` + `endpoint` for an ENS node. No token, no fee
///         (whitepaper §4.10 never-token). Identity mapping only.
/// @dev `node` is the EIP-137 namehash (keccak256, same as classic ENS / ENSv2).
///      First `register` of a node sets `owner = msg.sender`; later writes are
///      restricted to that owner. This contract does not call the legacy ENS
///      v1 registry: `sisoul.eth` on Ethereum Sepolia lives on ENSv2, and the
///      v1 registry (`0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e`) correctly
///      reports `recordExists = false` for that name.
contract SisoulEnsRegistry {
    struct Agent {
        string did;
        string endpoint;
        address owner;
    }

    mapping(bytes32 node => Agent) private _agents;

    event Registered(bytes32 indexed node, address indexed owner, string did, string endpoint);

    error NotNodeOwner(bytes32 node, address caller, address owner);
    error EmptyDID();
    error EmptyNode();

    /// @notice Set or update the agent record for an ENS node.
    /// @dev Only the current node owner may update; first writer becomes owner.
    function register(bytes32 node, string calldata did, string calldata endpoint) external {
        if (node == bytes32(0)) revert EmptyNode();
        if (bytes(did).length == 0) revert EmptyDID();
        address current = _agents[node].owner;
        if (current != address(0) && current != msg.sender) {
            revert NotNodeOwner(node, msg.sender, current);
        }
        _agents[node] = Agent({did: did, endpoint: endpoint, owner: msg.sender});
        emit Registered(node, msg.sender, did, endpoint);
    }

    /// @notice Return the stored `(did, endpoint)` for `node`. Empty strings if unset.
    function resolve(bytes32 node) external view returns (string memory did, string memory endpoint) {
        Agent storage agent = _agents[node];
        return (agent.did, agent.endpoint);
    }

    /// @notice Owner of the in-contract record (address(0) if never registered).
    function ownerOf(bytes32 node) external view returns (address) {
        return _agents[node].owner;
    }

    /// @notice Full agent record for `node`.
    function agentOf(bytes32 node) external view returns (Agent memory) {
        return _agents[node];
    }

    /// @notice EIP-137 namehash. Empty name → 0x00..00. Labels are keccak256'd right-to-left.
    function namehash(string memory name) public pure returns (bytes32) {
        bytes memory buf = bytes(name);
        if (buf.length == 0) {
            return bytes32(0);
        }

        uint256 maxLabels = buf.length;
        uint256[] memory starts = new uint256[](maxLabels);
        uint256[] memory ends = new uint256[](maxLabels);
        uint256 nlabels;
        uint256 start;
        for (uint256 i; i < buf.length; ++i) {
            if (buf[i] == ".") {
                starts[nlabels] = start;
                ends[nlabels] = i;
                unchecked {
                    ++nlabels;
                }
                start = i + 1;
            }
        }
        starts[nlabels] = start;
        ends[nlabels] = buf.length;
        unchecked {
            ++nlabels;
        }

        bytes32 node = bytes32(0);
        for (uint256 j = nlabels; j > 0;) {
            unchecked {
                --j;
            }
            node = keccak256(abi.encodePacked(node, keccak256(_slice(buf, starts[j], ends[j]))));
        }
        return node;
    }

    function _slice(bytes memory buf, uint256 start, uint256 end) private pure returns (bytes memory out) {
        uint256 len = end - start;
        out = new bytes(len);
        for (uint256 i; i < len; ++i) {
            out[i] = buf[start + i];
        }
    }
}
