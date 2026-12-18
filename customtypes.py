from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    return float(value)


@dataclass(frozen=True)
class HealthEquityAccountSummary:
    # Account & balance totals
    hsa_total: float | None = None
    msa_total: float | None = None
    archer_msa_total: float | None = None
    hsa_cash_balance: float | None = None
    available_to_spend: float | None = None
    balance_available_to_spend: float | None = None
    pending_transactions: float | None = None

    # Balance booster / advance fields
    balance_booster: float | None = None
    balance_booster_used_not_repaid: float | None = None
    balance_booster_used_early: float | None = None
    balance_booster_repaid: float | None = None

    # Contributions & distributions
    contributions_ytd: float | None = None
    distributions_ytd: float | None = None
    early_contributions: float | None = None
    received_contributions: float | None = None

    # IRS contribution limits
    past_year_irs_single_limit: float | None = None
    past_year_irs_family_limit: float | None = None
    current_year_irs_single_limit: float | None = None
    current_year_irs_family_limit: float | None = None
    next_year_irs_single_limit: float | None = None
    next_year_irs_family_limit: float | None = None

    # Status flags & metadata
    has_hsa: bool = False
    page_title: str | None = None
    frozen_account: bool = False
    pending_closure: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HealthEquityAccountSummary:
        if not isinstance(data, dict):
            raise TypeError(f"Expected dict, got {type(data).__name__}")

        return cls(
            hsa_total=_to_float(data.get("hsaTotal")),
            msa_total=_to_float(data.get("msaTotal")),
            archer_msa_total=_to_float(data.get("archerMsaTotal")),
            hsa_cash_balance=_to_float(data.get("hsaCashBalance")),
            available_to_spend=_to_float(data.get("availableToSpend")),
            balance_available_to_spend=_to_float(data.get("balanceAvailabletoSpend")),
            pending_transactions=_to_float(data.get("pendingTransactions")),
            balance_booster=_to_float(data.get("balanceBooster")),
            balance_booster_used_not_repaid=_to_float(data.get("balanceBoosterUsedNotRepaid")),
            balance_booster_used_early=_to_float(data.get("balanceBoosterUsedEarly")),
            balance_booster_repaid=_to_float(data.get("balanceBoosterRepaid")),
            contributions_ytd=_to_float(data.get("contributionsYTD")),
            distributions_ytd=_to_float(data.get("distributionsYTD")),
            early_contributions=_to_float(data.get("earlyContributions")),
            received_contributions=_to_float(data.get("receivedContributions")),
            past_year_irs_single_limit=_to_float(data.get("pastYearIrsSingleLimit")),
            past_year_irs_family_limit=_to_float(data.get("pastYearIrsFamilyLimit")),
            current_year_irs_single_limit=_to_float(data.get("currentYearIrsSingleLimit")),
            current_year_irs_family_limit=_to_float(data.get("currentYearIrsFamilyLimit")),
            next_year_irs_single_limit=_to_float(data.get("nextYearIrsSingleLimit")),
            next_year_irs_family_limit=_to_float(data.get("nextYearIrsFamilyLimit")),
            has_hsa=bool(data.get("hasHSA", False)),
            page_title=data.get("pageTitle"),
            frozen_account=bool(data.get("frozenAccount", False)),
            pending_closure=bool(data.get("pendingClosure", False)),
        )

    @property
    def current_year_single_remaining(self) -> float | None:
        if self.current_year_irs_single_limit is None or self.contributions_ytd is None:
            return None
        return max(0.0, self.current_year_irs_single_limit - self.contributions_ytd)

    @property
    def current_year_family_remaining(self) -> float | None:
        if self.current_year_irs_family_limit is None or self.contributions_ytd is None:
            return None
        return max(0.0, self.current_year_irs_family_limit - self.contributions_ytd)