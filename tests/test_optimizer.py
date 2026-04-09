import unittest
import tempfile
import os
from parser import parse_file
from guitar_model import Guitar
from optimizer import optimize_tact

class TestOptimizer(unittest.TestCase):
    def test_example(self):
        # Create temporary file with example content
        content = """D4 1/1 | B3 1/1
F4 1/4, F4 1/4, F4 1/4, E4 1/4 | B3 1/2, B3 1/2"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write(content)
            temp_path = f.name

        try:
            tacts = parse_file(temp_path)
            self.assertEqual(len(tacts), 2)
            guitar = Guitar()
            total_penalty = 0
            for minitacts in tacts:
                seq, pen = optimize_tact(guitar, minitacts)
                self.assertIsNotNone(seq)
                self.assertTrue(len(seq) > 0)
                total_penalty += pen
            # We just check that it runs and produces some penalty
            self.assertGreaterEqual(total_penalty, 0)
        finally:
            os.unlink(temp_path)

if __name__ == '__main__':
    unittest.main()

