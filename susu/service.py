"""Savings rules; no input/output or external dependencies."""
from decimal import Decimal
from .models import IncompleteWeek, MemberBalance, Payout, Report, SusuError, money

ZERO = Decimal("0.00")


class SusuService:
    def __init__(self, weekly_amount: str | Decimal):
        self._weekly_amount = money(weekly_amount)
        self._members: list[str] = []
        self._current_week = 1
        self._payments: dict[int, dict[str, Decimal]] = {1: {}}
        self._history: list[Payout] = []
        self._membership_locked = False

    def add_member(self, member: str) -> None:
        if self._membership_locked:
            raise SusuError("Membership is locked after the first payment.")
        if not isinstance(member, str) or not member.strip():
            raise SusuError("Member ID must not be blank.")
        member = member.strip()
        if member in self._members:
            raise SusuError("Member already exists.")
        self._members.append(member)

    def record_payment(self, member: str, amount: str | Decimal) -> MemberBalance:
        if not self._members:
            raise SusuError("Add at least one member first.")
        if member not in self._members:
            raise SusuError("Unknown member.")
        payment = money(amount)
        payments = self._payments[self._current_week]
        paid = payments.get(member, ZERO) + payment
        if paid > self._weekly_amount:
            raise SusuError("Payment exceeds the outstanding balance.")
        payments[member] = paid
        self._membership_locked = True
        return MemberBalance(member, paid, self._weekly_amount - paid)

    def get_report(self) -> Report:
        payments = self._payments[self._current_week]
        balances = tuple(
            MemberBalance(member, payments.get(member, ZERO),
                          self._weekly_amount - payments.get(member, ZERO))
            for member in self._members
        )
        recipient = self._members[(self._current_week - 1) % len(self._members)] if self._members else None
        return Report(self._current_week, self._weekly_amount, balances, recipient, tuple(self._history))

    def close_week(self) -> Payout:
        if not self._members:
            raise SusuError("Add at least one member first.")
        report = self.get_report()
        debtors = tuple(row for row in report.balances if row.owed > ZERO)
        if debtors:
            raise IncompleteWeek(debtors)
        payout = Payout(self._current_week, report.next_recipient,
                        self._weekly_amount * len(self._members))
        self._history.append(payout)
        self._current_week += 1
        self._payments[self._current_week] = {}
        return payout
