# ETHGlobal demo: alice.sisoul.eth discovers bob.sisoul.eth

This is the Day-3 demo path for the Agentic Markets / Continuity track.
ENS is the identity and the discovery handle, not a decoration on a raw `did:key`.

On-chain writes of `{did, endpoint}` into `SisoulEnsRegistry` **landed on Ethereum Sepolia** on 2026-12-04 (Asia/Shanghai). Both receipts have status `1`. Do not re-broadcast the register transactions.

## Public identities (demo agents)

Generated 2026-12-04 (Asia/Shanghai) with the existing sisoul pattern:
BIP-39 mnemonic → master seed → `derive_subkey("did:key", 0)` → X25519 `did:key`.

| ENS name | namehash (EIP-137 keccak) | did:key | endpoint | register tx | block | time (Asia/Shanghai) |
|---|---|---|---|---|---|---|
| `alice.sisoul.eth` | `0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560` | `did:key:z6LSqW33tpZumCoDxmLzpghsRJbYmdhhzoWggch2ULPbfxdJ` | `http://127.0.0.1:9876/` | [`0xc24a17b961e371e2d19b42adc30b3f92a929af582773e14d3d03e070ca268439`](https://sepolia.etherscan.io/tx/0xc24a17b961e371e2d19b42adc30b3f92a929af582773e14d3d03e070ca268439) | 12267169 | 2026-12-04 11:52:00 +0800 |
| `bob.sisoul.eth` | `0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b` | `did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs` | `http://127.0.0.1:9877/` | [`0xb746fa20df2af4add73c01414d179b6fcaf4a71e5b2c92a74aef4ae9b5c16f60`](https://sepolia.etherscan.io/tx/0xb746fa20df2af4add73c01414d179b6fcaf4a71e5b2c92a74aef4ae9b5c16f60) | 12267173 | 2026-12-04 11:52:48 +0800 |

Both receipts: status `1`, gasUsed `574135`. effectiveGasPrice: alice `1680`, bob `1535`. ownerOf both nodes: `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`.

Mnemonics / private keys are **not** in this repository. They are only in
`~/.sisoul/ethglobal-demo/{alice,bob}/seed.txt` (chmod 600) on the machine that generated them.

Machine-readable copy: [examples/ethglobal-ens-demo.json](../examples/ethglobal-ens-demo.json). Deployment and register commands: [contracts/DEPLOYMENTS.md](../contracts/DEPLOYMENTS.md).

## Registry

- Contract: `SisoulEnsRegistry` at `0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c` on Ethereum Sepolia (11155111)
- Deploy tx: `0x8b89a5ed6742f291c9f3b809e4553b6197d1af3e5216f103d35e88143f92332c`
- Env: `SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c`
- RPC: `https://rpc.sepolia.ethpandaops.io` (`https://rpc.sepolia.org` returned HTTP 404)

Re-verified 2026-12-04 11:56 Asia/Shanghai by `cast call` and `sisoul ens resolve` against the live contract: on-chain `namehash` matches the table, and `resolve` / `ownerOf` return the did, endpoint, and owner above. Do not use `sisoul ens register --on-chain` (it still hard-refuses broadcast).

## On-chain resolve (records already exist)

```bash
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export SISOUL_SEPOLIA_RPC=https://rpc.sepolia.ethpandaops.io
export ETH_RPC_URL=https://rpc.sepolia.ethpandaops.io

# Alice looks up Bob by ENS name (not by a raw did:key)
sisoul ens resolve bob.sisoul.eth --rpc https://rpc.sepolia.ethpandaops.io
sisoul discover bob.sisoul.eth
sisoul friend add bob.sisoul.eth
```

Expected resolve output: name `bob.sisoul.eth`, the did:key and endpoint in the table above,
node `0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b`,
owner `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`.

CLI / PWA / mobile-pwa should then display `bob.sisoul.eth` in preference to the long did:key.

The local two-agent discovery / interaction run, Uniswap API settlement, and demo video are still outstanding and wait until the operator is back at the machine. Do not start those from this documentation pass.

## Local two-agent outline (offline rehearsal still works)

1. Start two daemons (different vaults and ports): Alice on `127.0.0.1:9876`, Bob on `127.0.0.1:9877`.
2. Live Sepolia records now exist, so `sisoul ens resolve` / `discover` can use `SISOUL_ENS_REGISTRY` and `ETH_RPC_URL` (or `SISOUL_SEPOLIA_RPC`). To rehearse fully offline, point `SISOUL_ENS_FIXTURE` at `examples/ethglobal-ens-demo.json`.
3. From Alice: `sisoul discover bob.sisoul.eth` then `sisoul friend add bob.sisoul.eth`.
4. Confirm the displayed name is `bob.sisoul.eth`.
5. Optional later Day-3 work (not done in this documentation pass): a short interaction (chat or borrow) and Uniswap API settlement. See [FEEDBACK.md](../FEEDBACK.md).
