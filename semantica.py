"""Motor híbrido: relaciones directas curadas, sin dependencia externa."""
import unicodedata, re, math, json
from pathlib import Path
from decimal import Decimal
import calibracion
import contexto
import lexico
import expresiones
def norm(word):
    # Conservar ñ: no confundir caña y cana.
    s=unicodedata.normalize('NFD',' '.join(str(word).strip().lower().replace('’',"'").replace('‘',"'").split()))
    return unicodedata.normalize('NFC',''.join(c for c in s if c not in ('\u0301','\u0308','\u0300','\u0302')))
# Títulos y alias registrados: una única referencia cultural, aunque tenga espacios.
GAME_TITLES={}
for row in """Minecraft
Fortnite
League of Legends|LoL
Teamfight Tactics|TFT
Baldur's Gate|Baldurs Gate
Baldur's Gate 2|Baldurs Gate 2|BG2
Baldur's Gate 3|Baldurs Gate 3|BG3
Valheim
Counter-Strike|Counter Strike|CS
Counter-Strike 2|Counter Strike 2|CS2
Counter-Strike: Global Offensive|CSGO|CS:GO
Dota 2
Valorant
Overwatch
Overwatch 2
World of Warcraft|WoW
Warcraft
Warcraft III|Warcraft 3
StarCraft
StarCraft II|StarCraft 2
Diablo
Diablo II|Diablo 2
Diablo III|Diablo 3
Diablo IV|Diablo 4
Hearthstone
Grand Theft Auto|GTA
Grand Theft Auto V|GTA V|GTA 5
Grand Theft Auto VI|GTA VI|GTA 6
Grand Theft Auto: San Andreas|GTA San Andreas
Red Dead Redemption
Red Dead Redemption 2|RDR2
Cyberpunk 2077|Cyberpunk
The Witcher
The Witcher 3|Witcher 3
Elden Ring
Dark Souls
Dark Souls II|Dark Souls 2
Dark Souls III|Dark Souls 3
Sekiro
Bloodborne
Demon's Souls|Demons Souls
Hades
Hades II|Hades 2
Hollow Knight
Hollow Knight: Silksong|Silksong
Celeste
Cuphead
Dead Cells
Slay the Spire
Balatro
Vampire Survivors
The Binding of Isaac|Isaac
Enter the Gungeon
Risk of Rain 2
Rogue Legacy
Rogue Legacy 2
Spelunky
Spelunky 2
Terraria
Stardew Valley
Animal Crossing
Animal Crossing: New Horizons
The Sims|Sims
The Sims 4|Sims 4
SimCity
Cities: Skylines|Cities Skylines
Cities: Skylines II|Cities Skylines 2
Civilization
Civilization VI|Civilization 6
Civilization VII|Civilization 7
Age of Empires
Age of Empires II|Age of Empires 2
Age of Empires IV|Age of Empires 4
Total War
Crusader Kings III|Crusader Kings 3
Europa Universalis
Hearts of Iron IV|Hearts of Iron 4
Stellaris
Football Manager|FM
Football Manager 26|FM26
Football Manager 27|FM27
FIFA
EA Sports FC
EA Sports FC 26|FC26|FC 26
EA Sports FC 27|FC27|FC 27
PES|Pro Evolution Soccer
eFootball
Rocket League
NBA 2K
WWE 2K
Mario Kart
Mario Kart 8
Mario Kart World
Super Mario|Super Mario Bros
Super Mario Odyssey
Super Mario Galaxy
Super Mario 64
Super Smash Bros
The Legend of Zelda|Zelda
Breath of the Wild
Tears of the Kingdom
Pokémon|Pokemon
Pokémon Go|Pokemon Go
Pokémon Rojo|Pokemon Rojo
Sonic the Hedgehog|Sonic
Crash Bandicoot
Spyro
Donkey Kong
Kirby
Metroid
Luigi's Mansion|Luigis Mansion
Splatoon
Pikmin
Tetris
Pac-Man|Pacman
Space Invaders
Pong
Snake
Street Fighter
Street Fighter 6
Tekken
Tekken 8
Mortal Kombat
Dragon Ball FighterZ
Dragon Ball: Sparking! Zero|Sparking Zero
Guilty Gear
Super Mario Party
Among Us
Fall Guys
Roblox
Brawl Stars
Clash Royale
Clash of Clans
Candy Crush
Angry Birds
Subway Surfers
Geometry Dash
Genshin Impact
Honkai: Star Rail
Zenless Zone Zero
Wuthering Waves
Call of Duty|COD
Call of Duty: Warzone|Warzone
Black Ops
Modern Warfare
Battlefield
Battlefield 6
Apex Legends|Apex
PUBG|PlayerUnknown's Battlegrounds
Rainbow Six Siege
Escape from Tarkov|Tarkov
Destiny
Destiny 2
Warframe
Halo
Halo Infinite
Gears of War
Doom
Doom Eternal
Quake
Half-Life|Half Life
Half-Life 2|Half Life 2
Portal
Portal 2
Left 4 Dead
Left 4 Dead 2
Team Fortress 2|TF2
Titanfall 2
Borderlands
Borderlands 2
Borderlands 3
Borderlands 4
BioShock|Bioshock
Mass Effect
Mass Effect 2
Mass Effect 3
Dragon Age
Dragon Age: Origins
Divinity: Original Sin
Divinity: Original Sin 2
Disco Elysium
Pillars of Eternity
Pathfinder: Wrath of the Righteous
Path of Exile|PoE
Path of Exile 2|PoE2
The Elder Scrolls|Elder Scrolls
Skyrim
Oblivion
Morrowind
Fallout
Fallout 3
Fallout 4
Fallout: New Vegas|New Vegas
Fallout 76
Starfield
No Man's Sky|No Mans Sky
Subnautica
Subnautica: Below Zero
Raft
Rust
ARK: Survival Evolved|ARK
ARK: Survival Ascended
Palworld
The Forest
Sons of the Forest
Green Hell
DayZ
Project Zomboid
7 Days to Die
Don't Starve|Dont Starve
Don't Starve Together
Grounded
Satisfactory
Factorio
Oxygen Not Included
RimWorld
Dwarf Fortress
Frostpunk
Frostpunk 2
This War of Mine
Euro Truck Simulator 2|ETS2
American Truck Simulator
Microsoft Flight Simulator
Forza Horizon
Forza Horizon 5
Forza Motorsport
Gran Turismo
Gran Turismo 7
Need for Speed|NFS
Trackmania
Assetto Corsa
F1
Wreckfest
Assassin's Creed|Assassins Creed
Assassin's Creed Valhalla
Assassin's Creed Odyssey
Assassin's Creed Shadows
Prince of Persia
God of War
God of War Ragnarök|God of War Ragnarok
Uncharted
The Last of Us|TLOU
The Last of Us Part II|TLOU2
Ghost of Tsushima
Ghost of Yotei
Horizon Zero Dawn
Horizon Forbidden West
Death Stranding
Death Stranding 2
Metal Gear Solid|MGS
Resident Evil
Resident Evil 4
Silent Hill
Silent Hill 2
Alan Wake
Alan Wake 2
Control
Dead Space
Outlast
Alien: Isolation
Phasmophobia
Lethal Company
Content Warning
REPO|R.E.P.O.
Five Nights at Freddy's|FNAF
Little Nightmares
The Walking Dead
Detroit: Become Human
Life is Strange
Until Dawn
Heavy Rain
A Plague Tale
It Takes Two
A Way Out
Split Fiction
Overcooked
Overcooked 2
Moving Out
Human: Fall Flat
Gang Beasts
Party Animals
Garry's Mod|Gmod
Goat Simulator
Untitled Goose Game
Unpacking
PowerWash Simulator
Dave the Diver
Dredge
Outer Wilds
The Outer Worlds
Firewatch
Journey
GRIS
Undertale
Deltarune
Omori
Final Fantasy
Final Fantasy VII|FF7
Final Fantasy XIV|FF14
Final Fantasy XVI|FF16
Kingdom Hearts
Persona 5
Persona 3
Dragon Quest
Monster Hunter
Monster Hunter: World|Monster Hunter World
Monster Hunter Wilds
Monster Hunter Rise
Yakuza
Like a Dragon
Nier: Automata|Nier Automata
Octopath Traveler
Chrono Trigger
Clair Obscur: Expedition 33|Expedition 33
Star Wars Jedi: Fallen Order|Jedi Fallen Order|Fallen Order
Star Wars Jedi: Survivor|Jedi Survivor
Star Wars Battlefront II|Battlefront 2
Hogwarts Legacy
Marvel's Spider-Man|Spiderman
Marvel Rivals
Batman: Arkham Knight|Arkham Knight
LEGO Star Wars
LEGO Batman
Rayman
Rayman Legends
Ratchet & Clank|Ratchet and Clank
Jak and Daxter
Sly Cooper
LittleBigPlanet
Astro Bot
Worms
Lemmings
Plants vs Zombies|Plantas contra Zombis
Age of Mythology
Command & Conquer
Stronghold
Mount & Blade|Mount and Blade
Mount & Blade II: Bannerlord|Bannerlord
Kingdom Come: Deliverance
Kingdom Come: Deliverance II|Kingdom Come Deliverance 2
Chivalry 2
Mordhau
Sea of Thieves
Skull and Bones
Black Myth: Wukong|Wukong
Warhammer 40000: Space Marine 2|Space Marine 2
Warhammer: Vermintide 2|Vermintide 2
Helldivers 2|Helldivers
Deep Rock Galactic|DRG
Payday 2
Hitman
Dishonored
Prey
Deus Ex
Tomb Raider
Shadow of the Tomb Raider
Just Cause
Far Cry
Far Cry 3
Far Cry 6
Watch Dogs
Saints Row
Mafia
Mafia II
Sleeping Dogs
Max Payne
War Thunder
World of Tanks
Crossout
Robocraft
Trackmania Nations Forever""".splitlines():
    names=row.split('|');primary=norm(names[0])
    for name in names:GAME_TITLES[norm(name)]=primary
