import contextlib
import io
import random
import unittest

import numpy as np

from main import (
    NEVER_BETRAYS,
    TOT_PHASES,
    payoff_backstab,
    payoff_team,
    run_match,
    run_monte_carlo,
)


class SimulationTests(unittest.TestCase):
    def test_payoff_examples(self):
        self.assertAlmostEqual(payoff_team(0.5, 100), 0.534)
        self.assertAlmostEqual(payoff_backstab(0.5, TOT_PHASES), 1.0)
        self.assertEqual(payoff_team(1, 2), 0)
        self.assertEqual(payoff_backstab(0, TOT_PHASES), 0)

    def test_first_strictly_better_phase(self):
        phase, _, team, betrayal = run_match(rng=random.Random(7))
        expected = next(
            (i for i, (t, b) in enumerate(zip(team, betrayal), 1) if b > t),
            NEVER_BETRAYS,
        )
        self.assertEqual(phase, expected)
        self.assertEqual(len(team), TOT_PHASES)

    def test_never_betrays(self):
        phase, _, _, _ = run_match(rng=random.Random(1))
        self.assertEqual(phase, NEVER_BETRAYS)

    def test_reproducible_simulations(self):
        first = run_monte_carlo(20, seed=42)
        second = run_monte_carlo(20, seed=42)
        for a, b in zip(first, second):
            np.testing.assert_array_equal(a, b)
        self.assertEqual(first[0].shape, (20,))
        self.assertEqual(first[2].shape, (TOT_PHASES,))

    def test_verbose_match(self):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            run_match(print_stats=True, rng=random.Random(42))
        self.assertIn("First betrayal phase:", stream.getvalue())

    def test_invalid_simulation_count(self):
        with self.assertRaises(ValueError):
            run_monte_carlo(0)


if __name__ == "__main__":
    unittest.main()
