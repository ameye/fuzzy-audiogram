# Journal sweep — fuzzy logic in medicine, Q1/Q2, no or low APC

**Manuscript:** Fuzzy Audiometric Index (Mamdani FIS, 42 rules, NHANES, weighted κ 0.93/0.89)
**Constraint:** Q1 or Q2 only · no APC, or low APC · amenable to fuzzy-logic-in-medicine work
**Compiled:** 6 December 2026

## How the claims were verified

- **Quartile:** SJR 2025 with its category, read from Scimago (fetch of 6 Dec 2026).
  **JCR is subscription-only and was not reachable, so the quartile test is met on Scimago alone.**
- **APC:** DOAJ API (authoritative for fully open-access titles) and the publisher's own
  open-access page for the hybrid route.
- **The free route:** Elsevier's own page for *Artificial Intelligence in Medicine* states the two
  publishing choices verbatim — "Open access … An open access publication fee is payable" vs
  "Subscription … **No open access publication fee**." DOAJ absence confirms none of the titles
  below is currently mandatory-APC.

## Excluded before the list

- **Ear and Hearing** — rejected (documented).
- **International Journal of Audiology** — rejected (documented).
- **Biomedical Signal Processing and Control** — excluded on the assumption this is the latest desk
  rejection; correct me if that one was CMPB instead.
- **Computer Methods and Programs in Biomedicine** — *not* excluded: marked "in preparation",
  appears never to have been submitted.

## Tier 1 — methods + clinical validation, $0 APC (hybrid, subscription route)

| Journal | SJR 2025 · quartile (category) | APC | Why it fits this paper |
|---|---|---|---|
| **Artificial Intelligence in Medicine** | 1.659 · Q1 (Health Informatics; AI; Medicine misc) | $0 subscription | Aims require *both* technical and medical depth on real clinical domains. A 42-rule Mamdani index returning continuous severity instead of a crisp grade is exactly interpretable decision support |
| **Journal of Biomedical Informatics** | 1.320 · Q1 (Health Informatics; CS Applications) | $0 | Informatics contribution with evaluation is their core business |
| **International Journal of Medical Informatics** | 1.278 · Q1 (Health Informatics) | $0 | Clinical decision support and its evaluation |
| **Computer Methods and Programs in Biomedicine** | 1.233 · Q1 (Health Informatics; CS Applications; Software) | $0 | Methods + software + validation; your v4 draft was built for it |
| **Computers in Biology and Medicine** | 1.375 · Q1 (Health Informatics, 18/168; CS Applications) | $0 | Computational method with biomedical validation; high volume, fast triage |
| **Journal of Medical Systems** | 1.299 · Q1 (Health Informatics; Health Info Management; Information Systems) | $0 | Applied clinical/health IT; softer methods bar; best acceptance odds in this tier |

## Tier 2 — applied AI / soft computing, $0 APC, needs reframing as a knowledge or engineering contribution

| Journal | SJR 2025 · quartile | APC | Note |
|---|---|---|---|
| **Engineering Applications of Artificial Intelligence** | 1.782 · Q1 (AI) | $0 | Wants a measurable engineering application, not a clinical narrative |
| **Knowledge-Based Systems** | 1.753 · Q1 (AI; Information Systems) | $0 | Framing: fuzzy rule base as explicit clinical knowledge vs black box |
| **Expert Systems with Applications** | 1.939 · Q1 (AI; CS Applications) | $0 | Very high volume, long queues; applied fuzzy systems routine there |
| **Applied Soft Computing** | 1.456 · Q1 (Software) | $0 | Expects comparison against crisp and ML baselines |

## Tier 3 — hearing and ENT, $0 APC, but two desk rejections already in this space

| Journal | SJR 2025 · quartile | APC | Note |
|---|---|---|---|
| **European Archives of Oto-Rhino-Laryngology** | 0.787 · Q1 (Otorhinolaryngology) | $0 | Best odds in ENT for a diagnostic-accuracy study |
| **Hearing Research** | 0.891 · Q2 (Sensory Systems) | $0 | Only as a measurement/methods paper |
| **Laryngoscope** | 1.029 · Q1 | $0 | Needs a clinical-outcome claim, not a modelling claim |
| **Otology and Neurotology** | 0.866 · Q1 | $0 | Would ask what changes in the clinic |

## Tier 4 — fuzzy-theory venues, $0 APC, highest desk-reject risk for an application paper

| Journal | SJR 2025 · quartile | APC | Note |
|---|---|---|---|
| **IEEE Transactions on Fuzzy Systems** | Q1 (Applied Mathematics, 13/683) | $0 | Expects fuzzy-mathematics novelty; application alone is usually desk-rejected |
| **Fuzzy Sets and Systems** | 0.720 · Q1 (Logic) / Q2 (AI) | $0 | Theory venue; same caveat |

## Tier 5 — fully open access with a real price

| Journal | SJR 2025 · quartile | APC (DOAJ) | Note |
|---|---|---|---|
| **Clinical and Experimental Otorhinolaryngology** | 0.910 · Q1 | **$1,000** | Cheapest Q1 found; Korean society; confirm appetite for computational methods |
| **Digital Health** | 0.991 · Q1 (CS Applications) / Q2 (Health Informatics) | **$2,000** | Applied digital health; broad remit |
| **International Journal of Fuzzy Systems** | 0.714 · Q2 | **$2,590** | Applied fuzzy work; easiest acceptance of the paid options |
| **Trends in Hearing** | 1.089 · Q1 (Otorhinolaryngology; Speech and Hearing) | **$2,650** | Best thematic fit among OA audiology titles |
| **BMC Medical Informatics and Decision Making** | 1.224 · Q1 (Health Informatics) | **$3,090** | Waivers exist but not for a Saudi-affiliated author |

## Excluded on quartile

- **Health Informatics Journal** — SJR 0.596, **Q3 Health Informatics**. Below your floor.
- **Methods of Information in Medicine** — SJR 0.593; its Q1 is in *Advanced and Specialized
  Nursing*, not Health Informatics. Qualifies on the letter of the rule, not its purpose.

## Why three desk rejections, and what changes

The paper sits between two readerships: audiology venues read it as a modelling exercise, AI venues
read it as an audiometry application. Three rejections is a pattern, not bad luck.

What converts it for Tier 1:

1. **Add decision-analytic evaluation** — decision-curve analysis and net reclassification of the
   FAI against PTA-4 thresholds. A new index is a contribution only if a decision changes.
2. **Report against TRIPOD+AI and PROBAST-AI** — informatics venues now screen for these at triage;
   their absence plausibly caused at least one desk rejection.
3. **State the decision the number changes** — referral at a graded probability rather than a fixed
   25 dB step, and who acts on it.
4. **Keep the fuzzy construction explicit** — rule table, partition, auditable output. That is the
   differentiator against a gradient-boosted classifier and the argument Tier 1 and Tier 2 both buy.

## What would reorder this list

- **APC ceiling of $1,000 accepted** → CEORL moves to the top of the paid set.
- **PubMed indexing and speed over prestige** → European Archives ORL.
- **Another desk rejection and the strategy changes** → Tier 2 (KBS / EAAI) is more receptive to an
  application with a clear engineering comparison than Tier 1, which will keep asking for the
  clinical decision layer.