GAME_TARGETS={'videojuego','videojuegos','video juego','video juegos'}
NUMBER=re.compile(r'[+-]?[0-9]{1,12}(?:[.,][0-9]{1,6})?')
def is_number(w):
    return isinstance(w,str) and NUMBER.fullmatch(w.strip()) is not None
def number_key(w):
    if not is_number(w):return w
    x=Decimal(w.strip().replace(',','.'))
    return '0' if x==0 else format(x.normalize(),'f')
def key(a,b):return tuple(sorted((number_key(norm(a)),number_key(norm(b)))))
# Calibración explícita de relaciones numéricas, no mediciones del modelo.
NUMBER_ROWS="""1492|97|colón|descubrimiento
1492|88|américa|carabela
1789|97|revolución
1789|90|francia|bastilla
1969|97|alunizaje
1969|93|luna|armstrong
1914|96|guerra
1939|96|guerra
1945|95|guerra
1978|96|constitución
1989|95|berlín|muro
1992|91|barcelona|olimpiadas
2000|93|milenio
365|97|año
365|90|calendario
366|97|bisiesto
12|95|docena|meses
12|90|año|reloj
7|97|semana
7|91|días
24|97|horas
24|94|día
60|96|minuto|segundo|hora
100|96|siglo|centena
1000|96|milenio|millar
360|97|circunferencia
360|92|círculo|grados
180|96|semicírculo
90|96|perpendicular
90|92|ángulo
3.14|97|pi
3.141593|98|pi
2.718282|98|euler
0|96|cero
1|96|uno|unidad
2|97|dos|pareja
3|97|tres|triángulo|trío
4|97|cuatro|cuadrado
5|96|cinco|pentágono
6|96|seis|hexágono
7|96|siete|heptágono
8|96|ocho|octógono
9|96|nueve
10|96|diez|decena
11|96|once
12|96|doce
13|96|trece
20|96|veinte
50|95|cincuenta
100|96|cien
1000|96|mil
1|90|primero
2|90|segundo|bicicleta
4|90|ruedas
5|90|mano|dedos
6|90|insecto
8|95|araña
11|93|fútbol
7|93|balonmano
5|93|baloncesto
6|93|voleibol
22|88|fútbol
88|95|piano
64|96|ajedrez
32|94|ajedrez|dientes
52|95|baraja
40|94|baraja
112|97|emergencias
0|96|congelación
100|95|ebullición
37|90|temperatura
230|93|voltaje
220|90|voltaje
50|90|frecuencia
16|88|hexadecimal
2|96|binario
8|96|byte
1024|95|kibibyte
1024|90|informática
404|96|error
200|90|http
911|90|emergencias"""
NUMBER_ASSOC={}
for line in NUMBER_ROWS.splitlines():
    n,v,*ws=line.split('|')
    for w in ws:
        k=key(n,w);NUMBER_ASSOC[k]=max(NUMBER_ASSOC.get(k,0.),float(v))
