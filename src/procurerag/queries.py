"""Category-specific retrieval queries (lexical expansions for BM25/dense)."""

from __future__ import annotations

QUERY_EXPANSIONS: dict[str, str] = {
    "Cap On Liability": (
        "cap on liability limitation of liability aggregate liability shall not exceed "
        "maximum liability liability cap"
    ),
    "Uncapped Liability": (
        "uncapped liability unlimited liability no limitation of liability "
        "liability shall not be limited"
    ),
    "Termination For Convenience": (
        "termination for convenience terminate without cause terminate for any reason "
        "may terminate upon notice"
    ),
    "Renewal Term": (
        "renewal term automatic renewal auto-renew renew for successive "
        "shall automatically renew"
    ),
    "Non-Compete": (
        "non-compete noncompete covenant not to compete shall not compete "
        "competitive restriction"
    ),
    "Exclusivity": (
        "exclusivity exclusive exclusive dealing sole supplier exclusive rights"
    ),
    "Ip Ownership Assignment": (
        "intellectual property assignment work product assigns all right title interest "
        "IP ownership owned by"
    ),
    "Audit Rights": (
        "audit rights audit books and records inspect records right to audit"
    ),
    "Most Favored Nation": (
        "most favored nation most favoured nation MFN no less favorable pricing"
    ),
    "Price Restrictions": (
        "price restrictions price increase price decrease pricing floor ceiling"
    ),
    "Change Of Control": (
        "change of control change-of-control assignment upon merger acquisition consent"
    ),
    "Insurance": (
        "insurance maintain insurance liability insurance additional insured coverage"
    ),
    "Liquidated Damages": (
        "liquidated damages predetermined damages penalty for delay service credits"
    ),
    "Governing Law": (
        "governing law governed by laws of jurisdiction without regard to conflict"
    ),
}


def retrieval_query(category: str) -> str:
    return QUERY_EXPANSIONS.get(category, f"{category} clause contract")
