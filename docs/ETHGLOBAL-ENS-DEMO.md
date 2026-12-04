# ETHGlobal demo: alice.sisoul.eth discovers bob.sisoul.eth

This is the Day-3 demo path for the Agentic Markets / Continuity track.
ENS is the identity and the discovery handle, not a decoration on a raw `did:key`.

On-chain writes of `{did, endpoint}` into `SisoulEnsRegistry` are **prepared but not broadcast**
until a human confirms them. Do not treat this document as proof that the records already exist
on Sepolia.

## Public identities (demo agents)

Generated 2026-12-04 (Asia/Shanghai) with the existing sisoul pattern:
BIP-39 mnemonic → master seed → `derive_subkey("did:key", 0)` → X25519 `did:key`.

| ENS name | namehash (EIP-137 keccak) | did:key | endpoint |
|---|---|---|---|
| `alice.sisoul.eth` | `0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560` | `did:key:z6LSqW33tpZumCoDxmLzpghsRJbYmdhhzoWggch2ULPbfxdJ` | `http://127.0.0.1:9876/` |
| `bob.sisoul.eth` | `0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b` | `did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs` | `http://127.0.0.1:9877/` |

Mnemonics / private keys are **not** in this repository. They are only in
`~/.sisoul/ethglobal-demo/{alice,bob}/seed.txt` (chmod 600) on the machine that generated them.

Machine-readable copy: [examples/ethglobal-ens-demo.json](../examples/ethglobal-ens-demo.json).

## Registry

- Contract: `SisoulEnsRegistry` at `0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c` on Ethereum Sepolia (11155111)
- Deploy tx: `0x8b89a5ed6742f291c9f3b809e4553b6197d1af3e5216f103d35e88143f92332c`
- Env: `SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c`
- RPC: `https://rpc.sepolia.ethpandaops.io` (`https://rpc.sepolia.org` returned HTTP 404)

Verified 2026-12-04 by `cast call` against the live contract: on-chain `namehash` matches the table,
`resolve` is still empty, and `eth_call` of `register` from `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`
returns success without sending a transaction. Live-node `eth_estimateGas` was 579859 units per register.
See [contracts/DEPLOYMENTS.md](../contracts/DEPLOYMENTS.md) for the exact later `cast send` commands.

## After the register transactions confirm

```bash
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export SISOUL_SEPOLIA_RPC=https://rpc.sepolia.ethpandaops.io

# Alice looks up Bob by ENS name (not by a raw did:key)
sisoul ens resolve bob.sisoul.eth
sisoul discover bob.sisoul.eth
sisoul friend add bob.sisoul.eth
```

Expected resolve output: name `bob.sisoul.eth`, the did:key and endpoint in the table above,
node `0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b`.

CLI / PWA / mobile-pwa should then display `bob.sisoul.eth` in preference to the long did:key.

## Local two-agent outline (no chain write required to rehearse the CLI)

1. Start two daemons (different vaults and ports): Alice on `127.0.0.1:9876`, Bob on `127.0.0.1:9877`.
2. Until the Sepolia records exist, point `SISOUL_ENS_FIXTURE` at `examples/ethglobal-ens-demo.json` so discover/resolve work offline.
3. From Alice: `sisoul discover bob.sisoul.eth` then `sisoul friend add bob.sisoul.eth`.
4. Confirm the displayed name is `bob.sisoul.eth`.
5. Optional later Day-3 work (not done in the register-prep pass): a short interaction (chat or borrow) and Uniswap API settlement. See [FEEDBACK.md](../FEEDBACK.md).

Do not broadcast register transactions from this outline. The signed `cast send` steps stay in DEPLOYMENTS.md and wait for explicit confirmation.
