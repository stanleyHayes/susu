from decimal import Decimal
import unittest
from susu.models import IncompleteWeek, SusuError
from susu.service import SusuService


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = SusuService('50.00')

    def members(self):
        for member in ('Ama', 'Kofi', 'Esi'):
            self.service.add_member(member)

    def test_valid_decimal_amount(self):
        self.assertEqual(SusuService(Decimal('0.10')).get_report().weekly_amount, Decimal('0.10'))

    def test_invalid_amounts(self):
        for amount in ('0', '-1', '1.001', 'x', 'NaN', 'Infinity', '', ' 50', '1e2', '1.', 0.1,
                       Decimal('NaN'), Decimal('Infinity'), Decimal('1.000'), '1000000000000'):
            with self.subTest(amount=amount), self.assertRaises(SusuError):
                SusuService(amount)

    def test_join_order_and_duplicate(self):
        self.members()
        self.assertEqual([r.member for r in self.service.get_report().balances], ['Ama', 'Kofi', 'Esi'])
        with self.assertRaises(SusuError):
            self.service.add_member(' Ama ')

    def test_blank_member(self):
        for member in ('', '  ', None):
            with self.assertRaises(SusuError):
                self.service.add_member(member)

    def test_unknown_member(self):
        self.members()
        with self.assertRaises(SusuError):
            self.service.record_payment('Unknown', '10')

    def test_partial_payments_are_exact(self):
        s = SusuService('0.30')
        s.add_member('Ama')
        s.record_payment('Ama', '0.10')
        row = s.record_payment('Ama', '0.20')
        self.assertEqual(row.paid, Decimal('0.30'))
        self.assertEqual(row.owed, Decimal('0.00'))

    def test_invalid_payments_do_not_mutate(self):
        self.members()
        before = self.service.get_report()
        for amount in ('0', '-1', '51', '1.001', 'bad', 'NaN', 1.5):
            with self.subTest(amount=amount), self.assertRaises(SusuError):
                self.service.record_payment('Ama', amount)
            self.assertEqual(self.service.get_report(), before)
        self.service.add_member('Yaw')  # rejected payments do not lock membership

    def test_cumulative_overpayment(self):
        self.members()
        self.service.record_payment('Ama', '30')
        before = self.service.get_report()
        with self.assertRaises(SusuError):
            self.service.record_payment('Ama', '21')
        self.assertEqual(before, self.service.get_report())

    def test_failed_close_reports_all_debtors_and_is_atomic(self):
        self.members()
        self.service.record_payment('Ama', '30')
        before = self.service.get_report()
        with self.assertRaises(IncompleteWeek) as caught:
            self.service.close_week()
        self.assertEqual([r.owed for r in caught.exception.debtors], [Decimal('20'), Decimal('50'), Decimal('50')])
        self.assertEqual(before, self.service.get_report())

    def test_worked_acceptance_scenario(self):
        self.members()
        for member, amount in (('Ama', '50'), ('Kofi', '50'), ('Esi', '30')):
            self.service.record_payment(member, amount)
        with self.assertRaisesRegex(IncompleteWeek, 'Esi owes GHS 20.00'):
            self.service.close_week()
        self.service.record_payment('Esi', '20')
        payout = self.service.close_week()
        self.assertEqual((payout.week, payout.recipient, payout.amount), (1, 'Ama', Decimal('150.00')))
        report = self.service.get_report()
        self.assertEqual((report.current_week, report.next_recipient), (2, 'Kofi'))
        self.assertTrue(all(r.paid == 0 and r.owed == 50 for r in report.balances))
        with self.assertRaises(IncompleteWeek):
            self.service.close_week()
        self.assertEqual(report, self.service.get_report())

    def test_rotation_wraps_and_history_is_chronological(self):
        self.members()
        for expected in ('Ama', 'Kofi', 'Esi', 'Ama'):
            for member in ('Ama', 'Kofi', 'Esi'):
                self.service.record_payment(member, '50')
            self.assertEqual(self.service.close_week().recipient, expected)
        self.assertEqual([p.week for p in self.service.get_report().payout_history], [1, 2, 3, 4])

    def test_membership_locks_on_first_payment(self):
        self.members()
        self.service.record_payment('Ama', '1')
        with self.assertRaises(SusuError):
            self.service.add_member('Yaw')

    def test_empty_group(self):
        self.assertIsNone(self.service.get_report().next_recipient)
        with self.assertRaises(SusuError):
            self.service.close_week()
        with self.assertRaises(SusuError):
            self.service.record_payment('Ama', '1')

    def test_report_is_immutable_snapshot(self):
        self.members()
        before = self.service.get_report()
        self.service.record_payment('Ama', '10')
        self.assertEqual(before.balances[0].paid, 0)


if __name__ == '__main__':
    unittest.main()
