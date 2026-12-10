import unittest
from unittest.mock import patch
import expresiones as e
import lexico
import semantica as s
class ExpressionsTests(unittest.TestCase):
 def test_phrases(self):
    out=e.index_phrases(['llave de paso','animal de compañía','caja de cambios','coche y tren y avión'])
    self.assertEqual(out[e.pair('llave','paso')],96)
    self.assertEqual(out[e.pair('animal','compañía')],85)
    self.assertLess(out[e.pair('coche','tren')],95)
    self.assertNotIn(e.pair('llave','de'),out)
 def test_wordnet_parse(self):
    phrases=set()
    words=lexico.parse_lemmas(['00000001-n\tspa:lemma\tllave_de_paso','00000002-n\tspa:lemma\tllave'],phrases)
    self.assertEqual(phrases,{'llave de paso'})
    self.assertIn('llave',words)
 def test_regression(self):
    cases=[('ratón','queso',97),('ratón','trampa',95),('ratón','agujero',85),('llave','paso',95),('llave','puerta',96),('playa','sombrilla',96),('playa','socorrista',95),('playa','crema',88),('playa','bronceado',94)]
    for a,b,minimum in cases:
        score,_=s.evaluate(a,b,.25,.52,{},strength=0,context_mode=(False,False,False))
        self.assertGreaterEqual(score,minimum,(a,b,score))
    self.assertLessEqual(s.evaluate('pilas','silla',.99,.52,{},strength=.99,context_mode=(False,False,False))[0],28)
 def test_no_propagation(self):
    self.assertEqual(e.association({'queso'},{'ordenador'},.52,False)[0],0)
 def test_external_switch(self):
    with patch.object(e,'EXPRESSIONS',{e.pair('xenotermia','hiperfractal'):96}):
        self.assertEqual(e.association({'xenotermia'},{'hiperfractal'},.52,False)[0],0)
        self.assertEqual(e.association({'xenotermia'},{'hiperfractal'},.52,True)[0],96)
if __name__=='__main__':unittest.main()