def numeric_score(a,b,base,threshold):
    v=NUMBER_ASSOC.get(key(a,b))
    if v is not None:
        return min(98.,round(v+max(0.,.52-threshold)*25-max(0.,threshold-.52)*25,1)),'asociación numérica registrada'
    if is_number(a) and is_number(b):
        return min(base,55.),'comparación numérica sin asociación registrada'
    return min(base,75.),'asociación numérica no confirmada'
SYNONYMS="ordenador|computadora|computador\ncoche|automóvil|auto\nnevera|frigorífico|refrigerador\ngafas|anteojos\npelota|balón\npatata|papa\ncerdo|puerco|cochino\nburro|asno\nenfadado|enojado\nfeliz|contento|alegre\nrápido|veloz\nlento|pausado\nbonito|hermoso|bello\nmédico|doctor\nprofesor|docente|maestro\nescuela|colegio\ntrabajo|empleo\ndinero|plata\ntienda|comercio\ncamino|sendero\nbosque|arboleda\nluz|claridad\noscuridad|tinieblas\nmiedo|temor\ntristeza|pena\nalegría|felicidad\namistad|compañerismo\nenfermedad|dolencia\nremedio|medicamento\ncomida|alimento\nrespuesta|contestación\npregunta|interrogante\nprincipio|inicio|comienzo\nfin|final|término\nmeta|objetivo|propósito\nerror|equivocación|fallo\ncansancio|fatiga\nfuerza|vigor\nruido|estruendo\nsilencio|quietud\npelo|cabello\nrostro|cara\ngoma|borrador\npantalla|monitor\nconmutador|switch\narchivo|fichero\ncontraseña|clave\nenlace|vínculo\nratón|mouse\nenchufe|clavija\nresistencia|resistor\nbaloncesto|básquet\nfútbol|balompié\nentrenador|técnico\nárbitro|colegiado\navión|aeronave\nbarco|embarcación\nfresa|frutilla\nmelocotón|durazno\naguacate|palta\njudía|alubia|frijol\nguisante|arveja\npalomitas|pochoclo\ntarta|pastel\nzumo|jugo\nperro|can\nserpiente|culebra\nmontaña|monte\nroca|piedra\nnieve|nevada\nfiesta|celebración\nregalo|obsequio\npelícula|filme\ndibujo|ilustración\nhistoria|relato\ncuento|narración\nviaje|travesía\nautobús|ómnibus\nascensor|elevador\norden|organización\ncaos|desorden\ntijeras|tijera\nropa|vestimenta\nmanta|cobija\nalmohada|cojín\narmario|ropero\npresente|actualidad\nfuturo|porvenir\npasado|pretérito\nvaliente|audaz\ninteligente|listo\nfácil|sencillo\ndifícil|complicado\nverdad|certeza\nmentira|falsedad"
ANTONYMS="frío|caliente\nalto|bajo\ngrande|pequeño\nrápido|lento\nluz|oscuridad\ndía|noche\nalegría|tristeza\nfeliz|triste\namor|odio\namigo|enemigo\nverdad|mentira\ninicio|fin\nprincipio|final\nentrada|salida\nabrir|cerrar\nencendido|apagado\narriba|abajo\ndentro|fuera\ncerca|lejos\ndelante|detrás\nizquierda|derecha\nlleno|vacío\nduro|blando\nseco|mojado\nlimpio|sucio\nfácil|difícil\nnuevo|viejo\njoven|anciano\nrico|pobre\ncaro|barato\nmucho|poco\ntodos|nadie\nsiempre|nunca\nsí|no\npositivo|negativo\ncarga|descarga\nsubir|bajar\nganar|perder\nvictoria|derrota\nataque|defensa\nnorte|sur\neste|oeste\ninvierno|verano\nprimavera|otoño\ncalma|tormenta\nruido|silencio\norden|caos\npaz|guerra\néxito|fracaso\ncóncavo|convexo\nhorizontal|vertical\nacierto|error\nvivo|muerto\ndulce|amargo\nsalado|dulce\nfuerte|débil\nverdadero|falso\nligero|pesado\nancho|estrecho\nlargo|corto\nprofundo|superficial\nclaro|oscuro\nvaliente|cobarde\nsano|enfermo\nlibre|ocupado\npresente|ausente\npasado|futuro\ncomprar|vender\npregunta|respuesta\nprestar|devolver\nimportar|exportar\nenchufar|desenchufar\nconectar|desconectar\nacelerar|frenar\ncargar|descargar\naumentar|disminuir\nsubida|bajada\nafirmar|negar\nentrar|salir\nconstruir|destruir\nunir|separar\nencontrar|perder\nrecordar|olvidar\naprender|enseñar\ndormir|despertar\nreír|llorar\nmañana|tarde\namanecer|atardecer\nnacimiento|muerte\nverano|invierno"
RELATIONS="banco|asiento|sentarse|parque|banquero|dinero|préstamo|hipoteca|cuenta|depósito|ahorro|cardumen|peces|arena\nratón|roedor|queso|cola|clic|cursor|USB|ordenador\ngato|felino|maullido|bigote|arañar|ratón|mascota|gata|garaje|elevar\nplanta|vegetal|hoja|raíz|tallo|fotosíntesis|maceta|edificio|piso|fábrica\ncopa|vaso|cristal|trofeo|campeonato|árbol|rama\nsierra|montaña|cordillera|serrucho|cortar|madera|dientes\nllave|cerradura|puerta|abrir|grifo|tubería|tuerca|herramienta|acceso\ncola|rabo|animal|fila|turno|pegamento|adhesivo\ncarta|sobre|correo|mensaje|baraja|naipe|menú|restaurante\nvela|cera|mecha|llama|barco|viento|navegar\npico|ave|pájaro|montaña|cima|herramienta|excavar\nmuñeca|mano|articulación|juguete|pulsera\nhoja|árbol|planta|papel|cuaderno|cuchilla|filo\nlengua|boca|sabor|idioma|hablar|comunicación\ncabeza|cerebro|cráneo|jefe|líder\npie|zapato|caminar|apoyo|página|nota\nojo|vista|mirar|pupila|aguja|huracán\nestrella|cielo|astro|brillar|famoso|cine|celebridad|mar\nsol|luz|calor|estrella|día|amanecer|verano\nluna|noche|satélite|marea|cráter|espejo\nnube|lluvia|cielo|vapor|servidor|internet|almacenamiento\nred|malla|pescar|internet|router|switch|conexión\npuerto|barco|mar|muelle|USB|ordenador|conector\nmemoria|recuerdo|cerebro|RAM|datos|almacenamiento\nfuente|agua|manantial|letra|tipografía|alimentación|electricidad|voltaje\nvirus|infección|enfermedad|microbio|malware|antivirus|ordenador\nventana|cristal|casa|luz|pantalla|aplicación\nescritorio|mesa|ordenador|pantalla|mueble|trabajo\ncarpeta|archivo|documento|papel|directorio\ntijeras|cortar|papel|filo|costura|peluquería\nmartillo|clavo|golpear|herramienta|madera\ndestornillador|tornillo|rosca|herramienta\nalicate|cable|pinza|cortar\nordenador|procesador|teclado|pantalla|ratón|programa|CPU|RAM|software|informática\nprocesador|CPU|núcleo|instrucción|cálculo|chip|ordenador\nRAM|memoria|volátil|ordenador|datos\nSSD|almacenamiento|disco|flash|NVMe|datos\nrouter|internet|red|wifi|paquete|conexión\nteclado|tecla|escribir|letra|ordenador\nmonitor|pantalla|imagen|píxel\nimpresora|papel|tinta|tóner|imprimir\nelectricidad|corriente|tensión|voltaje|electrón|circuito|energía\nresistencia|ohmio|corriente|circuito|potencia\nvoltio|tensión|voltaje\namperio|corriente|intensidad\nvatio|potencia\nmultímetro|medición|voltaje|resistencia|corriente\ncondensador|carga|capacitancia|faradio\ndiodo|ánodo|cátodo|rectificador|corriente\nLED|luz|diodo|emisión\nmotor|movimiento|rotación|energía|eje|coche\nbatería|carga|energía|pila|tambor|ritmo\ncoche|rueda|volante|motor|carretera|conducir|gasolina|garaje|freno\nbicicleta|pedal|rueda|manillar|cadena|ciclista\navión|ala|piloto|vuelo|aeropuerto|hélice\ntren|vía|raíl|estación|vagón\nbarco|mar|ancla|vela|puerto|navegar\nplaya|arena|mar|ola|verano|vacaciones|sol|bañador\nmontaña|cumbre|sendero|escalar|nieve|valle\nrío|agua|cauce|orilla|puente|desembocadura\nbosque|árbol|hoja|madera|sombra|fauna\nperro|ladrido|mascota|canino|correa|hueso|cachorro|mamífero\ncaballo|crin|silla|galope|establo\nabeja|miel|colmena|polen|aguijón\npez|agua|aleta|branquia|escama\npájaro|ala|pluma|nido|vuelo\ntortuga|caparazón|reptil|lenta\nelefante|trompa|colmillo|mamífero\njirafa|cuello|altura|sabana\nleón|melena|rugido|felino\ntigre|rayas|felino|selva\nmanzana|fruta|árbol|semilla|roja|verde\nlimón|cítrico|ácido|amarillo|zumo\nnaranja|cítrico|fruta|zumo|color\npan|harina|levadura|horno|trigo\nqueso|leche|lácteo|cuajada|ratón\ncafé|taza|cafeína|grano|desayuno\npizza|masa|queso|tomate|horno\nhuevo|gallina|cáscara|yema|clara\npatata|tubérculo|puré|tortilla\nagua|líquido|beber|río|lluvia|hielo|vapor\nhielo|frío|congelar|agua|sólido\nfuego|calor|llama|humo|quemar|ceniza\nlluvia|agua|nube|paraguas|mojado\ntormenta|trueno|rayo|relámpago|lluvia\ncorazón|sangre|latido|amor|bomba\npulmón|aire|respirar|oxígeno\ncerebro|neurona|memoria|pensar\nojo|ver|visión|pupila|luz\nmano|dedo|tocar|agarrar\nfútbol|balón|gol|portería|árbitro|césped\nbalonmano|mano|balón|portería|pase|gol\nbaloncesto|canasta|balón|rebote|aro\ntenis|raqueta|pelota|red|saque\nnatación|piscina|agua|nadar|braza\natletismo|carrera|pista|salto|velocidad\nmúsica|ritmo|melodía|nota|instrumento\nguitarra|cuerda|traste|púa|música\npiano|tecla|música|pedal\nlibro|página|leer|autor|capítulo|biblioteca\npelícula|cine|actor|director|pantalla|guion\nreloj|hora|tiempo|minuto|segundo\nespejo|reflejo|imagen|cristal\nparaguas|lluvia|mojado|protección\nlápiz|grafito|escribir|papel|goma\nzapato|pie|suela|cordón|caminar\nlámpara|luz|bombilla|iluminar\ncama|dormir|colchón|almohada\nescuela|alumno|profesor|aula|aprender\nhospital|médico|enfermero|paciente|salud\ndinero|moneda|billete|pagar|banco\nviaje|maleta|destino|transporte|vacaciones\ncumpleaños|tarta|vela|regalo|fiesta\namistad|amigo|confianza|compañerismo\namor|corazón|afecto|cariño\nmiedo|temor|susto|peligro\nalegría|sonrisa|risa|felicidad\ntristeza|llanto|lágrima|pena\nsueño|dormir|descanso|noche|imaginación\ntiempo|minuto|segundo|reloj|clima\nestación|tren|andén|primavera|verano|otoño|invierno\ncapital|ciudad|gobierno|dinero|inversión\noperación|cirugía|hospital|cálculo|matemáticas\ncélula|membrana|núcleo|tejido|prisión\nregla|medir|longitud|norma|instrucción\npolo|norte|sur|imán|helado|camiseta\nrama|árbol|hoja|disciplina|especialidad\ncorriente|electricidad|río|flujo|agua|aire\nmasa|peso|harina|pan|multitud\nraíz|planta|árbol|cuadrada|matemáticas|origen\nradio|emisora|antena|círculo|hueso\nclave|contraseña|acceso|solución|música\npila|batería|energía|montón|piscina\ncorte|cortar|tribunal|palacio|interrupción\npartido|deporte|equipo|política|fragmento\nmercado|comprar|vender|precio|comercio\ncampo|tierra|cultivo|estadio|fútbol|área\nmesa|silla|comer|mueble|trabajo\nsilla|sentarse|mueble|asiento\nmano|dedo|brazo|palma|guante\nventilador|aire|aspas|refrigerar|motor\ndisipador|calor|procesador|refrigeración\nfusible|protección|corriente|sobrecarga\ninterruptor|encender|apagar|circuito\ntransformador|voltaje|bobina|tensión\ncable|conductor|cobre|conectar|aislante\nbombilla|luz|electricidad|filamento\npincel|pintura|arte|pelo\nfotografía|cámara|imagen|objetivo\ncámara|foto|vídeo|lente|habitación\nmuelle|resorte|puerto|barco\ncometa|cielo|viento|hilo|astro\nsirena|alarma|sonido|mar|mitología\nratón|clic|ordenador|roedor\ntableta|pantalla|chocolate|dispositivo|pastilla"
EDGES={}
VOCAB=set()
def add(a,b,score,kind):
    a,b=norm(a),norm(b)
    if a==b:return
    VOCAB.update((a,b))
    k=key(a,b)
    if k not in EDGES or EDGES[k][0]<score:EDGES[k]=(score,kind)
