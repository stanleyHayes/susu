import subprocess
import sys
import unittest


class CLITests(unittest.TestCase):
    def run_cli(self, lines):
        return subprocess.run([sys.executable, '-m', 'susu.cli'], input='\n'.join(lines) + '\n',
                              text=True, capture_output=True, check=True).stdout

    def test_acceptance_session(self):
        output = self.run_cli(['50', '1', 'Ama', '1', 'Kofi', '1', 'Esi',
                               '2', 'Ama', '50', '2', 'Kofi', '50', '2', 'Esi', '30',
                               '3', '2', 'Esi', '20', '3', '4', '5'])
        for expected in ('Esi owes GHS 20.00', 'Ama received GHS 150.00',
                         'Week 2 |', 'Next recipient: Kofi', 'Ama: paid GHS 0.00'):
            self.assertIn(expected, output)

    def test_errors_and_eof(self):
        output = self.run_cli(['bad', '50', '9', '3', '1', 'Ama', '2', 'Ama', 'bad', '4'])
        self.assertIn('Error:', output)
        self.assertIn('Choose a number from 1 to 5.', output)
        self.assertIn('Goodbye.', output)


if __name__ == '__main__':
    unittest.main()
