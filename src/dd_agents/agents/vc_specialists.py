"""VC specialist agent runners -- 7 domain specialists for pitch-deck screening.

Core specialists: Market, Team, Product, Traction.
Extended specialists: Competitive, GTM, Startup Financials.

Each specialist analyses ALL subjects (pitch decks) through its domain-specific
lens. Specialists run in parallel alongside the original 9 M&A specialists
during pipeline step 16; a VC deal config disables the M&A specialists it
doesn't need via ``forensic_dd.specialists.disabled``.

This module mirrors ``dd_agents.agents.specialists`` (the original M&A
specialist registry) exactly, so it plugs into the same ``AgentRegistry``,
``AgentDescriptor``, and prompt-loader machinery without any changes to the
orchestration engine other than the one-line hook in ``registry.py``.
"""

from __future__ import annotations

from dd_agents.agents.base import BaseAgentRunner
from dd_agents.agents.prompt_builder import (
    AgentType,
)
from dd_agents.agents.prompt_constants import (
    SEVERITY_PREAMBLE,
)
from dd_agents.agents.prompts.loader import load_builtin_specialist

# ---------------------------------------------------------------------------
# Focus area constants per specialist
# ---------------------------------------------------------------------------

MARKET_FOCUS_AREAS: list[str] = [
    "market_sizing_methodology",
    "tam_sam_som",
    "why_now",
    "market_structure",
    "market_growth_rate",
    "market_timing",
]

TEAM_FOCUS_AREAS: list[str] = [
    "founder_market_fit",
    "founder_background",
    "team_completeness",
    "key_person_risk",
    "cap_table_equity_anomalies",
    "prior_track_record",
]

PRODUCT_FOCUS_AREAS: list[str] = [
    "moat_defensibility",
    "technical_differentiation",
    "ip_patent_status",
    "product_maturity_stage",
    "vaporware_risk",
    "technical_debt",
]

TRACTION_FOCUS_AREAS: list[str] = [
    "revenue_growth",
    "usage_growth",
    "retention_cohort_quality",
    "customer_concentration",
    "proof_of_demand",
    "vanity_metric_detection",
]

COMPETITIVE_FOCUS_AREAS: list[str] = [
    "competitive_landscape_completeness",
    "differentiation_credibility",
    "incumbent_threat_response",
    "substitute_awareness",
]

GTM_FOCUS_AREAS: list[str] = [
    "unit_economics",
    "cac_ltv_payback",
    "sales_motion_fit",
    "channel_scalability",
    "distribution_advantage",
]

STARTUP_FINANCIALS_FOCUS_AREAS: list[str] = [
    "burn_runway_reconciliation",
    "raise_use_of_funds",
    "valuation_basis",
    "cap_table_sanity",
    "financial_model_integrity",
]

# ---------------------------------------------------------------------------
# Shared tool list for all VC specialist agents (identical to M&A specialists)
# ---------------------------------------------------------------------------

VC_SPECIALIST_TOOLS: list[str] = [
    "Read",
    "Write",
    "Glob",
    "Grep",
    "validate_finding",
    "validate_gap",
    "verify_citation",
    "resolve_entity",
    "get_subject_files",
    "search_similar",
    "read_office",
    "report_progress",
    "search_in_file",
    "get_page_content",
    "batch_verify_citations",
]


# ---------------------------------------------------------------------------
# Specialist agent classes
# ---------------------------------------------------------------------------


class MarketAgent(BaseAgentRunner):
    """Market specialist -- TAM/SAM/SOM methodology, market structure, why-now timing."""

    focus_areas: list[str] = MARKET_FOCUS_AREAS

    reference_categories: list[str] = ["market_research", "financial"]

    def get_agent_name(self) -> str:
        return "market"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("market").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("market").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


class TeamAgent(BaseAgentRunner):
    """Team specialist -- founder-market fit, track record, key-person risk."""

    focus_areas: list[str] = TEAM_FOCUS_AREAS

    reference_categories: list[str] = ["corporate_legal", "hr"]

    def get_agent_name(self) -> str:
        return "team"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("team").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("team").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


class ProductAgent(BaseAgentRunner):
    """Product specialist -- defensibility/moat, technical differentiation, maturity vs. claims."""

    focus_areas: list[str] = PRODUCT_FOCUS_AREAS

    reference_categories: list[str] = ["operational", "corporate_legal"]

    def get_agent_name(self) -> str:
        return "product"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("product").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("product").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


class TractionAgent(BaseAgentRunner):
    """Traction specialist -- revenue/usage growth, retention quality, proof of demand."""

    # Traction documents (revenue exports, cohort data) are dense and
    # numeric-heavy, similar to Finance in the M&A specialist set --
    # smaller batches keep citation quality high.
    max_subjects_per_batch: int = 7
    max_tokens_per_batch: int = 20_000

    focus_areas: list[str] = TRACTION_FOCUS_AREAS

    reference_categories: list[str] = ["financial", "sales"]

    def get_agent_name(self) -> str:
        return "traction"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("traction").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("traction").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


