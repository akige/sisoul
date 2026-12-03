// SPDX-License-Identifier: Apache-2.0
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";
import {SisoulEnsRegistry} from "../src/SisoulEnsRegistry.sol";

contract SisoulEnsRegistryTest is Test {
    SisoulEnsRegistry internal registry;
    address internal alice = address(0xA11CE);
    address internal bob = address(0xB0B);

    // EIP-137 vectors (keccak256). sisoul.eth matches Sepolia ENSv2 / bigname API.
    bytes32 internal constant NAMEHASH_EMPTY = bytes32(0);
    bytes32 internal constant NAMEHASH_ETH =
        0x93cdeb708b7545dc668eb9280176169d1c33cfd8ed6f04690a0bcc88a93fc4ae;
    bytes32 internal constant NAMEHASH_SISOUL_ETH =
        0x00123d0aec15039a115b5d5350b2adfd3ca0aa043b7887387101c8a6c6834412;
    bytes32 internal constant NAMEHASH_ALICE_SISOUL_ETH =
        0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560;
    bytes32 internal constant NAMEHASH_BOB_SISOUL_ETH =
        0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b;

    function setUp() public {
        registry = new SisoulEnsRegistry();
    }

    function test_Namehash_Empty() public view {
        assertEq(registry.namehash(""), NAMEHASH_EMPTY);
    }

    function test_Namehash_Eth() public view {
        assertEq(registry.namehash("eth"), NAMEHASH_ETH);
    }

    function test_Namehash_SisoulEth() public view {
        assertEq(registry.namehash("sisoul.eth"), NAMEHASH_SISOUL_ETH);
    }

    function test_Namehash_AliceAndBob() public view {
        assertEq(registry.namehash("alice.sisoul.eth"), NAMEHASH_ALICE_SISOUL_ETH);
        assertEq(registry.namehash("bob.sisoul.eth"), NAMEHASH_BOB_SISOUL_ETH);
        assertTrue(NAMEHASH_ALICE_SISOUL_ETH != NAMEHASH_BOB_SISOUL_ETH);
    }

    function test_RegisterAndResolve() public {
        bytes32 node = registry.namehash("alice.sisoul.eth");
        vm.prank(alice);
        registry.register(node, "did:key:zAlice", "https://alice.example/sisoul");

        (string memory did, string memory endpoint) = registry.resolve(node);
        assertEq(did, "did:key:zAlice");
        assertEq(endpoint, "https://alice.example/sisoul");
        assertEq(registry.ownerOf(node), alice);

        SisoulEnsRegistry.Agent memory agent = registry.agentOf(node);
        assertEq(agent.did, "did:key:zAlice");
        assertEq(agent.endpoint, "https://alice.example/sisoul");
        assertEq(agent.owner, alice);
    }

    function test_Register_OwnerCanUpdate() public {
        bytes32 node = registry.namehash("sisoul.eth");
        vm.prank(alice);
        registry.register(node, "did:key:zV1", "https://v1.example");
        vm.prank(alice);
        registry.register(node, "did:key:zV2", "https://v2.example");
        (string memory did, string memory endpoint) = registry.resolve(node);
        assertEq(did, "did:key:zV2");
        assertEq(endpoint, "https://v2.example");
        assertEq(registry.ownerOf(node), alice);
    }

    function test_Register_NotOwnerReverts() public {
        bytes32 node = registry.namehash("sisoul.eth");
        vm.prank(alice);
        registry.register(node, "did:key:zAlice", "https://alice.example");
        vm.prank(bob);
        vm.expectRevert(
            abi.encodeWithSelector(SisoulEnsRegistry.NotNodeOwner.selector, node, bob, alice)
        );
        registry.register(node, "did:key:zBob", "https://bob.example");
        (string memory did,) = registry.resolve(node);
        assertEq(did, "did:key:zAlice");
    }

    function test_Register_EmptyNodeReverts() public {
        vm.expectRevert(SisoulEnsRegistry.EmptyNode.selector);
        registry.register(bytes32(0), "did:key:zX", "https://x.example");
    }

    function test_Register_EmptyDIDReverts() public {
        bytes32 node = registry.namehash("sisoul.eth");
        vm.expectRevert(SisoulEnsRegistry.EmptyDID.selector);
        registry.register(node, "", "https://x.example");
    }

    function test_Resolve_UnsetIsEmpty() public view {
        (string memory did, string memory endpoint) = registry.resolve(NAMEHASH_SISOUL_ETH);
        assertEq(did, "");
        assertEq(endpoint, "");
        assertEq(registry.ownerOf(NAMEHASH_SISOUL_ETH), address(0));
    }

    function test_Register_EmitsEvent() public {
        bytes32 node = registry.namehash("bob.sisoul.eth");
        vm.prank(bob);
        vm.expectEmit(true, true, false, true);
        emit SisoulEnsRegistry.Registered(node, bob, "did:key:zBob", "/ip4/127.0.0.1/tcp/4001");
        registry.register(node, "did:key:zBob", "/ip4/127.0.0.1/tcp/4001");
    }
}
