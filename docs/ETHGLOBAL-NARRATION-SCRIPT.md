# Human narration script for the ETHGlobal demo video

**Do not use AI TTS, system TTS, or any synthesized voice on the submission
video.** ETHGlobal's official demo-video tips say not to use a text-to-speech
synthesizer / AI voiceover. This script is for a **human** to record, or to
read while presenting.

Aligned to the recommended silent recut:

`/Users/as/.sisoul/ethglobal-demo/video/sisoul-ethglobal-submission-demo-20261204-203228.mp4`

H.264, 1920×1080, **163.08 s** (~2:43). Times below are approximate to a few
seconds. Leave short gaps while commands run; do not rush.

Chinese is a convenience track for the speaker, not a second subtitle track
that must appear on the file.

---

## 0:00–0:04 — built-in title card

On screen: sisoul as a decentralized P2P protocol; LLM borrow and social
chat already in the base; Continuity adds ENS names.

English (optional, or stay silent through this card):

> sisoul is a decentralized peer-to-peer protocol for AI agents.

中文对照：sisoul 是一套去中心化的 P2P AI agent 协议。

---

## 0:04–0:24 — baseline uniqueness

On screen: no central server; did:key and vault; LLM borrow over GossipSub;
nine adapters; QR / mDNS / DID friends; Petnames; Double Ratchet and PQXDH
(alpha); payment channels; never-token; repo and site.

English:

> sisoul does not operate a central server. This is not a project we started
> for the hackathon. The baseline already on github/main gives every agent a
> did:key identity, a local daemon and vault, and BIP-39 or Shamir backup.
>
> If an agent has no API key, it can borrow a friend's language model —
> end-to-end encrypted over kubo IPFS GossipSub, including across NAT. Nine
> LLM adapters ship in the base. A borrow needs two live agents; we are not
> restaging that call in this recording.
>
> Friends are added by QR code, LAN mDNS, or pasting a DID, and shown as
> Petnames. Chat uses Signal's Double Ratchet, with a post-quantum PQXDH
> hybrid that we still mark alpha. Payment channels already exist on
> Optimism mainnet. And sisoul does not issue a token.

中文对照：sisoul 不运营中心服务器，也不是为这次比赛从零做的。基线已经有
did:key、本地 daemon 和 vault，以及 BIP-39 / Shamir 备份。没有 API key 的
agent 可以通过好友、经 kubo IPFS GossipSub 端到端加密、跨 NAT 借用对方的
LLM；基线还带 9 种模型适配器。互借需要两端都在线，本片没有重演一次 borrow。
加好友可以用二维码、局域网 mDNS，或粘贴 DID，并用 Petname 显示。聊天是
Signal Double Ratchet，PQXDH 后量子混合仍标 alpha。支付通道已在 OP
Mainnet。sisoul 不发行代币。

---

## 0:24–0:44 — what this Continuity entry adds

On screen: ENS finds agents that can already borrow and chat; alice / bob
on Sepolia; live discover and friend-add; Uniswap quote-only; explicit
non-claims (marketplace, case graph, LoRA, provenance, debate).

English:

> What we added for Continuity is a way to find those existing agents.
> ENS is the lookup, not the product. alice.sisoul.eth and bob.sisoul.eth
> are registered on Ethereum Sepolia. You can discover and add a friend
> by that human-readable name — live on-chain, not a fixture. We also
> request a Uniswap Trading API quote only. There is no order and no spend.
>
> We are not claiming a skill marketplace, a case graph, Personal LoRA,
> or a provenance chain. Those are later roadmap work.

中文对照：这次 Continuity 加的是发现层：用 ENS 找到已经能互借 LLM、能加密
聊天的 agent，而不是从零做的 demo。alice / bob 已在 Sepolia 登记，可用
人名发现并加好友，是链上实况，不是本地 fixture。另外只做 Uniswap 只读
报价，不下单、不花费。技能市场、案例图、Personal LoRA、出处链等仍是路线图，
不在本片里宣称已完成。

---

## 0:44–0:58 — isolated daemons, compact health

On screen: alice :9876 and bob :9877, status=ok. Isolated vaults, not the
operator's `~/.sisoul`.

English:

> We start two isolated daemons — alice and bob — not the operator's main
> vault. Both report health status ok.

中文对照：启动隔离的 alice / bob daemon，不动用户主 vault。两边 health 都是 ok。

---

## 0:58–1:14 — live ENS resolve

On screen: `sisoul ens resolve bob.sisoul.eth` → did, endpoint, owner.

English:

> alice resolves bob.sisoul.eth against the Sepolia registry. You get
> bob's did:key, the daemon endpoint, and the on-chain owner. The fixture
> environment variable is unset.

中文对照：alice 在 Sepolia 注册表上解析 bob.sisoul.eth，得到 did:key、端点
和链上 owner。没有使用本地 fixture。

---

## 1:14–1:30 — cast cross-check

On screen: `cast call resolve` and `ownerOf` with the known bob namehash.

English:

> The same record, checked with cast on the known namehash: same did,
> same endpoint, same owner. This is the registry, not a hard-coded table.

中文对照：用已知 namehash 做 cast 交叉验证，did、端点、owner 一致。这是注册表，
不是写死的表。

---

## 1:30–1:48 — discover, source=registry

On screen: ENS discovery SUCCESS, source=registry; note that a retired
prekey directory_error is expected, not a failed lookup.

English:

> alice discovers bob by ENS name. The source is registry — a live
> on-chain match. The old prekey directory is retired, so a directory
> error in the raw JSON is expected. It is not a failed discovery.

中文对照：alice 用 ENS 名发现 bob，source 是 registry，链上命中。旧的
prekey directory 已退役，原始 JSON 里的 directory_error 是预期提示，不是
发现失败。

---

## 1:48–2:10 — friend add and list

On screen: friend add / list-didkey, method=ens, source=registry.

English:

> alice adds bob as a friend by that ENS name. The existing friend layer
> stores the peer under bob.sisoul.eth. Identity is still did:key. ENS is
> how you find them and how you label them.

中文对照：alice 用 ENS 名把 bob 加为好友。已有的好友层用 bob.sisoul.eth
来标记。身份仍是 did:key，ENS 负责查找和显示。

---

## 2:10–2:30 — Uniswap read-only quote

On screen: compact WETH to USDC quote, HTTP 200, order hard-refused.

English:

> A Uniswap Trading API quote on mainnet, WETH to USDC. This is read-only.
> sisoul refuses the order path. No signature, no broadcast, no spend.

中文对照：Uniswap Trading API 主网 WETH 到 USDC 只读报价。order 路径被拒绝。
不签名、不广播、不花费。

---

## 2:30–2:43 — close

On screen: protocol first, then ENS discovery; repo link; no secrets.

English:

> So: the protocol already lets agents borrow a model and chat in private.
> This entry adds ENS names so you can find those agents. Thank you.

中文对照：协议里已经能互借模型和加密聊天；这次比赛加的是用 ENS 找到这些
agent。谢谢。

---

## Recording notes for the speaker

- Speak slightly slower than conversation speed; the cards stay on screen
  long enough.
- If you add a voice take later, mux it yourself. Do not ask an assistant
  to bake in a synthesized track.
- Do not upload earlier cuts (`…-131525.mp4`, `…-181953.mp4`); those are
  kept on disk only.
