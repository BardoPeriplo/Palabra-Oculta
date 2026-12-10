import unittest
from unittest.mock import patch
import contexto as c
import semantica as s
class ContextTests(unittest.TestCase):
 def test_window(self):
    rows=b'1\tPerro\tperro\tNOUN\n2\tdomestico\tdomestico\tADJ\n\n1\tPerros\tperro\tNOUN\n2\tdomesticos\tdomestico\tADJ\n\n'.splitlines()
    self.assertEqual(list(c.sentences(rows)),[['perro','domestico'],['perro','domestico']])
 def test_corpus(self):
    with patch.object(c,'CORPUS',{'n':10000,'freq':{'perro':30,'domestico':20},'pairs':{'domestico\tperro':12}}):
        self.assertGreater(c.corpus_signal('perro','domestico'),75)
        self.assertIsNone(c.corpus_signal('perro','techo'))
 def test_context_mix(self):
    with patch.object(c,'vector_signal',return_value=97):
        self.assertGreater(c.association({'perro'},{'gato'},40,.52,(True,False))[0],70)
        self.assertEqual(c.association({'perro'},{'gato'},40,.52,(False,False))[0],40)
 def test_generic_and_caps(self):
    self.assertLessEqual(s.evaluate('perro','animal',.7696,.52,{},strength=.695,context_mode=(False,False))[0],85)
    self.assertLessEqual(s.evaluate('pilas','silla',.99,.52,{},strength=.99,context_mode=(False,False))[0],28)
if __name__=='__main__':unittest.main()
