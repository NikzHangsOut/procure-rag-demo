"""Generic procurement review categories, adapted from the original project.

The original project referenced CUAD's public taxonomy. This showcase uses
newly worded review prompts and no copied CUAD contracts or annotations.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class ClauseCategory:
    name: str
    rationale: str

PROCUREMENT_CATEGORIES = [
    ClauseCategory("Cap On Liability", "Review the stated ceiling and any exceptions."),
    ClauseCategory("Uncapped Liability", "Review whether exposure is explicitly unlimited."),
    ClauseCategory("Termination For Convenience", "Review the conditions for ending an agreement without breach."),
    ClauseCategory("Renewal Term", "Review renewal periods and notice windows."),
    ClauseCategory("Non-Compete", "Review restrictions on competing activities."),
    ClauseCategory("Exclusivity", "Review obligations to use a sole counterparty."),
    ClauseCategory("Ip Ownership Assignment", "Review which party receives rights to created work."),
    ClauseCategory("Audit Rights", "Review inspection rights and their limits."),
    ClauseCategory("Most Favored Nation", "Review obligations to match more favorable terms."),
    ClauseCategory("Price Restrictions", "Review stated limits on price changes."),
    ClauseCategory("Change Of Control", "Review rights triggered by control changes."),
    ClauseCategory("Insurance", "Review coverage obligations and exceptions."),
    ClauseCategory("Liquidated Damages", "Review pre-agreed breach or delay remedies."),
    ClauseCategory("Governing Law", "Review the stated dispute framework or jurisdiction."),
]
CATEGORY_BY_NAME = {c.name: c for c in PROCUREMENT_CATEGORIES}
CATEGORY_NAMES = [c.name for c in PROCUREMENT_CATEGORIES]
