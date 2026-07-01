# VC Thesis Screener — fork notes

This is a fork of [zoharbabin/due-diligence-agents](https://github.com/zoharbabin/due-diligence-agents),
retargeted from forensic M&A data-room due diligence to **VC pitch-deck
screening against a fund's investment thesis**. The underlying engine
(orchestrator, citation-tracing extraction, quality gates, knowledge
graph, reporting pipeline) is untouched — only the domain layer changed.

Everything below is additive. The original 9 M&A specialists
(legal/finance/commercial/producttech/cybersecurity/hr/tax/regulatory/esg)
and the Acquirer Intelligence agent still exist and still work; a VC deal
config just disables the ones it doesn't need. Nothing was deleted, so
the original M&A use case is unaffected if you ever need it.

## What was added

| Piece | File(s) | Mirrors |
|---|---|---|
| 7 VC specialist agents | `src/dd_agents/agents/vc_specialists.py` | `agents/specialists.py` |
| VC specialist prompts | `src/dd_agents/agents/prompts/specialists/{market,team,product,traction,competitive,gtm,startup_financials}.md` | `prompts/specialists/finance.md` etc. |
| Thesis Fit synthesis agent | `src/dd_agents/agents/thesis_fit.py` | `agents/acquirer_intelligence.py` |
| Thesis Fit prompt | `src/dd_agents/agents/prompts/synthesis/thesis_fit.md` | `prompts/synthesis/acquirer_intelligence.md` |
| `FundThesis` config model | `src/dd_agents/models/config.py` (`FundThesis` class + `DealConfig.fund_thesis` field) | `BuyerStrategy` / `DealConfig.buyer_strategy` |
| New `AgentName` enum members | `src/dd_agents/models/enums.py` (`MARKET`, `TEAM`, `PRODUCT`, `TRACTION`, `COMPETITIVE`, `GTM`, `STARTUP_FINANCIALS`, `THESIS_FIT`) | — |
| Registration hook | `src/dd_agents/agents/registry.py` (`_ensure_builtins` now also calls `_register_vc_builtins()`) | — |
| Pipeline wiring | `src/dd_agents/orchestrator/engine.py` (new block mirroring the `buyer_strategy` → Acquirer Intelligence block, keyed on `fund_thesis` instead) | — |
| HTML report section | `src/dd_agents/reporting/html_thesis_fit.py` (`ThesisFitRenderer`) + wiring in `html.py` / `computed_metrics.py` | `html_strategy.py` (`StrategyRenderer`) |
| Config template | `config/fund-thesis.template.json` | `config/deal-config.template.json` |
| Agent colors | `src/dd_agents/agents/descriptor.py` (`DEFAULT_AGENT_COLORS`) | — |

## The 7 VC specialists

- **Market** — TAM/SAM/SOM methodology, market structure, "why now" timing
- **Team** — founder-market fit, track record, key-person risk, cap-table equity anomalies
- **Product** — moat/defensibility, technical differentiation, product maturity vs. claims, IP status
- **Traction** — revenue/usage growth quality, retention/cohort data, customer concentration, proof of demand
- **Competitive** — landscape completeness, differentiation credibility, incumbent threat response
- **GTM** — unit economics (CAC/LTV/payback), sales-motion fit, channel scalability, distribution advantage
- **Startup Financials** — burn/runway reconciliation, use of funds, valuation basis, cap-table sanity, financial-model integrity

Each one follows the exact same fail-closed, citation-mandatory pattern as
the original M&A specialists: every finding must cite an exact quote from
the deck, findings without citations get auto-downgraded to P3, and gaps
are written explicitly rather than silently skipped. Severity (P0-P3) is
redefined for VC context in each prompt file (P0 = fund-thesis dealbreaker,
P1 = material concern needing partner discussion, P2 = notable but not
blocking, P3 = minor/informational).

## The Thesis Fit agent

Mirrors Acquirer Intelligence exactly (single-pass, reads pre-merged
findings, ~15-75 turns, read-only) but scores against `fund_thesis`
instead of `buyer_strategy`, and — importantly — separates two
independent axes instead of collapsing them into one score:

1. **`company_quality`** — is this objectively a strong company?
2. **`thesis_fit`** — does it match *this specific fund's* thesis, regardless of general quality?

A verdict of `pass_conflicts_with_thesis` is forced whenever a finding
matches a fund's declared `anti_thesis` red flag, even if the company is
otherwise strong — the prompt explicitly instructs the model not to let
enthusiasm override a stated hard rule.

## Getting started

1. Copy `config/fund-thesis.template.json` to your project directory and fill in:
   - `buyer` = your fund's identity (reused M&A field name — the schema wasn't renamed to keep this a minimal, non-breaking diff)
   - `target` = the startup being screened
   - `fund_thesis` = your actual investment thesis, stage/check-size/sector/geo focus, key criteria, and anti-thesis red flags
   - `data_room.path` = the folder containing the pitch deck (and any supporting docs: financial model, cap table, data room extras)
2. Run the pipeline exactly as documented in `docs/user-guide/running-pipeline.md` — no CLI changes were made
3. Open the generated HTML report — you'll see a new "Fund Thesis Fit" section with the verdict, criteria alignment table, and anti-thesis matches

## Known gaps / next steps (not yet done in this pass)

- **Vision ingestion**: the original extraction pipeline is tuned for dense contract text (PDF/DOCX/XLSX). Pitch decks are visual — slides with charts, logos, and layout carry meaning that a text-only extraction will miss. Add a vision-model pass (Claude/GPT-4V) for deck ingestion specifically.
- **Scoring formula / composite score**: the Thesis Fit agent currently returns qualitative `company_quality` / `thesis_fit` ratings and a `verdict`, not a numeric weighted composite score. If you want a single sortable number across a pipeline of decks, add a weighted formula (e.g. `market*0.25 + team*0.25 + traction*0.25 + product*0.25`) on top of the per-specialist findings.
- **Portfolio memory**: the underlying engine already has a compounding knowledge graph across runs (see `docs/knowledge-architecture.md`). Not yet wired to seed from your fund's existing portfolio/pass history — doing so would let the tool learn your fund's actual (not just stated) pattern over time.
- **PDF extraction license**: the optional `pymupdf` dependency is AGPL-3.0. Fine for local/internal use; if you ever host this as a service for other people, swap to `pdfplumber`/`pypdf` (permissive) or buy an Artifex commercial license first — see `NOTICE`.
- **Not yet run end-to-end**: this pass added and wired the code (syntax-checked) but has not been executed against a real pitch deck — you'll need `claude-agent-sdk` credentials and Python 3.12+ to do a first live run and sand down any rough edges in the new agents' output parsing.
