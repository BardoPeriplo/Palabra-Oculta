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
    def test_screenshot(self):
        for word,raw,strength,low,high in [('salta',.5500,.153,90,94),('verde',.5337,.146,80,89)]:
            v,_=m.evaluate('rana',word,raw,.52,{},strength=strength)
            self.assertTrue(low<=v<=high,(word,v))
        self.assertGreaterEqual(m.evaluate('ordenador','portatil',.7255,.52,{},strength=.596)[0],95)
        self.assertTrue(20<=m.evaluate('ordenador','luz',.3006,.52,{},strength=.038)[0]<70)
    def test_moderate_unknown_pairs(self):
        self.assertTrue(50<=m.calibracion.score(.153,.52,.55)<95)
        self.assertLess(m.calibracion.score(.04,.52,.30),25)
        self.assertLess(m.calibracion.score(.05,.52,.95),65)
    def test_action_and_adjective_forms(self):
        self.assertGreaterEqual(m.evaluate('pájaro','vuela',.4,.52,{},strength=.1)[0],90)
        self.assertGreaterEqual(m.evaluate('sol','brilla',.4,.52,{},strength=.1)[0],90)
        self.assertGreaterEqual(m.evaluate('nieve','blanca',.4,.52,{},strength=.1)[0],90)
    def test_not_qualifying_by_raw_only(self):
        self.assertLess(m.calibracion.score(.15,.52,.99),95)
    def test_numeric(self):
        for w in ('1492','0','-12','+3','3,14','3.14','0007'):
            self.assertTrue(m.valid_word(w),w)
        for w in ('1 2','3..14','1e9','a12','3,','<3',''):
            self.assertFalse(m.valid_word(w),w)
        self.assertTrue(m.same_word('003,140','3.14'))
        self.assertTrue(m.same_word('-0','0'))
        self.assertFalse(m.same_word('1492','1493'))
        for a,b in [('1492','Colón'),('365','año'),('pi','3,14'),('112','emergencias')]:
            self.assertGreaterEqual(m.evaluate(a,b,.1,.52,{},strength=0,context_mode=(False,False,False))[0],95)
        self.assertLessEqual(m.evaluate('1492','1493',.99,.52,{},strength=.99)[0],55)
        self.assertLessEqual(m.evaluate('libro','8372',.99,.52,{},strength=.99)[0],75)
        k,v=m.correction('libro','003.140',93)
        self.assertEqual(m.evaluate('libro','3,14',.1,.52,{k:v})[0],93)
    def test_reading_associations(self):
        for w in ('subrayar','quijote','principito'):
            self.assertGreaterEqual(m.evaluate('libro',w,.2,.52,{},strength=0,context_mode=(False,False,False))[0],95)
    def test_spelling(self):
        for word in ('rubio','RUBIO','champú','CHAMPU','laúd','Quijote','Vigo','Minecraft','1492','3,14','salta'):
            self.assertIsNone(m.spelling(word),word)
        for word,expected in [('tubio','rubio'),('cochje','coche'),('ñaud','laud'),('lúad','laud')]:
            self.assertEqual(m.spelling(word)['suggestions'][0],expected)
        self.assertIsNotNone(m.spelling('xzzqprrr'))
        self.assertLess(m.evaluate('pelo','tubio',.99,.40,{},strength=.99,unverified=True)[0],95)
        self.assertLess(m.evaluate('xzzqprrr','xzzqprrr',.99,.40,{},strength=.99,unverified=True)[0],95)
        self.assertGreaterEqual(m.evaluate('pelo','peinar',.1,.52,{},strength=0,context_mode=(False,False,False))[0],95)
        self.assertGreaterEqual(m.evaluate('música','corchea',.1,.52,{},strength=0,context_mode=(False,False,False))[0],95)
    def test_video_game_titles(self):
        for w in ('Minecraft','Fortnite','LoL','League of Legends','Baldur’s Gate 3','BG3','GTA V','GTA 5','Counter-Strike 2','Football Manager 27','FM27','Cyberpunk 2077','FIFA','Hades','Valheim'):
            self.assertTrue(m.valid_word(w),w)
            self.assertIsNone(m.spelling(w),w)
            self.assertGreaterEqual(m.evaluate('videojuego',w,.05,.52,{},strength=0,context_mode=(False,False,False))[0],95,w)
        self.assertTrue(m.same_word("Baldur's Gate 3",'BG3'))
        self.assertTrue(m.same_word('GTA V','GTA 5'))
        self.assertFalse(m.same_word('GTA V','GTA VI'))
        self.assertFalse(m.valid_word('esto es una frase libre'))
        self.assertFalse(m.valid_word('1 2'))
        self.assertLess(m.evaluate('pelo','tubio',.99,.40,{},strength=.99,unverified=True)[0],95)
        self.assertGreaterEqual(m.evaluate('videojuegos','Minecraft',.05,.52,{},strength=0,context_mode=(False,False,False))[0],95)
if __name__=='__main__':unittest.main()
