"""Thesis Fit Agent -- VC fund-thesis screening analysis.

Single-pass LLM agent that synthesises merged pitch-deck findings through a
specific fund's investment-thesis lens. Produces a structured verdict
consumed by reporting.

This agent mirrors ``AcquirerIntelligenceAgent`` (the M&A buyer-lens
synthesis agent) exactly, but keys off ``fund_thesis`` in the deal config
instead of ``buyer_strategy``, and separates "company quality" from
"thesis fit" as two independent scores rather than one deal-impact rating.

This agent is fundamentally different from the 7 VC specialist agents:
- Specialists analyse raw pitch decks (multi-turn, file-reading, 100+ turns).
- Thesis Fit analyses pre-merged findings (single-pass, read-only, ~15 turns).

Only runs when ``fund_thesis`` is present in deal config.
"""

from __future__ import annotations

import logging
from typing import Any

from pydantic import BaseModel, Field  # noqa: TC001 — runtime use for output schema

from dd_agents.agents.base import READONLY_TOOLS, BaseAgentRunner

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Pydantic output schema
# ---------------------------------------------------------------------------


class _CriterionAssessment(BaseModel):  # noqa: TC001 — runtime use
    """Fit assessment for a single fund thesis criterion."""

    criterion: str = Field(default="", description="Fund thesis criterion being assessed")
    finding_count: int = Field(default=0, description="Number of findings relevant to this criterion")
    assessment: str = Field(default="", description="Fit assessment narrative for this criterion")
    match: str = Field(default="unverified", description="match | mismatch | partial | unverified")


class ThesisFitOutput(BaseModel):
    """Validated output from the thesis fit agent.

    Fields with defaults allow partial LLM output to be captured
    gracefully — missing fields get safe zero-values.
    """

    summary: str = Field(default="", description="Overall assessment of how the company maps to the fund's thesis")
    company_quality: str = Field(
        default="unrated", description="Independent quality rating: weak | developing | strong | exceptional"
    )
    thesis_fit: str = Field(
        default="unrated", description="Fit-to-THIS-fund rating: no_fit | weak_fit | fit | strong_fit"
    )
    verdict: str = Field(
        default="dig_deeper",
        description="pass | dig_deeper | maybe | pass_conflicts_with_thesis",
    )
    criteria_alignment: list[_CriterionAssessment] = Field(
        default_factory=list, description="Per-criterion fit assessments"
    )
    anti_thesis_matches: list[str] = Field(
        default_factory=list, description="Specific anti_thesis red flags this deck matched, if any"
    )
    key_strengths: list[str] = Field(default_factory=list, description="Key strength strings")
    key_concerns: list[str] = Field(default_factory=list, description="Key concern strings")
    recommendations: list[str] = Field(default_factory=list, description="Actionable next steps for the deal team")


# ---------------------------------------------------------------------------
# Read-only tools -- this agent should never modify pipeline outputs
# ---------------------------------------------------------------------------

# Shared read-only tool set (audit §2.3) — single source of truth in base.py.
THESIS_FIT_TOOLS: list[str] = list(READONLY_TOOLS)


