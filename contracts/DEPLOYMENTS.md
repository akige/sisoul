# sisoul contract deployments

| Contract | Network | Address | Tx | Date |
|---|---|---|---|---|
| PaymentChannel (feeBps=300) | OP Mainnet (10) | `0x3aa396d31872f87cf6269c65cf59bc00d820a19f` | `0xb950f6f0bba13a2d97af54b476d3393c60e6b5efb502f68b422ef5be88a0bc54` | 2026-06-11 |

- feeAddress/owner 当前 = 项目部署钱包; DAO 多签就位后 `setFeeAddress` 迁移 (feeBps 链上硬上限 500 不可改).
- 验证: `cast call 0x3aa396d31872f87cf6269c65cf59bc00d820a19f "feeBps()(uint16)" --rpc-url https://mainnet.optimism.io` → 300

| SisoulEnsRegistry | Ethereum Sepolia (11155111) | `0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c` | `0x8b89a5ed6742f291c9f3b809e4553b6197d1af3e5216f103d35e88143f92332c` | 2026-12-04 |
- SisoulEnsRegistry is an identity mapping only (did + endpoint, no token, no fee).
- Deployer: `0xD1770c9900A70486ff3F49e113fCFB381fae83B7` (same address that owns `sisoul.eth`).
- Verified 2026-12-04 09:53 Asia/Shanghai on Ethereum Sepolia: `eth_getTransactionReceipt` status `0x1`, `chainId` 11155111, block 12266625, gas used 5292477 (limit 6000000), `eth_getCode` runtime 3288 bytes. Explorers: [address](https://sepolia.etherscan.io/address/0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c) · [tx](https://sepolia.etherscan.io/tx/0x8b89a5ed6742f291c9f3b809e4553b6197d1af3e5216f103d35e88143f92332c).
- For resolve/discover set `SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c`.
- `https://rpc.sepolia.org` returned HTTP 404; this deploy used `https://rpc.sepolia.ethpandaops.io`.
- `forge script` under-estimated creation gas (~993484 vs ~5.29M on current Sepolia). The command that actually landed was:
```
forge create src/SisoulEnsRegistry.sol:SisoulEnsRegistry \
  --rpc-url https://rpc.sepolia.ethpandaops.io \
  --account sisoul-sepolia \
  --broadcast \
  --gas-limit 6000000
```
- Do not use earlier failed CREATE addresses `0x60DC04591F60F06fbaBD2728bcE771E9E464B676` (tx `0x39db8c2309a783cd3e8fb994cf050455c179917ae92f8a69125704471077c27f`) or `0xE93A25b8288461029A3a65ad2123F87AE47d6886` (tx `0x85bd58d8f57ade0b0ff9d36a9793757fd74f1d158e77160123deeeb103c11b50`): both status `0x0`, no code.

- Alice and bob `{did, endpoint}` records **are on chain**. They were registered on Ethereum Sepolia (chain id 11155111) on 2026-12-04 (Asia/Shanghai) by keystore account `sisoul-sepolia` (`0xD1770c9900A70486ff3F49e113fCFB381fae83B7`). Public demo identities: [docs/ETHGLOBAL-ENS-DEMO.md](../docs/ETHGLOBAL-ENS-DEMO.md). These writes used `cast send`. Do not re-send the commands below. `sisoul ens register --on-chain` still hard-refuses broadcast.

| ENS name | node (EIP-137) | did | endpoint | tx | block | time (Asia/Shanghai) | status | gasUsed | effectiveGasPrice |
|---|---|---|---|---|---|---|---|---|---|
| `alice.sisoul.eth` | `0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560` | `did:key:z6LSqW33tpZumCoDxmLzpghsRJbYmdhhzoWggch2ULPbfxdJ` | `http://127.0.0.1:9876/` | `0xc24a17b961e371e2d19b42adc30b3f92a929af582773e14d3d03e070ca268439` | 12267169 | 2026-12-04 11:52:00 +0800 | 1 | 574135 | 1680 |
| `bob.sisoul.eth` | `0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b` | `did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs` | `http://127.0.0.1:9877/` | `0xb746fa20df2af4add73c01414d179b6fcaf4a71e5b2c92a74aef4ae9b5c16f60` | 12267173 | 2026-12-04 11:52:48 +0800 | 1 | 574135 | 1535 |

Explorers: [alice tx](https://sepolia.etherscan.io/tx/0xc24a17b961e371e2d19b42adc30b3f92a929af582773e14d3d03e070ca268439) · [bob tx](https://sepolia.etherscan.io/tx/0xb746fa20df2af4add73c01414d179b6fcaf4a71e5b2c92a74aef4ae9b5c16f60).

Re-verified 2026-12-04 11:56 Asia/Shanghai against `https://rpc.sepolia.ethpandaops.io` (`cast chain-id` = 11155111):

- `cast call` `resolve(bytes32)(string,string)` and `ownerOf(bytes32)(address)` for both nodes returned the did/endpoint in the table and owner `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`.
- Receipts: alice status `1` / block `12267169` / gasUsed `574135` / effectiveGasPrice `1680`; bob status `1` / block `12267173` / gasUsed `574135` / effectiveGasPrice `1535`.
- `sisoul ens resolve` (worktree CLI, `SISOUL_ENS_REGISTRY` and `ETH_RPC_URL` set) returned the same did, endpoint, node, and owner for both names.

The commands that were broadcast (historical record only — do not send again):

```
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export ETH_RPC_URL=https://rpc.sepolia.ethpandaops.io

# alice.sisoul.eth
cast send 0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c \
  "register(bytes32,string,string)" \
  0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560 \
  "did:key:z6LSqW33tpZumCoDxmLzpghsRJbYmdhhzoWggch2ULPbfxdJ" \
  "http://127.0.0.1:9876/" \
  --rpc-url https://rpc.sepolia.ethpandaops.io \
  --account sisoul-sepolia \
  --chain 11155111 \
  --gas-limit 1000000

# bob.sisoul.eth
cast send 0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c \
  "register(bytes32,string,string)" \
  0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b \
  "did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs" \
  "http://127.0.0.1:9877/" \
  --rpc-url https://rpc.sepolia.ethpandaops.io \
  --account sisoul-sepolia \
  --chain 11155111 \
  --gas-limit 1000000
```

Read-only checks after the receipts landed (status `0x1`):

```
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export ETH_RPC_URL=https://rpc.sepolia.ethpandaops.io

cast call $SISOUL_ENS_REGISTRY "resolve(bytes32)(string,string)" \
  0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560 \
  --rpc-url https://rpc.sepolia.ethpandaops.io
cast call $SISOUL_ENS_REGISTRY "ownerOf(bytes32)(address)" \
  0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560 \
  --rpc-url https://rpc.sepolia.ethpandaops.io
cast call $SISOUL_ENS_REGISTRY "resolve(bytes32)(string,string)" \
  0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b \
  --rpc-url https://rpc.sepolia.ethpandaops.io
cast call $SISOUL_ENS_REGISTRY "ownerOf(bytes32)(address)" \
  0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b \
  --rpc-url https://rpc.sepolia.ethpandaops.io
sisoul ens resolve alice.sisoul.eth --rpc https://rpc.sepolia.ethpandaops.io
sisoul ens resolve bob.sisoul.eth --rpc https://rpc.sepolia.ethpandaops.io
```

Expected: alice resolve = `did:key:z6LSqW33tpZumCoDxmLzpghsRJbYmdhhzoWggch2ULPbfxdJ` + `http://127.0.0.1:9876/`, bob resolve = `did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs` + `http://127.0.0.1:9877/`, both `ownerOf` = `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`.