for line in RELATIONS.splitlines():
    a,*bs=line.split('|')
    for b in bs:add(a,b,95.0,'asociación directa')
for line in SYNONYMS.splitlines():
    words=line.split('|')
    for i,a in enumerate(words):
        for b in words[i+1:]:add(a,b,97.0,'sinónimo')
for line in ANTONYMS.splitlines():
    a,b=line.split('|');add(a,b,96.0,'contraste conceptual')
# Las asociaciones del banco original no tienen todas la misma fuerza.
# Relaciones positivas de alta especificidad: facilitan alcanzar el 95 sin usar derivados.
STRONG_ROWS="""banco|asiento|dinero|préstamo|hipoteca|cardumen|peces
pila|batería|montón|energía|voltaje|alcalina|carga
batería|pila|carga|energía|tambor
ratón|roedor|cursor|clic
planta|vegetal|fotosíntesis|raíz|tallo|piso
llave|cerradura|grifo|abrir
sierra|serrucho|cordillera|cortar
copa|trofeo|vaso
vela|mecha|cera|navegar
cola|rabo|fila|pegamento
carta|sobre|naipe|menú
fuente|manantial|tipografía|alimentación
puerto|muelle|USB|conector
nube|vapor|lluvia|almacenamiento
memoria|recuerdo|RAM
virus|infección|malware
red|malla|internet|conexión
fuego|llama|humo|quemar
limón|cítrico|ácido
tijeras|cortar|filo
ordenador|procesador|CPU|informática
procesador|CPU|instrucción
resistencia|ohmio
voltio|tensión|voltaje
amperio|corriente|intensidad
vatio|potencia
condensador|capacitancia|faradio
diodo|ánodo|cátodo
motor|rotación|eje
bicicleta|pedal|manillar
coche|volante|conducir
avión|piloto|vuelo
tren|vagón|raíl
barco|ancla|navegar
playa|arena|mar
montaña|cumbre|escalar
perro|ladrido|canino
gato|maullido|felino
abeja|colmena|miel
pez|branquia|aleta
pájaro|pluma|nido
elefante|trompa|colmillo
jirafa|cuello
león|melena|rugido
tigre|rayas
pan|harina|levadura
queso|leche|cuajada
café|cafeína
huevo|yema|cáscara
hielo|congelar
tormenta|trueno|relámpago
corazón|latido|sangre
pulmón|respirar|oxígeno
cerebro|neurona
fútbol|balompié|portería|gol
balonmano|mano|portería
baloncesto|canasta|rebote
tenis|raqueta|saque
natación|nadar|piscina
música|melodía|ritmo
guitarra|cuerda|traste
piano|tecla
libro|leer|página
reloj|hora|minuto
espejo|reflejo
lápiz|grafito|escribir
paraguas|lluvia
zapato|suela
cama|dormir|colchón
hospital|paciente|médico
escuela|alumno|profesor
dinero|moneda|billete
cumpleaños|tarta
amor|afecto|cariño
miedo|temor|susto
tiempo|minuto|reloj
estación|andén|primavera
raíz|cuadrada|origen
radio|emisora|antena
clave|contraseña
cámara|lente|foto
muelle|resorte
sirena|alarma
tableta|chocolate|pantalla"""
STRONG=set()
for line in STRONG_ROWS.splitlines():
    a,*bs=line.split('|')
    for b in bs:
        add(a,b,95.0,'asociación directa')
        STRONG.add(key(a,b))
