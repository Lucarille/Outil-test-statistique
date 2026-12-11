"""banc : applique les tests, rend le verdict global et mène les campagnes."""

from random_tester.banc.blocs import analyser_par_blocs
from random_tester.banc.decision import appliquer_tests, verdict_global

__all__ = ["analyser_par_blocs", "appliquer_tests", "verdict_global"]
