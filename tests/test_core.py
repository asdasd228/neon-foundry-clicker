import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import Game

class TestGame(unittest.TestCase):
    def test_click(self):
        game=Game()
        self.assertEqual(game.click(),1)
        self.assertEqual(game.energy,1)
        self.assertIn('first_click',game.achievements)

    def test_purchase(self):
        game=Game(energy=100)
        self.assertTrue(game.buy('cursor'))
        self.assertEqual(game.levels['cursor'],1)
        self.assertGreater(game.cps,0)
        self.assertFalse(game.buy('nope'))

    def test_passive_gain(self):
        game=Game(energy=100)
        game.buy('cursor')
        before=game.energy
        game.tick(1)
        self.assertGreater(game.energy,before)

    def test_prestige(self):
        game=Game(energy=100000,lifetime_energy=100000)
        self.assertEqual(game.prestige_gain,1)
        self.assertTrue(game.prestige())
        self.assertEqual(game.shards,1)
        self.assertEqual(game.energy,0)
        self.assertAlmostEqual(game.multiplier,1.1)

    def test_save_roundtrip(self):
        game=Game()
        game.click()
        self.assertEqual(Game.from_dict(game.to_dict()).to_dict(),game.to_dict())

if __name__=='__main__':unittest.main()