class CompetitiveAgent(BaseAgentRunner):
    """Competitive specialist -- landscape completeness, differentiation credibility."""

    focus_areas: list[str] = COMPETITIVE_FOCUS_AREAS

    reference_categories: list[str] = ["market_research", "sales"]

    def get_agent_name(self) -> str:
        return "competitive"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("competitive").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("competitive").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


class GTMAgent(BaseAgentRunner):
    """GTM specialist -- channel strategy, unit economics, sales-motion fit."""

    focus_areas: list[str] = GTM_FOCUS_AREAS

    reference_categories: list[str] = ["sales", "financial"]

    def get_agent_name(self) -> str:
        return "gtm"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("gtm").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("gtm").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


class StartupFinancialsAgent(BaseAgentRunner):
    """Startup Financials specialist -- burn/runway, cap table sanity, ask/valuation reasonableness."""

    # Financial models are dense and citation-heavy -- match Finance's
    # proven M&A configuration.
    max_subjects_per_batch: int = 7
    max_tokens_per_batch: int = 20_000

    focus_areas: list[str] = STARTUP_FINANCIALS_FOCUS_AREAS

    reference_categories: list[str] = ["financial", "corporate_legal"]

    def get_agent_name(self) -> str:
        return "startup_financials"

    def get_system_prompt(self) -> str:
        return load_builtin_specialist("startup_financials").role + " " + SEVERITY_PREAMBLE

    @staticmethod
    def domain_robustness() -> str:
        return load_builtin_specialist("startup_financials").domain_guidance

    def get_tools(self) -> list[str]:
        return list(VC_SPECIALIST_TOOLS)


# ---------------------------------------------------------------------------
# Registry for convenient iteration
# ---------------------------------------------------------------------------

VC_SPECIALIST_TYPES: list[AgentType] = [
    AgentType.MARKET,
    AgentType.TEAM,
    AgentType.PRODUCT,
    AgentType.TRACTION,
    AgentType.COMPETITIVE,
    AgentType.GTM,
    AgentType.STARTUP_FINANCIALS,
]

VC_SPECIALIST_CLASSES: dict[AgentType, type[BaseAgentRunner]] = {
    AgentType.MARKET: MarketAgent,
    AgentType.TEAM: TeamAgent,
    AgentType.PRODUCT: ProductAgent,
    AgentType.TRACTION: TractionAgent,
    AgentType.COMPETITIVE: CompetitiveAgent,
    AgentType.GTM: GTMAgent,
    AgentType.STARTUP_FINANCIALS: StartupFinancialsAgent,
}


# ---------------------------------------------------------------------------
# Self-register VC specialist agents with the AgentRegistry
# ---------------------------------------------------------------------------


def _register_vc_builtins() -> None:
    """Register the 7 built-in VC specialist agents with the AgentRegistry."""
    from dd_agents.agents.descriptor import DEFAULT_AGENT_COLORS, AgentDescriptor
    from dd_agents.agents.prompt_builder import SPECIALIST_FOCUS
    from dd_agents.agents.prompt_constants import build_citation_mandate
    from dd_agents.agents.registry import AgentRegistry

    agents_to_register: list[tuple[str, str, type[BaseAgentRunner], list[str], list[str], int, int]] = [
        ("market", "Market", MarketAgent, MARKET_FOCUS_AREAS, ["market_research", "financial"], 20, 40_000),
        ("team", "Team", TeamAgent, TEAM_FOCUS_AREAS, ["corporate_legal", "hr"], 20, 40_000),
        ("product", "Product", ProductAgent, PRODUCT_FOCUS_AREAS, ["operational", "corporate_legal"], 20, 40_000),
        ("traction", "Traction", TractionAgent, TRACTION_FOCUS_AREAS, ["financial", "sales"], 7, 20_000),
        (
            "competitive",
            "Competitive",
            CompetitiveAgent,
            COMPETITIVE_FOCUS_AREAS,
            ["market_research", "sales"],
            20,
            40_000,
        ),
        ("gtm", "GTM", GTMAgent, GTM_FOCUS_AREAS, ["sales", "financial"], 20, 40_000),
        (
            "startup_financials",
            "Startup Financials",
            StartupFinancialsAgent,
            STARTUP_FINANCIALS_FOCUS_AREAS,
            ["financial", "corporate_legal"],
            7,
            20_000,
        ),
    ]

    for name, display, cls, areas, ref_cats, batch_size, batch_tokens in agents_to_register:
        agent_type = AgentType(name)
        AgentRegistry.register(
            AgentDescriptor(
                name=name,
                display_name=display,
                color=DEFAULT_AGENT_COLORS.get(name, "#666666"),
                focus_areas=tuple(areas),
                reference_categories=tuple(ref_cats),
                agent_class=cls,
                specialist_focus=SPECIALIST_FOCUS.get(agent_type, ""),
                citation_examples=build_citation_mandate(name),
                max_subjects_per_batch=batch_size,
                max_tokens_per_batch=batch_tokens,
                domain_robustness=cls.domain_robustness() if hasattr(cls, "domain_robustness") else "",
            )
        )
