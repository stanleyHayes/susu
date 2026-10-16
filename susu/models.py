"""Validated monetary values and immutable report records."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re


class SusuError(ValueError):
    """An operation violates a savings-group rule."""


def money(value: str | Decimal) -> Decimal:
    """Accept ordinary decimal strings or Decimal values, never binary floats."""
    if not isinstance(value, (str, Decimal)):
        raise SusuError("Money must be a decimal string or Decimal.")
    if isinstance(value, str) and not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", value):
        raise SusuError("Use a positive amount with at most two decimal places.")
    try:
        amount = Decimal(value)
        if not amount.is_finite() or amount <= 0 or amount.as_tuple().exponent < -2:
            raise SusuError("Amount must be finite, positive and have at most two decimal places.")
        # Bound amounts so sums remain exact in Decimal's standard context.
        if amount > Decimal("999999999999.99"):
            raise SusuError("Amount exceeds GHS 999999999999.99.")
        return amount.quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise SusuError("Invalid monetary amount.") from exc


@dataclass(frozen=True)
class Payout:
    week: int
    recipient: str
    amount: Decimal


@dataclass(frozen=True)
class MemberBalance:
    member: str
    paid: Decimal
    owed: Decimal


@dataclass(frozen=True)
class Report:
    current_week: int
    weekly_amount: Decimal
    balances: tuple[MemberBalance, ...]
    next_recipient: str | None
    payout_history: tuple[Payout, ...]


class IncompleteWeek(SusuError):
    def __init__(self, debtors: tuple[MemberBalance, ...]):
        self.debtors = debtors
        super().__init__("; ".join(f"{row.member} owes GHS {row.owed:.2f}" for row in debtors))
