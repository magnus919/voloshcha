import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'data'))
from review_context import age_days,age_compatible,locality_match
class AgeTests(unittest.TestCase):
 def test_units(self):
  self.assertAlmostEqual(age_days('11 Mensis')[0],334.8,places=1)
  self.assertEqual(age_days('6 dies')[0],6)
  self.assertEqual(age_days('Septim 2')[0],14)
  self.assertAlmostEqual(age_days('1/2')[0],182.62,places=2)
  self.assertAlmostEqual(age_days('3 1/2')[0],1278.35,places=2)
  self.assertIsNone(age_days('00'))
  self.assertTrue(age_days('1 [?]')[2])
 def test_precision_and_scope(self):
  self.assertTrue(age_compatible('1790-04-16','1790-11-16','1/2')['compatible'])
  self.assertTrue(age_compatible('1790-02','1790-02-11','6 dies')['compatible'])
  self.assertFalse(age_compatible('1790-01-01','1795-01-01','6 dies')['compatible'])
  self.assertEqual(locality_match('Mainych','Voloshcha'),'conflicting_localities')
  self.assertEqual(locality_match(None,'Voloshcha'),'locality_unresolved')
if __name__=='__main__':unittest.main()
