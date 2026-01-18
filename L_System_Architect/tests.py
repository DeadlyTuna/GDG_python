import unittest
from main import LSystemArchitect

class TestLSystemLogic(unittest.TestCase):
    def test_basic_growth(self):
        # A -> AB
        axiom = "A"
        rules = {"A": "AB"}
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 0), "A")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 1), "AB")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 2), "ABB") # Wait. A->AB. Next: A->AB, B->B (implicit) -> AB B. Correct.

    def test_parallel_replacement(self):
        # A -> B, B -> A
        axiom = "A"
        rules = {"A": "B", "B": "A"}
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 1), "B")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 2), "A")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 3), "B")

    def test_complex_replacement(self):
        # A -> AB, B -> A
        axiom = "A"
        rules = {"A": "AB", "B": "A"}
        # n=0: A
        # n=1: AB
        # n=2: ABA
        # n=3: ABAAB
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 0), "A")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 1), "AB")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 2), "ABA")
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 3), "ABAAB")
        self.assertEqual(len(LSystemArchitect.derive_l_system(axiom, rules, 4)), 8) # ABAAB ABA

    def test_ignore_constants(self):
        # + and - should not change
        axiom = "A+A"
        rules = {"A": "B"}
        self.assertEqual(LSystemArchitect.derive_l_system(axiom, rules, 1), "B+B")

if __name__ == '__main__':
    unittest.main()
