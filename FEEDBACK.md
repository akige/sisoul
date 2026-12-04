# FEEDBACK.md

Feedback for the ETHGlobal Agentic Markets (December 2026) Uniswap API prize
and related track tooling. This file lives at the repository root as required
by the brief.

## What we used (and did not use yet)

sisoul already has a live `PaymentChannel` on OP Mainnet (`0x3aa396d31872f87cf6269c65cf59bc00d820a19f`, feeBps=300).
This hackathon's new work is an ENS agent identity and discovery layer on
**Ethereum Sepolia** (`SisoulEnsRegistry` at `0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c`).
That registry stores only `{did, endpoint}`; it does not issue a token and does
not charge a fee (whitepaper §4.10 never-token).

As of 2026-12-04 12:52 Asia/Shanghai, **we have not run a Uniswap Trading API
quote or settlement with a real API key**. This is not a skipped check: the
Day-3 pass looked for a key and stopped when none was present.

What was checked (presence only; no key values were printed or committed):

- sisoul has no Uniswap Trading API client or documented `UNISWAP_*` env yet.
- The current Mac shell and the operator's `~/.zshrc` / `~/.zprofile` /
  `~/.zshenv` / `~/.profile` have no `UNISWAP_*` / `TRADING_API_*` variables.
- The asas credentials index
  (`Infra-OPS/02-账号密码与API密钥/00-索引.md`, section 5) lists Binance,
  Etherscan, Tron/Trongrid, Tenderly, and finnhub. There is no Uniswap
  Trading API document, and no Uniswap-named file in that directory.
- Those other chain/data keys were not used as a stand-in.

What a later quote-only run needs (still not executed):

- A Uniswap Trading API key from https://developers.uniswap.org/dashboard
  (dashboard signup may need the operator's email; this pass did not open an
  account).
- Store it in the environment as `UNISWAP_API_KEY` (sent as the `x-api-key`
  header). Do not put the value in the repository.
- Read-only first call: `POST https://trade-api.gateway.uniswap.org/v1/quote`
  (see https://developers.uniswap.org/docs/trading/swapping-api/start-building/integration-guide).
  Optional `X-Agent-Info` attribution may be added for agent traffic.
- `/order` or any path that would sign or broadcast a swap is **not** in
  scope until a human confirms it. The documented `/quote` examples use
  mainnet (`tokenInChainId` 1). This project will not spend mainnet funds
  for a demo without that explicit confirmation.

Intended later use, once a key is provided: an API-quoted swap as the payment
leg *around* an already-discovered ENS agent pair (`alice.sisoul.eth` finds
`bob.sisoul.eth`), sitting beside the existing `PaymentChannel`, without
adding a sisoul governance or utility token.

## What went well (platform / docs we actually used)

- ENS Sepolia (ENSv2) name registration for `sisoul.eth`, `alice.sisoul.eth`,
  and `bob.sisoul.eth` gave us a stable human-readable identity root on chain
  11155111. The sisoul product can then treat those names as the discovery
  handle, with `did:key` kept as the cryptographic identifier behind the name.
- Foundry + `cast` against a public Sepolia RPC was enough to verify
  `namehash`, then to confirm the later `register` writes. On 2026-12-04
  (Asia/Shanghai) `alice.sisoul.eth` and `bob.sisoul.eth` were written to
  `SisoulEnsRegistry`; `resolve` / `ownerOf` and `sisoul ens resolve` now
  return the public did + endpoint (alice tx
  `0xc24a17b961e371e2d19b42adc30b3f92a929af582773e14d3d03e070ca268439`,
  bob tx
  `0xb746fa20df2af4add73c01414d179b6fcaf4a71e5b2c92a74aef4ae9b5c16f60`,
  both receipts status 1). The same day, `sisoul discover bob.sisoul.eth`
  from an Alice vault returned `source: "registry"` with those on-chain
  values (not a local fixture).

## What was painful

- `https://rpc.sepolia.org` returned HTTP 404 on 2026-12-04, which broke the
  default RPC many templates still print. We switched to
  `https://rpc.sepolia.ethpandaops.io` (chain id 11155111 confirmed).
- `forge script` under-estimated `CREATE` gas on current Sepolia (~993484
  estimated vs ~5.29M used). The deploy only landed with an explicit
  `--gas-limit 6000000` on `forge create`. For the later `register` writes we
  did not trust a local Foundry estimate alone; a live-node `cast estimate`
  returned 579859 gas per register, `cast send` used `--gas-limit 1000000`,
  and both successful receipts used 574135 gas.
- Two earlier `CREATE` attempts ran out of gas and left no code. Those
  addresses must not be reused (listed in `contracts/DEPLOYMENTS.md`).

## Uniswap API — questions and requests (for when we integrate)

- A first-class, copy-paste "Sepolia or test settlement" path with a clearly
  documented API key scope (quote vs send) would reduce the chance of pointing
  a demo at mainnet by mistake.
- For agent-to-agent demos it would help if the Trading API examples showed a
  server-side quote + a human-approved send, so a bot never holds an unlimited
  spend key in the same process that only needed a quote.
- Please keep prize `FEEDBACK.md` requirements in the root of the repo, as
  they are now — easy to find during submit.

## sisoul-specific constraint we will not break

No sisoul token, no DAO token, and no change to the four existing contracts
(`PIPRegistry`, `PaymentChannel`, `SisoulSBT`, `SkillRegistry`) for this
hackathon. If Uniswap settlement lands, it will sit beside those contracts,
not replace them.
