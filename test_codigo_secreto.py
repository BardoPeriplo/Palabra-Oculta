import unittest
from codigo_secreto import start,action,view,other
class CodigoTests(unittest.TestCase):
 def setUp(self):
  self.r={'players':{str(i):{'name':str(i),'points':0} for i in range(6)}}
  words='gato perro ratón coche barco avión luna sol nube montaña río bosque silla mesa vaso carta llave puerta tren reloj papel libro sal pan queso'.split()
  start(self.r,words);self.c=self.r['cs']
  self.team=self.c['turn'];self.chief=self.c['chiefs'][self.team]
  self.agent=next(p for p,t in self.c['teams'].items() if t==self.team and p!=self.chief)
 def clue(self):
  action(self.r,self.chief,{'op':'csClue','clue':'aventura','number':2,'serial':self.c['serial']})
 def guess(self,i):
  action(self.r,self.agent,{'op':'csGuess','index':i,'serial':self.c['serial']})
 def test_secret(self):
  self.assertEqual(sum(m==self.team for m in self.c['marks']),9)
  self.assertEqual(sum(m=='assassin' for m in self.c['marks']),1)
  self.assertTrue(all(x['color'] is None for x in view(self.r,self.agent)['cards']))
  self.assertTrue(all(x['color'] for x in view(self.r,self.chief)['cards']))
  self.assertTrue(all(x['color'] is None for x in view(self.r,'host')['cards']))
 def test_wrong_team(self):
  self.clue();old=self.c['turn'];self.guess(self.c['marks'].index(other(old)))
  self.assertEqual(self.c['turn'],other(old))
 def test_assassin(self):
  self.clue();self.guess(self.c['marks'].index('assassin'))
  self.assertEqual(self.c['winner'],other(self.team));self.assertEqual(self.r['stage'],'finish')
  self.assertEqual(sum(p['points'] for p in self.r['players'].values()),9)
 def test_no_guess_by_chief(self):
  self.clue()
  with self.assertRaises(ValueError):action(self.r,self.chief,{'op':'csGuess','index':0,'serial':self.c['serial']})
 def test_guesses(self):
  self.clue()
  choices=[i for i,m in enumerate(self.c['marks']) if m==self.team]
  for i in choices[:3]:self.guess(i)
  self.assertEqual(self.c['turn'],other(self.team))
 def test_clue_word(self):
  with self.assertRaises(ValueError):action(self.r,self.chief,{'op':'csClue','clue':self.c['words'][0],'number':1,'serial':self.c['serial']})
if __name__=='__main__':unittest.main()
