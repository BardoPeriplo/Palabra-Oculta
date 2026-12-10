import unittest
from unittest.mock import patch
import lexico
import semantica as s
class LexicalTests(unittest.TestCase):
 def test_lemmas(self):
    self.assertEqual(lexico.parse_lemmas(['00000001-n\tspa:lemma\tbanco','00000002-n\tspa:lemma\tbanco','00000002-n\tspa:lemma\tasiento'])['banco'],{'00000001-n','00000002-n'})
 def test_separate_senses(self):
    with patch.object(lexico,'WORDS',{'banco':{'a','b'},'asiento':{'b'},'dinero':{'a'}}),patch.object(lexico,'STATUS',{'wordnet':'activo'}),patch.object(lexico,'GRAPH',{}),patch.object(lexico,'PARENTS',{}):
        lexico.relation.cache_clear()
        self.assertEqual(lexico.relation('asiento','banco')[0],98)
        self.assertEqual(lexico.relation('banco','dinero')[0],98)
        self.assertEqual(lexico.relation('asiento','dinero')[0],0)
        lexico.relation.cache_clear()
 def test_regressions(self):
    for a,b,raw,st,minimum in [('banco','sentar',.2248,0,95),('banco','silla',.4773,.006,95),('ventana','persiana',.4924,.168,95),('ventana','alfeizar',.4028,0,95),('ventana','corredera',.4701,.013,95),('ventana','vitral',.4847,.142,95),('perro','domestico',.3324,.064,95)]:
        v,_=s.evaluate(a,b,raw,.40,{},strength=st,context_mode=(False,False,False))
        self.assertGreaterEqual(v,minimum,(a,b,v))
    self.assertLessEqual(s.evaluate('pilas','silla',.99,.40,{},strength=.99,context_mode=(False,False,False))[0],28)
if __name__=='__main__':unittest.main()
