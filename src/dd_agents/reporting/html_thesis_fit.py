"""Thesis fit renderer — conditional VC fund-thesis analysis.

This section is ONLY rendered when ``config.fund_thesis`` is present.
Mirrors ``html_strategy.StrategyRenderer`` (the M&A buyer-lens renderer)
but surfaces the fund's investment thesis and the Thesis Fit Agent's
verdict instead of an acquisition thesis.
"""

from __future__ import annotations

from dd_agents.reporting.html_base import SectionRenderer

_VERDICT_COLORS: dict[str, str] = {
    "pass": "#28a745",
    "maybe": "#ffc107",
    "dig_deeper": "#0d6efd",
    "pass_conflicts_with_thesis": "#dc3545",
}

_QUALITY_COLORS: dict[str, str] = {
    "weak": "#dc3545",
    "developing": "#ffc107",
    "strong": "#28a745",
    "exceptional": "#0d6efd",
}


class ThesisFitRenderer(SectionRenderer):
    """Render the optional fund-thesis fit section."""

    def render(self) -> str:
        fund_thesis = self.data.fund_thesis
        if not fund_thesis:
            return ""

        parts: list[str] = [
            "<section class='report-section' id='sec-thesis-fit'>",
            "<h2>Fund Thesis Fit</h2>",
        ]

        # Investment thesis
        thesis = fund_thesis.get("thesis", "")
        if thesis:
            parts.append(
                f"<div class='metric-card'>"
                f"<div class='label'>Fund Investment Thesis</div>"
                f"<div style='text-align:left;padding:8px'>{self.escape(thesis)}</div>"
                f"</div>"
            )

        # Stage / check size / sector / geography
        for label, key in (
            ("Stage Focus", "stage_focus"),
            ("Sector Focus", "sector_focus"),
            ("Geography Focus", "geography_focus"),
        ):
            values = fund_thesis.get(key, [])
            if values:
                parts.append(f"<h3>{label}</h3><ul>")
                for v in values:
                    parts.append(f"<li>{self.escape(str(v))}</li>")
                parts.append("</ul>")

        check_size = fund_thesis.get("check_size_range", "")
        if check_size:
            parts.append(f"<div class='mb-8'>Check Size: <strong>{self.escape(check_size)}</strong></div>")

        # Key criteria
        criteria = fund_thesis.get("key_criteria", [])
        if criteria:
            parts.append("<h3>Key Criteria</h3><ul>")
            for c in criteria:
                parts.append(f"<li>{self.escape(str(c))}</li>")
            parts.append("</ul>")

        # Anti-thesis red flags
        anti_thesis = fund_thesis.get("anti_thesis", [])
        if anti_thesis:
            parts.append("<h3>Anti-Thesis (hard red flags)</h3><ul>")
            for a in anti_thesis:
                parts.append(f"<li>{self.escape(str(a))}</li>")
            parts.append("</ul>")

        # Thesis Fit Agent output (if available)
        fit = self.data.thesis_fit
        if fit and isinstance(fit, dict):
            parts.append("<h3>AI-Enhanced Thesis Fit Analysis</h3>")

            verdict = str(fit.get("verdict", ""))
            if verdict:
                color = _VERDICT_COLORS.get(verdict, "#6c757d")
                parts.append(
                    f"<div class='metric-card'>"
                    f"<div class='value' style='color:{color}'>{self.escape(verdict.replace('_', ' ').upper())}</div>"
                    f"<div class='label'>Verdict</div>"
                    f"</div>"
                )

            quality = str(fit.get("company_quality", ""))
            fit_rating = str(fit.get("thesis_fit", ""))
            if quality or fit_rating:
                qcolor = _QUALITY_COLORS.get(quality, "#6c757d")
                parts.append(
                    "<div class='mb-8'>"
                    f"Company Quality: <strong style='color:{qcolor}'>{self.escape(quality)}</strong> "
                    f"&nbsp;|&nbsp; Thesis Fit: <strong>{self.escape(fit_rating)}</strong>"
                    "</div>"
                )

            summary = fit.get("summary", "")
            if summary:
                parts.append(f"<p>{self.escape(str(summary))}</p>")

            anti_matches = fit.get("anti_thesis_matches", [])
            if anti_matches:
                parts.append("<h4 style='color:#dc3545'>Anti-Thesis Matches</h4><ul>")
                for m in anti_matches:
                    parts.append(f"<li>{self.escape(str(m))}</li>")
                parts.append("</ul>")

            for label, key in (
                ("Key Strengths", "key_strengths"),
                ("Key Concerns", "key_concerns"),
                ("Recommendations", "recommendations"),
            ):
                items = fit.get(key, [])
                if items:
                    parts.append(f"<h4>{label}</h4><ul>")
                    for item in items:
                        parts.append(f"<li>{self.escape(str(item))}</li>")
                    parts.append("</ul>")

            criteria_alignment = fit.get("criteria_alignment", [])
            if criteria_alignment:
                parts.append("<h4>Criteria Alignment</h4><table class='report-table'>")
                parts.append("<tr><th>Criterion</th><th>Match</th><th>Findings</th><th>Assessment</th></tr>")
                for row in criteria_alignment:
                    if not isinstance(row, dict):
                        continue
                    parts.append(
                        "<tr>"
                        f"<td>{self.escape(str(row.get('criterion', '')))}</td>"
                        f"<td>{self.escape(str(row.get('match', '')))}</td>"
                        f"<td>{self.escape(str(row.get('finding_count', 0)))}</td>"
                        f"<td>{self.escape(str(row.get('assessment', '')))}</td>"
                        "</tr>"
                    )
                parts.append("</table>")

        parts.append("</section>")
        return "\n".join(parts)
