import unittest
import semantica as m
class HybridTests(unittest.TestCase):
    def test_antonym(self):
        self.assertGreaterEqual(m.evaluate('frío','caliente',.1,.52,{})[0],95)
    def test_polysemy(self):
        for clue in ['dinero','asiento','peces']:
            self.assertGreaterEqual(m.evaluate('banco',clue,.1,.52,{})[0],95)
    def test_no_transitive(self):
        self.assertLess(m.evaluate('dinero','asiento',.1,.52,{})[0],95)
    def test_correction(self):
        k,v=m.correction('frío','caliente',72)
        self.assertEqual(m.evaluate('caliente','frío',.9,.52,{k:v})[0],72)
    def test_forms(self):
        self.assertTrue(m.same_word('perro','perros'))
        self.assertTrue(m.obvious_derivative('perro','perrito'))
        self.assertNotEqual(m.norm('caña'),m.norm('cana'))
    def test_unknown(self):
        self.assertEqual(m.evaluate('xenotermia','hiperfractal',.1,.52,{})[1],'modelo semántico')
    def test_difficulty(self):
        self.assertLess(m.evaluate('banco','dinero',.1,.65,{})[0],95)
if __name__=='__main__':unittest.main()