# Contraejemplos aportados en las pruebas del juego: no son medidas del modelo.
# Agua tiene una relación posible con la acepción de recipiente, no equivalente a batería.
WEAK_CAPS={key('pila','silla'):28.,key('pila','techo'):28.,key('pila','suelo'):40.,key('pila','agua'):70.}
# Rasgos, acciones, partes, entornos, materiales y funciones.
# Escalas de especificidad: rasgos frecuentes no equivalen a sinónimos.
# Cada fila: término | puntuación | pistas. No se propaga el 95 a través de terceros.
FEATURE_ROWS="""rana|96|anfibio|renacuajo|croar|croac
rana|92|saltar|salto|charca|estanque|sapo
rana|85|verde|insecto|lengua|agua|húmedo
sapo|92|anfibio|croar|verruga
sapo|85|saltar|charca|insecto
ordenador|97|portátil|computadora|computador
ordenador|94|teclado|pantalla|ratón|software|memoria
ordenador|38|luz
ordenador|78|electricidad|enchufe
ordenador|65|oficina
perro|92|ladrar|ladrido|correa|canino
perro|86|correr|pasear|olfato|hueso|peludo
gato|92|maullar|maullido|ronronear|bigote
gato|86|arañar|saltar|peludo|ratón
pájaro|92|volar|pluma|pico|nido
pez|92|nadar|aleta|branquia|escama
pez|85|agua|río|mar
caballo|92|galopar|crin|relinchar|jinete
vaca|92|mugir|leche|ubre|rumiar
oveja|92|lana|balar|rebaño
cerdo|90|gruñir|hocico|jamón
gallina|92|cacarear|huevo|pluma
pato|91|cuac|nadar|pico|pluma
conejo|92|oreja|madriguera|zanahoria
conejo|85|saltar|peludo
conejo|92|lagomorfo
tortuga|96|caparazón|reptil
tortuga|86|lento|caminar|mar
león|95|rugir|melena|felino
tigre|95|rayado|rayas|felino
serpiente|94|reptar|veneno|escama
abeja|95|miel|colmena|polen|zumbar
mariposa|93|oruga|metamorfosis|volar|ala
elefante|96|trompa|colmillo
jirafa|96|cuello
árbol|94|tronco|rama|hoja|raíz
flor|93|pétalo|polen|florecer
hierba|90|verde|césped|crecer
bosque|92|árbol|madera|sombra
mar|92|ola|salado|navegar
río|92|cauce|fluir|corriente
montaña|94|escalar|cima|cumbre
nieve|92|blanco|frío|congelar
sol|94|brillar|calentar|luz|calor
luna|92|satélite|cráter|noche
fuego|94|arder|quemar|llama|humo
agua|92|beber|líquido|mojado
hielo|95|congelar|frío|sólido
lluvia|93|llover|mojar|paraguas
viento|92|soplar|aire|brisa
trueno|93|sonido|tormenta|retumbar
limón|94|ácido|amarillo|cítrico
manzana|90|fruta|rojo|verde|comer
plátano|93|amarillo|fruta|pelar
naranja|94|cítrico|zumo
sal|94|salado|sodio|condimento
azúcar|94|dulce|endulzar
pan|94|hornear|harina|levadura
café|94|cafeína|despertar|taza
leche|91|blanco|beber|lácteo
coche|94|conducir|rueda|motor|volante
bicicleta|94|pedalear|pedal|rueda
avión|94|volar|ala|piloto
barco|94|navegar|ancla|flotar
tren|94|vía|raíl|vagón
tijeras|95|cortar|filo
martillo|94|golpear|clavo
lápiz|94|escribir|dibujar|grafito
bolígrafo|94|escribir|tinta
goma|91|borrar|elástico
reloj|94|tiempo|hora|medir
cama|94|dormir|descansar|colchón
silla|94|sentarse|asiento|respaldo
mesa|88|comer|apoyar|mueble
puerta|93|abrir|cerrar|entrar|salir
ventana|96|cristal|vidrio|persiana|alféizar|ventanal
ventana|93|marco|abertura|corredera|contraventana|vitral
ventana|85|mirar|abrir|cerrar|ventilar|luz
ventana|68|romper
banco|96|asiento|sentar|sentarse|banquillo
banco|91|silla|banca|parque
banco|85|mueble|descansar
banco|70|paloma
perro|96|doméstico|mascota|ladrar
perro|95|compañía
perro|90|gato|aullar
techo|91|cubrir|tejado|altura
suelo|92|pisar|piso|tierra
zapato|94|calzar|caminar|suela
pila|88|alimentar|corriente|recargar
batería|92|recargar|almacenar|alimentar
bombilla|94|iluminar|brillar|luz
ventilador|94|girar|aire|refrescar
motor|94|girar|rotación|mover
impresora|95|imprimir|tinta|tóner
teclado|94|escribir|tecla
ratón|94|clic|cursor
pantalla|94|mostrar|imagen|píxel
altavoz|94|sonar|sonido|escuchar
teléfono|94|llamar|hablar|comunicar
libro|94|leer|página|autor
música|94|cantar|escuchar|ritmo
guitarra|94|tocar|cuerda
balón|94|botar|lanzar|patear
fútbol|94|chutar|gol|portería
baloncesto|94|botar|canasta|encestar
balonmano|94|lanzar|gol|portería
natación|95|nadar|piscina
corazón|96|latir|latido|sangre
pulmón|96|respirar|oxígeno
ojo|96|ver|mirar|visión
oreja|94|oír|escuchar
nariz|94|oler|olfato
boca|94|hablar|masticar
mano|94|agarrar|tocar|dedo
pie|94|caminar|pisar
cerebro|94|pensar|neurona
médico|94|curar|diagnosticar|paciente
profesor|94|enseñar|explicar
alumno|92|aprender|estudiar
bombero|94|apagar|incendio
cocinero|94|cocinar|receta
pintor|94|pintar|pincel
miedo|94|temblar|asustar
alegría|94|sonreír|reír
tristeza|94|llorar|pena"""
FEATURES={}
for line in FEATURE_ROWS.splitlines():
    a,n,*bs=line.split('|')
    for b in bs:
        k=key(a,b)
        FEATURES[k]=max(FEATURES.get(k,0.),float(n))
        VOCAB.update((norm(a),norm(b)))
