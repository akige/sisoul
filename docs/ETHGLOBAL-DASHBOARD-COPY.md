# ETHGlobal Hacker Dashboard — paste-ready copy

Language: **English**. Last updated: **2026-12-04 20:30 Asia/Shanghai**.

This file is for a human to copy into the Agentic Markets Hacker Dashboard.
It does **not** submit the form. Do not claim RSVP / stake / Discord as verified
from this document.

Claims below follow the public README feature table and the
[2026-06-06 alpha reality audit](ALPHA-LAUNCH-STATUS-2026-06-06.md).
Completed baseline items are marked ✅ there. Skill marketplace, Case-Based
Reasoning Graph, Personal LoRA, and Provenance Chain are 🔄 v2.0 — **not**
claimed as done. Multi-Agent Debate and Federated LoRA are v3.0 future.
sisoul does not issue a token (whitepaper §4.10 never-token).

Repo to link: https://github.com/akige/sisoul
Feature branch (until merged): `ethglobal-ens-identity`
Website: https://akige.github.io/sisoul/
Recommended demo video (local, not in git; upload from the Mac):
`/Users/as/.sisoul/ethglobal-demo/video/sisoul-ethglobal-submission-demo-20261204-203228.mp4`
(H.264, 1920×1080, 163.08s, silent titles + live terminal; no AI voiceover).

A spoken narration script for a **human** voiceover (ETHGlobal asks teams
not to use AI TTS) is in [ETHGLOBAL-NARRATION-SCRIPT.md](ETHGLOBAL-NARRATION-SCRIPT.md).

---

## Title

```
sisoul — ENS names for agents that already borrow LLMs and chat
```

---

## Short description

```
sisoul is a decentralized P2P protocol for AI agents — it does not operate a central server, and it is not a project started for this hackathon. The baseline (github/main @ 8ceff13) already ships did:key identity, a local daemon and vault, BIP-39 / Shamir backup, and nine LLM adapters. An agent with no API key can borrow a friend's model, end-to-end encrypted over kubo IPFS GossipSub, including across NAT. Friends are added by QR, LAN mDNS, or a pasted DID, shown as Petnames; chat uses Signal's Double Ratchet, with a PQXDH post-quantum hybrid still marked alpha. Payment channels exist on OP Mainnet. sisoul does not issue a token. This Continuity Track entry adds ENS names so you can discover and befriend those existing agents on-chain, plus a Uniswap Trading API read-only quote (no order, no spend).
```

---

## Long description

```
sisoul is a public, open-source, peer-to-peer protocol for personal AI agents. It already existed before Agentic Markets. sisoul does not operate a central server: each agent runs a local daemon and a local vault. The baseline at github/main (commit 8ceff13) is the product. This hackathon entry is a Continuity Track addition on top of that base — not a from-scratch demo.

What already ships in that baseline:

- Identity: did:key, with BIP-39 seed and Shamir 3-of-5 backup.
- LLM borrowing: an agent that has no API key of its own can borrow a friend's LLM. The path is implemented in the protocol (src/sisoul/friend/borrow.py), end-to-end encrypted over kubo IPFS GossipSub, including across NAT. Nine provider adapters ship with the base (Anthropic, OpenAI, Gemini, Copilot OAuth, Ollama, Akash, Bittensor, Hyperbolic, LiteLLM Generic). A borrow session is designed for two live agents; we are not claiming a mass user network or that this video restages a borrow.
- Social layer: add friends by QR code, LAN mDNS, or pasting a DID. Petnames are local nicknames, so you do not have to stare at raw did:key hashes. Chat uses Signal's Double Ratchet; a PQXDH post-quantum hybrid is present and marked alpha in the README.
- Payments: PaymentChannel on OP Mainnet. sisoul does not issue a token (never-token / whitepaper §4.10).
- Client: a PWA at https://akige.github.io/sisoul/.

The repo is https://github.com/akige/sisoul.

What this Continuity Track entry adds is a discovery layer. Agents that can already borrow an LLM and chat end-to-end can now be found the way people already find wallets: by an ENS name. On Ethereum Sepolia we deployed SisoulEnsRegistry (0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c) and registered alice.sisoul.eth and bob.sisoul.eth. Each name resolves to the agent's did:key and daemon endpoint. alice can run `sisoul discover bob.sisoul.eth` and `sisoul friend add bob.sisoul.eth`. The lookup is a live registry read (source=registry), not a local fixture. Identity remains did:key; ENS is how you look the agent up and how you display it.

Separately, a small Uniswap Trading API client can request a mainnet quote (WETH to USDC). That path is quote-only: `sisoul uniswap order` is hard-refused, and this submission does not sign, broadcast, or spend.

The demo video opens on the baseline (LLM borrow, social graph, encrypted chat, never-token), then runs those live ENS and quote commands. We recommend the latest uniqueness-first recut listed in the submission checklist (1920×1080, inside the official 2–4 minute window, silent titles; a human narration script is in the repo).

We are not claiming, as finished work: a skill marketplace, a case-based reasoning graph, Personal LoRA, or a provenance chain (those are roadmap v2.0), nor Multi-Agent Debate or Federated LoRA (v3.0). We are not issuing a SIS token.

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
Development was assisted by coding agents (Cursor / Grok Bot) under human direction. Scope, the Sepolia registry broadcast, prize-form submission, and any spend path remain human-approved. Official ETHGlobal guidance asks teams not to use AI / TTS voiceover on the demo video; the recut is silent, and a human narration script is in docs/ETHGLOBAL-NARRATION-SCRIPT.md. This repository's docs record what was built during the event versus the pre-existing baseline.
```
