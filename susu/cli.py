"""Interactive menu. Run with python3 -m susu.cli."""
from .models import Report, SusuError
from .service import SusuService


import utils.transport
import utils.session
def format_report(report: Report) -> str:
    lines = [f"Week {report.current_week} | Weekly contribution: GHS {report.weekly_amount:.2f}"]
    for row in report.balances:
        status = "PAID" if row.owed == 0 else "OUTSTANDING"
        lines.append(f"{row.member}: paid GHS {row.paid:.2f}, owes GHS {row.owed:.2f} [{status}]")
    lines.append(f"Next recipient: {report.next_recipient or '(no members)'}")
    lines.append("Payout history:")
    lines.extend(f"Week {p.week}: {p.recipient} received GHS {p.amount:.2f}" for p in report.payout_history)
    if not report.payout_history:
        lines.append("(none)")
    return "\n".join(lines)


def run() -> None:
    print("Susu — rotating savings group (in memory)")
    while True:
        try:
            service = SusuService(input("Weekly contribution in GHS: "))
            break
        except SusuError as exc:
            print(f"Error: {exc}")
    while True:
        print("\n1. Add member\n2. Record payment\n3. Close week\n4. Show report\n5. Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                service.add_member(input("Member ID/name: "))
                print("Join order: " + ", ".join(row.member for row in service.get_report().balances))
            elif choice == "2":
                member = input("Member ID/name: ").strip()
                row = service.record_payment(member, input("Payment in GHS: "))
                print(f"{row.member}: paid GHS {row.paid:.2f}, owes GHS {row.owed:.2f}")
            elif choice == "3":
                payout = service.close_week()
                print(f"Week {payout.week}: {payout.recipient} received GHS {payout.amount:.2f}")
                print(f"Current week: {service.get_report().current_week}")
            elif choice == "4":
                print(format_report(service.get_report()))
            elif choice == "5":
                print("Goodbye. In-memory group discarded.")
                return
            else:
                print("Choose a number from 1 to 5.")
        except SusuError as exc:
            print(f"Error: {exc}")


def main() -> None:
    try:
        run()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye. In-memory group discarded.")


if __name__ == "__main__":
    main()