# Formas verbales frecuentes: solo para buscar asociaciones, no para juzgar
# aciertos ni bloquear pistas. No aplicar sufijos ciegamente a sustantivos.
VERB_ROWS="""saltar|salta|saltan|saltando|saltó|saltaba
croar|croa|croan|croando
volar|vuela|vuelan|volando
nadar|nada|nadan|nadando
correr|corre|corren|corriendo
ladrar|ladra|ladran|ladrando
maullar|maúlla|maúllan|maullando
ronronear|ronronea|ronroneando
galopar|galopa|galopando
relinchar|relincha|relinchando
mugir|muge|mugiendo
balar|bala|balando
gruñir|gruñe|gruñendo
cacarear|cacarea|cacareando
reptar|repta|reptando
zumbar|zumba|zumbando
crecer|crece|creciendo
florecer|florece|floreciendo
fluir|fluye|fluyendo
escalar|escala|escalando
brillar|brilla|brillando
calentar|calienta|calentando
arder|arde|ardiendo
quemar|quema|quemando
beber|bebe|bebiendo
congelar|congela|congelando
llover|llueve|lloviendo
mojar|moja|mojando
soplar|sopla|soplando
comer|come|comiendo
pelar|pela|pelando
endulzar|endulza|endulzando
hornear|hornea|horneando
despertar|despierta|despertando
conducir|conduce|conduciendo
pedalear|pedalea|pedaleando
navegar|navega|navegando
flotar|flota|flotando
cortar|corta|cortando
golpear|golpea|golpeando
escribir|escribe|escribiendo
dibujar|dibuja|dibujando
borrar|borra|borrando
medir|mide|midiendo
dormir|duerme|durmiendo
descansar|descansa|descansando
sentarse|sentado|sentada|sentándose|sienta|sentar
apoyar|apoya|apoyando
abrir|abre|abriendo
cerrar|cierra|cerrando
entrar|entra|entrando
salir|sale|saliendo
mirar|mira|mirando
cubrir|cubre|cubriendo
pisar|pisa|pisando
caminar|camina|caminando
alimentar|alimenta|alimentando
recargar|recarga|recargando
almacenar|almacena|almacenando
iluminar|ilumina|iluminando
girar|gira|girando
mover|mueve|moviendo
imprimir|imprime|imprimiendo
mostrar|muestra|mostrando
sonar|suena|sonando
escuchar|escucha|escuchando
llamar|llama|llamando
hablar|habla|hablando
leer|lee|leyendo
cantar|canta|cantando
tocar|toca|tocando
botar|bota|botando
lanzar|lanza|lanzando
patear|patea|pateando
chutar|chuta|chutando
encestar|encesta|encestando
latir|late|latiendo
respirar|respira|respirando
ver|ve|viendo
oír|oye|oyendo
oler|huele|oliendo
masticar|mastica|masticando
agarrar|agarra|agarrando
pensar|piensa|pensando
curar|cura|curando
diagnosticar|diagnostica|diagnosticando
enseñar|enseña|enseñando
explicar|explica|explicando
aprender|aprende|aprendiendo
estudiar|estudia|estudiando
apagar|apaga|apagando
cocinar|cocina|cocinando
pintar|pinta|pintando
temblar|tiembla|temblando
asustar|asusta|asustando
sonreír|sonríe|sonriendo
reír|ríe|riendo
llorar|llora|llorando"""
VERBS={}
for line in VERB_ROWS.splitlines():
    a,*bs=line.split('|')
    for b in bs:VERBS[norm(b)]=norm(a)
