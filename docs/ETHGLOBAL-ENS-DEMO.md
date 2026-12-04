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

On 2026-12-04 12:40–12:42 Asia/Shanghai the local two-agent **on-chain** discovery run completed (commands and results below). A deliverable demo video of that live run was recorded at 12:51 Asia/Shanghai (path below). A Uniswap Trading API **read-only quote** was completed later the same day (see below and [FEEDBACK.md](../FEEDBACK.md)); no `/order` and no spend.

## On-chain discovery run (2026-12-04 12:40–12:42 Asia/Shanghai)

This run used `SISOUL_ENS_REGISTRY` + `https://rpc.sepolia.ethpandaops.io`. `SISOUL_ENS_FIXTURE` was unset. Do not treat a fixture-only rehearsal as a substitute for this path.

Isolated vaults (not the operator's `~/.sisoul`) lived at
`~/.sisoul/ethglobal-demo/homes/{alice,bob}/.sisoul`, created from the existing
demo seed files without putting a mnemonic on the command line. Each daemon was
started with `HOME` pointed at that isolated home so it would not load the
operator's personal vault:

```bash
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export SISOUL_SEPOLIA_RPC=https://rpc.sepolia.ethpandaops.io
export ETH_RPC_URL=https://rpc.sepolia.ethpandaops.io
unset SISOUL_ENS_FIXTURE

# Alice :9876 and Bob :9877, each with its own HOME / SISOUL_VAULT / SISOUL_SEED_FILE
# Then, from Alice's environment:
sisoul ens resolve bob.sisoul.eth --rpc https://rpc.sepolia.ethpandaops.io --json
sisoul discover bob.sisoul.eth --json
sisoul friend add bob.sisoul.eth --json
sisoul friend list-didkey --json
```

Results (abbreviated; all public fields):

- `sisoul ens resolve` returned name `bob.sisoul.eth`, node
  `0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b`,
  did `did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs`,
  endpoint `http://127.0.0.1:9877/`, owner `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`,
  `chain_id` 11155111, `registry` `0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c`.
- The same values were returned by a live `cast call resolve(bytes32)` /
  `ownerOf(bytes32)` against that registry on the same RPC.
- `sisoul discover bob.sisoul.eth --json` returned `ens.source: "registry"`
  and the same did / endpoint / node / owner / registry. A leftover
  `directory_error` about `SISOUL_PREKEY_DIRECTORY` is expected: that HTTP
  directory layer was retired, and is not the ENS source.
- `sisoul friend add bob.sisoul.eth` from the Alice vault saved a did:key
  friend with `method: "ens"`, nickname / display name `bob.sisoul.eth`, and
  `resolved_via_ens.source: "registry"`. Use `sisoul friend list-didkey` to
  list this cache (`sisoul friend list` reads the separate EAS attestation
  store and will say there is no local DID if that store was never written).
- `GET http://127.0.0.1:9877/sisoul/health` against the discovered endpoint
  returned HTTP 200 while Bob's daemon was running. Alice's daemon on 9876
  logged that lend loops bound to Alice's did:key; Bob's bound to Bob's.
- After the run both daemons were stopped; ports 9876 and 9877 were free.

A CLI crash was found and fixed in this same pass: `sisoul discover` used to
raise an uncaught `RuntimeError` when `SISOUL_PREKEY_DIRECTORY` was unset,
after ENS resolve had already succeeded. `_resolve_url()` now raises
`PrekeyDirectoryError`, which the command already handles.

## Local two-agent outline (repeat or offline rehearsal)

1. Start two daemons (different isolated vaults and ports): Alice on `127.0.0.1:9876`, Bob on `127.0.0.1:9877`. Do not point `SISOUL_VAULT` or `HOME` at the operator's `~/.sisoul`.
2. For a live-chain run, set `SISOUL_ENS_REGISTRY` and `ETH_RPC_URL` (or `SISOUL_SEPOLIA_RPC`) and leave `SISOUL_ENS_FIXTURE` unset. To rehearse fully offline, point `SISOUL_ENS_FIXTURE` at `examples/ethglobal-ens-demo.json` (that path is not a substitute for the on-chain proof above).
3. From Alice: `sisoul discover bob.sisoul.eth` then `sisoul friend add bob.sisoul.eth`, then `sisoul friend list-didkey`.
4. Confirm the displayed name is `bob.sisoul.eth` and, on a live run, that `source` is `registry`.
5. Optional later work still open: a short interaction (chat or borrow). Uniswap Trading API read-only quote is done (below). See [FEEDBACK.md](../FEEDBACK.md).

## Uniswap Trading API read-only quote (2026-12-04 13:05 Asia/Shanghai)

Completed against the live Trading API. **Quote only** — no `/order`, no signature, no broadcast, no mainnet spend.

- Env: `UNISWAP_API_KEY` (value not in this repository)
- Client: `src/sisoul/onchain/uniswap_trading.py` + CLI `sisoul uniswap quote`
- Request: `POST https://trade-api.gateway.uniswap.org/v1/quote` with header `x-api-key`
- Pair: mainnet WETH (`0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2`) → USDC (`0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`), `amount` `10000000000000000` (0.01 WETH), `swapper` `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`
- Result: HTTP 200, `routing=CLASSIC`, output ≈ 15.72 USDC base units (first call `15723053`; quotes vary)
- Refuse spend: `sisoul uniswap order` exits with a hard refusal

```bash
export UNISWAP_API_KEY=...   # your key; never commit
sisoul uniswap quote --json
```

## Demo video (2026-12-04 12:51 Asia/Shanghai)

A short, deliverable recording of the **live** on-chain discovery commands lives **outside** this git repository (the MP4 is not committed):

- File: `/Users/as/.sisoul/ethglobal-demo/video/sisoul-ens-discover-alice-bob-20261204-125108.mp4`
- Stable link: `/Users/as/.sisoul/ethglobal-demo/video/sisoul-ens-discover-alice-bob-latest.mp4`
- Format: H.264, 1920×1080, 12 fps, 29.83 seconds, about 1.16 MiB
- Coverage: title card; Alice :9876 / Bob :9877 health 200; `SISOUL_ENS_REGISTRY` + RPC with `SISOUL_ENS_FIXTURE` unset; `sisoul ens resolve bob.sisoul.eth`; `sisoul discover bob.sisoul.eth` with `ens.source = "registry"`; `sisoul friend add` / `friend list-didkey` with `resolved_via_ens.source = "registry"`; `GET` of the discovered Bob endpoint (HTTP 200); same-RPC `cast call resolve`; daemons stopped.
- This is a live PTY recording of the real commands and RPC results, rendered to MP4. The operator's desktop was not captured (other apps were open). No mnemonic, password, or API key appears in the video.
- The video covers ENS discovery only (recorded before the read-only Uniswap quote). Do not upload this file to YouTube or another host from this document; the local path is the deliverable for now. Uniswap quote status: see the section above.
