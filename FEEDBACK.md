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

As of 2026-12-04, **we have not yet run a Uniswap Trading API settlement with a
real API key** for this submission. Day-3 still includes that item. This file
is filed now so the prize requirement is met with an honest status, not a
back-dated success claim.

Intended later use, if a demo transfer is needed: settle a small test-net or
API-quoted swap as the payment leg *around* an already-discovered ENS agent
pair (`alice.sisoul.eth` finds `bob.sisoul.eth`), without adding a sisoul
governance or utility token.

## What went well (platform / docs we actually used)

- ENS Sepolia (ENSv2) name registration for `sisoul.eth`, `alice.sisoul.eth`,
  and `bob.sisoul.eth` gave us a stable human-readable identity root on chain
  11155111. The sisoul product can then treat those names as the discovery
  handle, with `did:key` kept as the cryptographic identifier behind the name.
- Foundry + `cast` against a public Sepolia RPC was enough to verify
  `namehash`, empty `resolve`, and a no-broadcast `eth_call` of `register`.

## What was painful

- `https://rpc.sepolia.org` returned HTTP 404 on 2026-12-04, which broke the
  default RPC many templates still print. We switched to
  `https://rpc.sepolia.ethpandaops.io` (chain id 11155111 confirmed).
- `forge script` under-estimated `CREATE` gas on current Sepolia (~993484
  estimated vs ~5.29M used). The deploy only landed with an explicit
  `--gas-limit 6000000` on `forge create`. For the later `register` writes we
  will not trust a local Foundry estimate alone; a live-node `cast estimate`
  returned 579859 gas per register, and the prepared `cast send` uses
  `--gas-limit 1000000`.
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