# Género de adjetivos concretos, exclusivamente para recuperar rasgos.
ADJECTIVE_ROWS="rojo|roja,blanco|blanca,amarillo|amarilla,peludo|peluda,rayado|rayada,mojado|mojada,húmedo|húmeda,frío|fría,lento|lenta,salado|salada,elástico|elástica"
ADJECTIVES={}
for item in ADJECTIVE_ROWS.split(','):
    a,b=item.split('|');ADJECTIVES[norm(b)]=norm(a)
def lookup_forms(w):
    w=canonical(w)
    return {w,VERBS.get(w,w),ADJECTIVES.get(w,w)}
# Flexión de número: solo formas verificadas contra el vocabulario.
def canonical(w):
    w=norm(w)
    if is_number(w):return number_key(w)
    if w in GAME_TITLES:return GAME_TITLES[w]
    if w in GAME_TARGETS:return 'videojuego'
    if w in VOCAB:return w
    if w.endswith('ces') and w[:-3]+'z' in VOCAB:return w[:-3]+'z'
    if w.endswith('es') and w[:-2] in VOCAB:return w[:-2]
    if w.endswith('s') and w[:-1] in VOCAB:return w[:-1]
    return w
def same_word(a,b):
    a,b=norm(a),norm(b)
    if a==b or canonical(a)==canonical(b):return True
    # Plural regular, incluso en términos no incluidos en el diccionario.
    for x,y in ((a,b),(b,a)):
        if len(x)>=4 and ((x[-1] in 'aeiou' and y==x+'s') or (x[-1] not in 'aeiou' and y==x+'es') or (x.endswith('z') and y==x[:-1]+'ces')):return True
    return False
def obvious_derivative(a,b):
    a,b=norm(a),norm(b)
    suffixes=('ito','ita','itos','itas','illo','illa','illos','illas','azo','aza','azos','azas','on','ona','ones','onas','mente')
    for x,y in ((a,b),(b,a)):
        if len(x)<4:continue
        for root in (x,x[:-1] if x[-1] in 'aoe' else x):
            if len(root)>=3 and any(y==root+s for s in suffixes):return True
    return False
def scale(raw,t):
    return calibracion.score(raw,t)
def evaluate(a,b,raw,threshold,corrections,*,strength=None,context_mode=None,unverified=False):
    if same_word(a,b):return (89.9,'término no verificado') if unverified else (100.0,'misma palabra o flexión')
    # Sin medidas de fondo, no fiarse del coseno bruto para una pareja desconocida.
    base=calibracion.score(strength,threshold,raw) if strength is not None else min(75.,calibracion.score(max(0.,raw-.45),threshold))
    if obvious_derivative(a,b):return min(80.0,base),'derivado evidente'
    k=key(canonical(a),canonical(b))
    if k in corrections:return corrections[k],'corrección del administrador'
    if (norm(a) in GAME_TARGETS and norm(b) in GAME_TITLES) or (norm(b) in GAME_TARGETS and norm(a) in GAME_TITLES):
        return round(min(98.,97.+max(0.,.52-threshold)*10-max(0.,threshold-.52)*10),1),'videojuego reconocido'
    if is_number(a) or is_number(b):
        value,source=numeric_score(a,b,base,threshold)
        return (89.9,'término no verificado') if unverified and value>89.9 else (value,source)
    if k in WEAK_CAPS:return min(base,WEAK_CAPS[k]),'contraste de calibración'
    forms_a=lookup_forms(a);forms_b=lookup_forms(b)
    base,context_source=contexto.association(forms_a,forms_b,base,threshold,context_mode)
    if context_mode is None or (len(context_mode)>2 and context_mode[2]):
        lexical,kind=lexico.association(forms_a,forms_b,threshold)
        if lexical>base:base,context_source=lexical,kind
    phrase,kind=expresiones.association(forms_a,forms_b,threshold,external=(context_mode is None or (len(context_mode)>2 and context_mode[2])))
    if phrase>base:base,context_source=phrase,kind
    features=[FEATURES.get(key(x,y),0.) for x in forms_a for y in forms_b]
    # Las formas alternativas solo dan acceso a rasgos registrados; no sustituyen palabras.
    feature=max(features,default=0.)
    if feature:
        feature=min(98.,feature+(max(0.,.52-threshold)*35)-(max(0.,threshold-.52)*25))
        if feature>=base:base,feature_source=round(feature,1),'rasgo o acción asociada'
        else:feature_source=context_source or 'modelo semántico calibrado'
    else:feature_source=context_source or 'modelo semántico calibrado'
    edge=EDGES.get(k)
    if edge:
        floor=edge[0] if edge[1] in ('sinónimo','contraste conceptual') or k in STRONG else 82.
        bonus=floor-max(0,threshold-.52)*25
        if bonus>=base:base,feature_source=round(bonus,1),edge[1]
    # Categorías demasiado amplias no deben resolver automáticamente cualquier objetivo.
    broad={'animal','objeto','cosa','ser','elemento','organismo','lugar','persona','producto'}
    if (canonical(a) in broad)!=(canonical(b) in broad) and not (edge and edge[1]=='sinónimo'):
        if base>85:base,feature_source=85.,'categoría general · límite de especificidad'
    if unverified and base>89.9:return 89.9,'término no verificado · límite de seguridad'
    return base,feature_source
