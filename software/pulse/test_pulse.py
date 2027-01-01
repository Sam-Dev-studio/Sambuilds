import unittest

import pulse


class PulseTests(unittest.TestCase):
    def test_collect_returns_pulse(self):
        p = pulse.collect()
        self.assertIsInstance(p, pulse.Pulse)
        self.assertTrue(p.hostname)
        self.assertTrue(p.system)

    def test_render_non_empty(self):
        text = pulse.render(pulse.collect())
        self.assertIn("host", text)
        self.assertIn("system", text)

    def test_main_once(self):
        self.assertEqual(pulse.main([]), 0)


if __name__ == "__main__":
    unittest.main()
