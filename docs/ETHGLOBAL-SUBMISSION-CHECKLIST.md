# ETHGlobal Agentic Markets — Continuity submission checklist

Last verified: **2026-12-04 13:18 Asia/Shanghai**  
Track: **Continuity** (extend open-source sisoul)  
Org: **Panshi** · Entrant: **Guoshu Huang**  
Deadline (official): **Sunday 2026-12-06 12:00 pm EST** = **2026-12-07 01:00 Asia/Shanghai**  
Internal target: **2026-12-06 20:00 Asia/Shanghai**

Official sources used for this list (do not treat chat memory as source of truth):

- Rules / submit / video: https://ethglobal.com/events/agenticmarkets/info/details
- ENS prize: https://ethglobal.com/events/agenticmarkets/prizes/ens
- Uniswap Foundation prizes: https://ethglobal.com/events/agenticmarkets/prizes/uniswap-foundation
- Uniswap feedback form: https://developers.uniswap.org/hackathon-feedback

This file is prep material. **It does not submit the Hacker Dashboard.** A human must log in and click submit.

---

## A. Continuity Track / general submission

| Requirement (official) | Status | Evidence / notes |
|---|---|---|
| Submit via Hacker Dashboard by deadline | **GAP — needs human** | Agent must not log into the dashboard or submit. User action. |
| Project title, description, repo link | **Ready to paste** | Title suggestion: `sisoul — ENS agent identity & discovery`. Repo: https://github.com/akige/sisoul (branch `ethglobal-ens-identity` until merged). Site: https://akige.github.io/sisoul/ |
| Continuity: document pre-existing vs new work | **Ready** | README section `ETHGlobal Agentic Markets (December 2026) — old vs new`. Base tip `github/main` = `8ceff132531653fff9559aa943587fbb8b302e43`. Feature tip: branch `ethglobal-ens-identity` (verify with `git rev-parse github/ethglobal-ens-identity`; Day-4 prep landed at/after `2a8d9f0fedd921fe72ba85c99846d300051a9457`). |
| Version control with history (not one giant commit) | **Ready** | Multi-commit feature branch history Day-1 → Day-4 on `ethglobal-ens-identity`. |
| Demo video **2–4 minutes**, ≥720p, not sped up, no mobile phone, no TTS/AI voiceover, no music+text instead of talking | **Local cut Ready / upload GAP** | Local file (not in git, not uploaded): `/Users/as/.sisoul/ethglobal-demo/video/sisoul-ethglobal-submission-demo-20261204-131525.mp4` (symlink `…/sisoul-ethglobal-submission-demo-latest.mp4`). H.264 **1920×1080**, **133.83 s** (~2:14), covers live ENS discover + Uniswap **quote-only**. **Silent terminal recording** (no TTS). Official tips prefer clear spoken narration — consider adding a **human** voiceover before dashboard upload. Do **not** use AI voiceover. Agent will not upload to YouTube/dashboard. |
| Select up to 3 Partner Prizes on last form step | **GAP — needs human** | Suggested: ENS + Uniswap Foundation Continuity prize. Confirm on dashboard. |
| AI tool attribution if used | **Partial Ready** | Add a short “AI assistance” note in the dashboard description (Cursor / Grok Bot assisted coding; humans directed scope, registry broadcast, and prize forms). Spec-driven artifacts: none required beyond this repo’s docs. |
| RSVP / stake / Discord | **Unverified** | Prior chat claims only — **not** verified against the Hacker Dashboard in this session. Do not claim verified. |

---

## B. ENS prize — Best Integration of AI Agents with ENSv2

Source: https://ethglobal.com/events/agenticmarkets/prizes/ens

| Requirement | Status | Evidence |
|---|---|---|
| ENS obviously improves agent identity / discoverability (not cosmetic) | **Ready** | `sisoul discover bob.sisoul.eth` / `friend add` resolve on-chain `(did, endpoint)`; petname/PWA prefer ENS display. |
| Agent names registered on Sepolia or Mainnet and resolve | **Ready (Sepolia)** | `alice.sisoul.eth`, `bob.sisoul.eth` under `sisoul.eth` on Ethereum Sepolia `11155111`. Registry `SisoulEnsRegistry` = `0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c`. |
| Demo functional, **no hard-coded fixture values** | **Ready** | Live run with `SISOUL_ENS_FIXTURE` unset; discover `source=registry`. |
| Link to a **working live demo** (video alone won’t qualify) | **GAP / partial** | Reproducible live path: docs/ETHGLOBAL-ENS-DEMO.md + public Sepolia registry. Public site https://akige.github.io/sisoul/ is the product home; ENS CLI/PWA path is the functional demo. If judges require a hosted always-on agent endpoint, that still needs a public URL beyond `127.0.0.1` demo endpoints — **human decision**. |