def valid_word(w):
    return isinstance(w,str) and 0<len(w)<=50 and (is_number(w) or norm(w) in GAME_TITLES or norm(w) in GAME_TARGETS or re.fullmatch(r'[^\W\d_]+(?:-[^\W\d_]+)*',w,re.UNICODE) is not None)
def correction(a,b,value):
    if not valid_word(a) or not valid_word(b) or same_word(a,b) or obvious_derivative(a,b):raise ValueError('Usa dos palabras o números diferentes, sin derivados evidentes.')
    v=float(value)
    if not math.isfinite(v) or not 0<=v<=100:raise ValueError('La puntuación debe estar entre 0 y 100.')
    return key(canonical(a),canonical(b)),round(v,1)

# Validación de vocabulario, independiente de la palabra secreta.
# No se consulta el objetivo para sugerir una corrección.
SPELL_BANK={norm(w) for group in json.loads((Path(__file__).resolve().parent/'palabras.json').read_text(encoding='utf-8')).values() for w in group}
SPELL_EXTRA={norm(w) for w in """rubio rubia rizado rizada liso lisa canoso canosa cabello calvicie pelo peinar peinado peluquero peluquería caspa rapar flequillo melena peluca champú peine secador bigote barba mechón trenza tijeras música musical músico cantante cantar piano guitarra laúd percusión corchea pentagrama solfeo melodía armonía compás orquesta sinfonía partitura concierto instrumento bailar baile trompeta violín motor coche avión fuerza velocidad pistón biela cigüeñal combustión torque par potencia cilindro propulsión aceleración turbo gasolina diésel eléctrico conducir tracción quijote cervantes ulises principito biblia homero mozart beethoven bach picasso dalí velázquez goya colón newton einstein tesla galileo darwin armstrong messi ronaldo cristiano nadal nadal federer shrek fiona donkey yoda vader gandalf frodo gollum harry potter pikachu mario luigi zelda sonic batman superman spiderman joker drácula frankenstein sherlock holmes odiseo aquiles hércules zeus poseidón atenea thor loki odín madrid vigo galicia pontevedra noia coruña santiago compostela ourense lugo barcelona sevilla parís roma londres tokio berlín portugal españa europa áfrica américa asia oceanía antarctic antártida google microsoft apple samsung nintendo sony netflix youtube whatsapp instagram tiktok twitch steam linux windows android ubuntu debian python java javascript html css sql usb hdmi cpu gpu ram ssd hdd nvme sata bios wifi bluetooth rpg dnd tft lol nasa onu ue rae xunta xbox playstation minecraft fortnite pokemon pokémon baldur gate disney marvel pixar ikea lego ferrari ford renault toyota volkswagen seat bmw audi adidas nike zara coca-cola pepsi""".split()}
SPELL_LOCAL=SPELL_BANK|SPELL_EXTRA|VOCAB|set(VERBS)|set(VERBS.values())|set(ADJECTIVES)|set(ADJECTIVES.values())
for _pairs in (expresiones.BUILTIN,expresiones.SCENE,NUMBER_ASSOC):
    for _a,_b in _pairs:SPELL_LOCAL.update((_a,_b))
# Las erratas observadas son sugerencias, nunca sustituciones automáticas.
OBSERVED_TYPOS={'tubio':'rubio','cochje':'coche','ñaud':'laud','luad':'laud','ulisesç':'ulises'}
SPELL_ALPHABET='abcdefghijklmnñopqrstuvwxyz'
def spelling_rank(w):
    if w in SPELL_LOCAL:return 4
    if w in lexico.WORDS:return 3
    if contexto.CORPUS and contexto.CORPUS['freq'].get(w,0)>=2:return 2
    return 0
def recognized(w):
    if is_number(w):return True
    w=norm(w)
    if w in OBSERVED_TYPOS:return False
    if w in GAME_TITLES or w in GAME_TARGETS:return True
    if any(spelling_rank(x) for x in lookup_forms(w)):return True
    # Plural regular únicamente cuando la base consta en una fuente.
    if w.endswith('ces') and spelling_rank(w[:-3]+'z'):return True
    if w.endswith('es') and spelling_rank(w[:-2]):return True
    if w.endswith('s') and spelling_rank(w[:-1]):return True
    # Los compuestos con guion se aceptan si sus partes son conocidas.
    if '-' in w:return all(spelling_rank(x) for x in w.split('-'))
    return False
def spelling(w):
    if not valid_word(w) or recognized(w):return None
    original=str(w);w=norm(w);choices=[]
    if w in OBSERVED_TYPOS:choices=[OBSERVED_TYPOS[w]]
    elif 4<=len(w)<=24 and w.isalpha():
        candidates=set()
        for i in range(len(w)):
            candidates.add(w[:i]+w[i+1:])
            if i+1<len(w):candidates.add(w[:i]+w[i+1]+w[i]+w[i+2:])
            for c in SPELL_ALPHABET:
                if c!=w[i]:candidates.add(w[:i]+c+w[i+1:])
        for i in range(len(w)+1):
            for c in SPELL_ALPHABET:candidates.add(w[:i]+c+w[i:])
        ranked=[]
        for x in candidates:
            rank=spelling_rank(x)
            if rank:
                freq=contexto.CORPUS['freq'].get(x,0) if contexto.CORPUS else 0
                ranked.append((x,rank,freq))
        ranked.sort(key=lambda t:(-t[1],-t[2],t[0]))
        choices=[x for x,_,_ in ranked[:3]]
    return {'original':original,'suggestions':choices,'limited':True}