class ThesisFitAgent(BaseAgentRunner):
    """Analyse merged findings through a fund's investment-thesis lens.

    This is a synthesis agent — it reads pre-existing merged findings and
    produces a fund-specific fit verdict. It does NOT read raw pitch decks
    or produce per-subject findings.

    Output schema::

        {
            "summary": "This is a strong team with...",
            "company_quality": "strong",
            "thesis_fit": "strong_fit",
            "verdict": "pass" | "dig_deeper" | "maybe" | "pass_conflicts_with_thesis",
            "criteria_alignment": [
                {
                    "criterion": "founder-market fit",
                    "finding_count": 2,
                    "assessment": "Evidenced, specific domain background",
                    "match": "match"
                }
            ],
            "anti_thesis_matches": ["single-founder with no technical co-founder"],
            "key_strengths": [...],
            "key_concerns": [...],
            "recommendations": ["Proceed to partner meeting", ...]
        }
    """

    # Synthesis agent — reads all merged findings via Read/Glob/Grep tools
    # then produces a fund-lens JSON verdict.
    max_turns: int = 75
    max_budget_usd: float = 3.0
    timeout_seconds: int = 300

    def get_agent_name(self) -> str:
        return "thesis_fit"

    def get_system_prompt(self) -> str:
        from dd_agents.agents.prompts.loader import load_named_prompt

        return load_named_prompt("synthesis", "thesis_fit")

    def get_tools(self) -> list[str]:
        return list(READONLY_TOOLS)

    def build_prompt(self, state: dict[str, Any]) -> str:
        """Build thesis-fit prompt from fund thesis + merged findings summary."""
        fund_thesis = state.get("fund_thesis", {}) or {}
        findings_summary = state.get("merged_findings_summary", {}) or {}
        merged_dir = state.get("merged_findings_dir", "")

        sections: list[str] = []

        sections.append(
            "# THESIS FIT ANALYSIS\n\n"
            "Analyse the merged pitch-deck screening findings through the fund's "
            "investment thesis. Produce a structured assessment separating company "
            "quality from thesis fit, and a partner-ready verdict.\n"
        )

        # Fund thesis context
        sections.append("## FUND THESIS\n")
        if fund_thesis.get("thesis"):
            sections.append(f"Investment Thesis: {fund_thesis['thesis']}")
        if fund_thesis.get("stage_focus"):
            sections.append(f"Stage Focus: {', '.join(fund_thesis['stage_focus'])}")
        if fund_thesis.get("check_size_range"):
            sections.append(f"Check Size Range: {fund_thesis['check_size_range']}")
        if fund_thesis.get("sector_focus"):
            sections.append(f"Sector Focus: {', '.join(fund_thesis['sector_focus'])}")
        if fund_thesis.get("geography_focus"):
            sections.append(f"Geography Focus: {', '.join(fund_thesis['geography_focus'])}")
        if fund_thesis.get("ownership_target"):
            sections.append(f"Ownership Target: {fund_thesis['ownership_target']}")
        if fund_thesis.get("key_criteria"):
            sections.append(f"Key Criteria: {', '.join(fund_thesis['key_criteria'])}")
        if fund_thesis.get("anti_thesis"):
            sections.append(
                "Anti-Thesis (hard red flags — a match here should drive the verdict "
                f"toward pass_conflicts_with_thesis): {', '.join(fund_thesis['anti_thesis'])}"
            )
        if fund_thesis.get("risk_tolerance"):
            sections.append(f"Risk Tolerance: {fund_thesis['risk_tolerance']}")

        # Findings summary
        sections.append("\n## FINDINGS SUMMARY\n")
        if findings_summary:
            for key, value in findings_summary.items():
                sections.append(f"- {key}: {value}")
        else:
            sections.append("No findings summary available.")

        # Merged findings location
        if merged_dir:
            sections.append(f"\n## MERGED FINDINGS\n\nRead merged findings from: {merged_dir}")

        # Output format
        sections.append(
            "\n## OUTPUT FORMAT\n\n"
            "Return a single JSON object with the following structure:\n"
            "```json\n"
            "{\n"
            '  "summary": "Overall assessment of company vs. fund thesis",\n'
            '  "company_quality": "weak | developing | strong | exceptional",\n'
            '  "thesis_fit": "no_fit | weak_fit | fit | strong_fit",\n'
            '  "verdict": "pass | dig_deeper | maybe | pass_conflicts_with_thesis",\n'
            '  "criteria_alignment": [\n'
            "    {\n"
            '      "criterion": "criterion name",\n'
            '      "finding_count": 0,\n'
            '      "assessment": "Fit narrative",\n'
            '      "match": "match | mismatch | partial | unverified"\n'
            "    }\n"
            "  ],\n"
            '  "anti_thesis_matches": ["Red flag pattern matched, if any"],\n'
            '  "key_strengths": ["Strength 1", ...],\n'
            '  "key_concerns": ["Concern 1", ...],\n'
            '  "recommendations": ["Actionable next step 1", ...]\n'
            "}\n"
            "```\n"
            "Output ONLY the JSON object. No explanatory text."
        )

        return "\n".join(sections)
