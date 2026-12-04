# ETHGlobal Hacker Dashboard — paste-ready copy

Language: **English**. Last updated: **2026-12-04 18:23 Asia/Shanghai**.

This file is for a human to copy into the Agentic Markets Hacker Dashboard.
It does **not** submit the form. Do not claim RSVP / stake / Discord as verified
from this document.

Repo to link: https://github.com/akige/sisoul
Feature branch (until merged): `ethglobal-ens-identity`
Website: https://akige.github.io/sisoul/
Demo video (local, not in git; upload from the Mac):
`/Users/as/.sisoul/ethglobal-demo/video/sisoul-ethglobal-submission-demo-20261204-181953.mp4`
(H.264, 1920×1080, 158.42s, silent titles + live terminal; no AI voiceover).

---

## Title

```
sisoul — ENS names for an existing P2P agent protocol
```

---

## Short description

```
sisoul is an existing open-source P2P agent protocol — not a project started for this hackathon. Agents already have did:key identities, a local daemon, friends, chat, and payment channels, and the protocol does not issue a token (never-token). This Continuity Track entry adds human-readable ENS names so one sisoul agent can discover and befriend another from an on-chain registry, plus a Uniswap Trading API read-only quote (no order, no spend).
```

---

## Long description

```
sisoul is a public, open-source protocol for personal AI agents that already existed before Agentic Markets. The baseline (github/main @ 8ceff13) gives every agent a did:key identity, a local daemon for peer-to-peer talk, a friend graph, chat, and payment channels. The project is deliberately never-token: it does not launch or require a sisoul token. The product site is https://akige.github.io/sisoul/ and the repo is https://github.com/akige/sisoul.

This Continuity Track entry does not replace that protocol. It adds a discovery layer so agents can find each other the way people already find wallets: by an ENS name.

On Ethereum Sepolia we deployed SisoulEnsRegistry (0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c) and registered alice.sisoul.eth and bob.sisoul.eth. Each name resolves to the agent's did:key and its daemon endpoint. alice can run `sisoul discover bob.sisoul.eth` and `sisoul friend add bob.sisoul.eth`; the lookup is a live registry read (source=registry), not a local fixture or a hard-coded table. The existing friend layer then stores the peer under that ENS name. Identity remains did:key; ENS is how you look the agent up and how you display it.

Separately, a small Uniswap Trading API client can request a mainnet quote (WETH to USDC). That path is quote-only: `sisoul uniswap order` is hard-refused, and this submission does not sign, broadcast, or spend.

The demo video is a live terminal session of those commands, prefaced with what the base protocol already is. A 2:38 recut (1920×1080) is the file we recommend uploading; earlier shorter cuts are retired.

We are applying for the ENS and Uniswap Foundation Continuity prizes. Uniswap qualification also needs the root FEEDBACK.md and a human-submitted developers.uniswap.org/hackathon-feedback form linking to:

https://github.com/akige/sisoul/blob/ethglobal-ens-identity/FEEDBACK.md
```

---

## Suggested partner prizes (human must tick on the form)

- ENS — Best Integration of AI Agents with ENSv2
- Uniswap Foundation — Build with Uniswap (Continuity Track tier, if shown as a separate prize; it still counts as one partner)

Maximum 3 partner prizes. Do not select prizes you did not use.

---

## AI assistance note (paste if the form asks)

```
Development was assisted by coding agents (Cursor / Grok Bot) under human direction. Scope, the Sepolia registry broadcast, prize-form submission, and any spend path remain human-approved. This repository's docs (FEEDBACK.md, docs/ETHGLOBAL-ENS-DEMO.md, this file) record what was built during the event versus the pre-existing baseline.
```
