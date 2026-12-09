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
        self.assertEqual(m.evaluate('xenotermia','hiperfractal',.1,.52,{})[1],'modelo semántico calibrado')
    def test_difficulty(self):
        self.assertLess(m.evaluate('banco','dinero',.1,.65,{})[0],95)
    def test_bad_pilas_even_with_high_cosine(self):
        for word,cap in [('silla',28),('techo',28),('suelo',40),('agua',70)]:
            self.assertLessEqual(m.evaluate('pilas',word,.99,.52,{},strength=.99)[0],cap)
    def test_good_pilas(self):
        for word in ('batería','montón','energía','voltaje'):
            self.assertGreaterEqual(m.evaluate('pilas',word,.2,.52,{},strength=.1)[0],95)
    def test_background(self):
        self.assertLess(m.calibracion.score(m.calibracion.evidence(.95,.15,.90,.92),.52),60)
        self.assertGreaterEqual(m.calibracion.score(m.calibracion.evidence(.90,.80,.30,.40),.52),95)
    def test_unknown_cap(self):
        self.assertLessEqual(m.evaluate('xenotermia','hiperfractal',.99,.52,{},strength=.99)[0],97)
    def test_uncalibrated(self):
        self.assertLess(m.evaluate('xenotermia','hiperfractal',.99,.52,{})[0],95)
if __name__=='__main__':unittest.main()
