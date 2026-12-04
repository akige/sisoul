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

- Alice/bob `{did, endpoint}` records are **not on chain yet**. A dry-run / `eth_call` simulation was done 2026-12-04 10:00 Asia/Shanghai; no register transaction was broadcast. After a human confirms, register with `cast send` (not `sisoul ens register --on-chain`, which still hard-refuses broadcast, and not `forge script` default gas). Use the live-node estimate (579859 gas per register on 2026-12-04) plus a margin. Signer must be keystore account `sisoul-sepolia` (`0xD1770c9900A70486ff3F49e113fCFB381fae83B7`). Public demo identities and the full command list: [docs/ETHGLOBAL-ENS-DEMO.md](../docs/ETHGLOBAL-ENS-DEMO.md).

Proposed broadcast (do not run until confirmed). Two transactions, same RPC / account / gas approach as the successful create, but with a write-sized gas limit rather than 6000000:

```
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export ETH_RPC_URL=https://rpc.sepolia.ethpandaops.io

# alice.sisoul.eth
# did:key:z6LSqW33tpZumCoDxmLzpghsRJbYmdhhzoWggch2ULPbfxdJ
# endpoint: http://127.0.0.1:9876/
# node: 0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560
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
# did:key:z6LSfVZADtA5hx1itHBWsdCoefzxnkqE5xUFtBYA3hWuktYs
# endpoint: http://127.0.0.1:9877/
# node: 0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b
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

After both receipts are `status=0x1`, check:

```
cast call $SISOUL_ENS_REGISTRY "resolve(bytes32)(string,string)" \
  0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560 \
  --rpc-url https://rpc.sepolia.ethpandaops.io
cast call $SISOUL_ENS_REGISTRY "resolve(bytes32)(string,string)" \
  0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b \
  --rpc-url https://rpc.sepolia.ethpandaops.io
sisoul ens resolve alice.sisoul.eth --rpc https://rpc.sepolia.ethpandaops.io
sisoul ens resolve bob.sisoul.eth --rpc https://rpc.sepolia.ethpandaops.io
```