Public verify (read-only):

```bash
export SISOUL_ENS_REGISTRY=0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c
export ETH_RPC_URL=https://ethereum-sepolia-rpc.publicnode.com
sisoul ens resolve bob.sisoul.eth
sisoul discover bob.sisoul.eth --json   # needs a running bob daemon for endpoint health
```

---

## C. Uniswap Foundation prize (incl. Continuity-only tier)

Source: https://ethglobal.com/events/agenticmarkets/prizes/uniswap-foundation

| Requirement | Status | Evidence |
|---|---|---|
| Public open-source GitHub repo | **Ready** | https://github.com/akige/sisoul |
| Root `FEEDBACK.md` | **Ready** | [/FEEDBACK.md](../FEEDBACK.md) |
| Submit Uniswap Developer Feedback Form with link to `FEEDBACK.md` | **GAP — needs human** | https://developers.uniswap.org/hackathon-feedback — agent must not submit the form. |
| README points to relevant integration code | **Ready after Day-4 doc pass** | See README old-vs-new + links below. |
| Integration of Uniswap stack | **Ready (API quote-only)** | `src/sisoul/onchain/uniswap_trading.py`, CLI `sisoul uniswap quote`. Live `POST /v1/quote` HTTP 200 (WETH→USDC mainnet). **`/order` hard-refused**; no spend/broadcast. |

FEEDBACK.md public URL once branch is visible:

`https://github.com/akige/sisoul/blob/ethglobal-ens-identity/FEEDBACK.md`

---

## D. Repo pointers (old vs new)

| Area | Path |
|---|---|
| ENS registry contract | `contracts/src/SisoulEnsRegistry.sol` |
| Deployments | `contracts/DEPLOYMENTS.md` |
| ENS Python resolve | `src/sisoul/onchain/ens.py`, `src/sisoul/identity/ens_identity.py` |
| CLI | `sisoul ens`, `sisoul discover`, `sisoul friend add <ens>`, `sisoul uniswap quote` |
| Uniswap Trading API client (quote-only) | `src/sisoul/onchain/uniswap_trading.py`, `src/sisoul/cli_commands/uniswap.py` |
| Demo narrative | `docs/ETHGLOBAL-ENS-DEMO.md` |
| Uniswap prize feedback | `FEEDBACK.md` |
| Untouched by design | Whitepaper §4.10; token economics; `PIPRegistry` / `PaymentChannel` / `SisoulSBT` / `SkillRegistry` |

---

## E. Local artifacts (not in git)

| Artifact | Path | Notes |
|---|---|---|
| Submission-length demo video | `/Users/as/.sisoul/ethglobal-demo/video/sisoul-ethglobal-submission-demo-20261204-131525.mp4` | 133.83s, 1920×1080; latest symlink beside it |
| Earlier short ENS-only cut (~30s) | `…/sisoul-ens-discover-alice-bob-20261204-125108.mp4` | Too short for ETHGlobal upload; keep as appendix |
| Uniswap quote evidence (redacted) | `/Users/as/.sisoul/ethglobal-demo/uniswap/quote-evidence-20261204.json` | No API key inside |
| API key file | `/Users/as/.sisoul/ethglobal-demo/uniswap-api-key` | chmod 600; **never commit** |

---

## F. Human-only remaining actions (ordered)

1. Optional: add **human** voiceover to the 2:14 local MP4 (do not use AI TTS).
2. Upload video through the **Hacker Dashboard** (not YouTube unless you choose to host separately).
3. Fill dashboard fields; select ENS + Uniswap partner prizes (≤3 total).
4. Submit https://developers.uniswap.org/hackathon-feedback with the public `FEEDBACK.md` URL.
5. Confirm RSVP/stake/Discord status yourself on the dashboard (this checklist does not verify them).
6. Decide whether to merge `ethglobal-ens-identity` → `main` before or after judging (agent will not push `main`).
7. If ENS judges require a public live endpoint URL, host alice/bob endpoints beyond localhost.

Agent stop line: **no dashboard submit, no `/order`, no broadcast, no key printing.**
