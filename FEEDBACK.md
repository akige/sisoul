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

As of 2026-12-04 13:05 Asia/Shanghai, **we completed a real Uniswap Trading API
read-only quote** with a live API key. No `/order`, no wallet signature, and no
broadcast were performed.

What we called:

- `POST https://trade-api.gateway.uniswap.org/v1/quote`
- Auth: request header `x-api-key` from process env `UNISWAP_API_KEY` (value never
  committed; loaded from a local chmod-600 file outside the repository for this
  demo session).
- Optional `X-Agent-Info` attribution was sent
  (`decision_origin=human_mediated`, `integration_name=sisoul-ethglobal-ens`).
- Body (public): mainnet `tokenInChainId` / `tokenOutChainId` = 1,
  `tokenIn` = WETH `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2`,
  `tokenOut` = USDC `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`,
  `type` = `EXACT_INPUT`, `amount` = `10000000000000000` (0.01 WETH),
  `swapper` = `0xD1770c9900A70486ff3F49e113fCFB381fae83B7`,
  `slippageTolerance` = 0.5.

Result (public fields only): HTTP **200**, `routing` = `CLASSIC`,
`output.amount` ≈ `15723053` USDC base units (~15.72 USDC) on the first call
(quote amounts move with the market; a second CLI call returned `15720430`).
`requestId` example: `c3b0ada63b2a8f7161c3f2277f0c1d1f`. Gas estimate fields
were present (`gasFeeUSD` ~0.03). This is a quote only.

Reproduce without putting a key in the shell history of a chat transcript:

```bash
export UNISWAP_API_KEY=...   # set in your own shell; do not commit
sisoul uniswap quote --json
# or: sisoul uniswap quote --token-in 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 \
#        --token-out 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
#        --amount 10000000000000000 \
#        --swapper 0xD1770c9900A70486ff3F49e113fCFB381fae83B7
```

`sisoul uniswap order` hard-refuses. A later payment leg around
`alice.sisoul.eth` → `bob.sisoul.eth` may use another quote, but any `/order`
or mainnet spend still needs an explicit human confirmation.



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

## Uniswap API — questions and requests (after the read-only quote)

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

## Prize submission reminder (human)

Uniswap Foundation qualification also requires submitting the
[Uniswap Developer Feedback Form](https://developers.uniswap.org/hackathon-feedback)
with a link to this file. That form is **not** submitted by automation in this
hackathon run. Public blob URL on the feature branch:

https://github.com/akige/sisoul/blob/ethglobal-ens-identity/FEEDBACK.md

Integration code for reviewers:

- `src/sisoul/onchain/uniswap_trading.py`
- `src/sisoul/cli_commands/uniswap.py` (`sisoul uniswap quote`; `order` refused)
- Continuity checklist: `docs/ETHGLOBAL-SUBMISSION-CHECKLIST.md`

