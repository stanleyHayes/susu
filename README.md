# Susu

A command-line application for one rotating savings group. Every member owes the
same weekly contribution in GHS. Once everyone has paid, the entire pot goes to
the next member in joining order. Partial payments are supported.

## Requirements and setup

Python 3.11 or later. No third-party dependencies, environment variables, database,
or installation steps are required.

```sh
git clone https://github.com/stanleyHayes/susu.git
cd susu
python3 -m susu.cli
```

Run the automated service and CLI tests from the repository root:

```sh
python3 -m unittest discover -s tests -v
```

## Using the menu

Enter the weekly amount first, then choose: `1` add member, `2` record payment,
`3` close week, `4` show report, or `5` exit. Payments always apply to the current
week. Errors explain the problem and return to the menu. EOF or Ctrl+C exits.

## Worked example

Start with `50.00`, choose Add member three times, entering Ama, Kofi and Esi.
Choose Record payment for each payment below. The relevant output is:

```text
Ama: paid GHS 50.00, owes GHS 0.00
Kofi: paid GHS 50.00, owes GHS 0.00
Esi: paid GHS 30.00, owes GHS 20.00
```

Choose Close week:

```text
Error: Esi owes GHS 20.00
```

The week and contributions remain unchanged. Record Esi's remaining `20.00`, then
choose Close week again:

```text
Esi: paid GHS 50.00, owes GHS 0.00
Week 1: Ama received GHS 150.00
Current week: 2
```

Choose Show report:

```text
Week 2 | Weekly contribution: GHS 50.00
Ama: paid GHS 0.00, owes GHS 50.00 [OUTSTANDING]
Kofi: paid GHS 0.00, owes GHS 50.00 [OUTSTANDING]
Esi: paid GHS 0.00, owes GHS 50.00 [OUTSTANDING]
Next recipient: Kofi
Payout history:
Week 1: Ama received GHS 150.00
```

The automated CLI acceptance test runs this exact sequence through the real entry
point. The service tests also verify a full rotation and wrap to Ama.

## Structure

```text
susu/
  __init__.py
  models.py       # Money validation, immutable records and domain errors
  service.py      # Membership, contributions, closing and report snapshots
  cli.py          # Interactive input/output and report formatting
tests/
  test_service.py
  test_cli.py
README.md
NOTES.md
```

## Assumptions and limitations

One in-memory group per process. Exiting loses all data. Membership locks on the
first accepted payment, and member IDs are case-sensitive after trimming outer
whitespace. Contributions and payments must be positive with at most two decimal
places; displayed amounts always have exactly two places. Each input amount is
capped at GHS 999999999999.99. Rotation repeats indefinitely. There is no
backdating, editing of closed weeks, authentication, real money transfer, or web
interface. Payouts are accounting records. See NOTES.md for design trade-offs and
future work.
