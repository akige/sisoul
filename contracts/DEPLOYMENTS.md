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
