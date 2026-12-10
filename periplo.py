import time, secrets, random, re, unicodedata
from pathlib import Path
import json
import codigo_secreto
# All state is volatile; the caller holds the main server lock.
ADMINS={}; ROOMS={}; TOKENS={}; ARCHIVE=[]; GLOBAL_DECKS={}
CS_BANK=json.loads((Path(__file__).resolve().parent/'palabras.json').read_text(encoding='utf-8'))
CS_WORDS=list({codigo_secreto.norm(w):w for w in sum(CS_BANK.values(),[]) if re.fullmatch(r'[^\W\d_]+',w,re.UNICODE)}.values())
CATALOG={
'quiz':('aula','Gran concurso','quiz'),
'battle':('aula','Batalla de conocimientos','battle'),
'auction':('aula','La subasta','auction'),
'escape':('aula','Escape room digital','escape'),
'connections':('aula','Conexiones','connections'),
'codesecret':('aula','Código Secreto','codesecret'),
'impostor':('aula','El impostor','impostor'),
'bomb':('aula','La bomba','bomb'),
'infiltrado':('amigos','El infiltrado','impostor'),
'wolf':('amigos','El pueblo duerme','wolf'),
'author':('amigos','¿Quién ha escrito esto?','author'),
'absurd':('amigos','Respuestas absurdas','textvote'),
'trial':('amigos','El juicio','textvote'),
'betray':('amigos','Traición','betray'),
'mission':('amigos','Misión secreta','mission'),
'devil':('amigos','El plan del diablo','tournament'),
'likely':('fiesta','¿Quién es más probable que...?','social'),
'friends':('fiesta','¿Cuánto conoces a tus amigos?','friends'),
'forbidden':('fiesta','Palabras prohibidas','mission'),
'rank':('fiesta','Ranking de amigos','social'),
'roulette':('fiesta','Ruleta de la fiesta','roulette'),
'never':('fiesta','Yo nunca','never'),
'tournament':('torneo','Torneo personalizado','tournament')}
QUIZ=[
('¿Qué componente almacena datos sin corriente?',['RAM','SSD','CPU','Caché'],1),
('¿Cuál es la unidad de resistencia eléctrica?',['Voltio','Amperio','Ohmio','Vatio'],2),
('¿Cuánto es 3 + 4 × 2?',['14','11','10','18'],1),
('¿Qué dispositivo conecta redes diferentes?',['Router','Monitor','Teclado','Altavoz'],0),
('¿Cuál es la función principal de la RAM?',['Almacenamiento temporal','Refrigeración','Conversión de tensión','Impresión'],0),
('¿Qué planeta está más cerca del Sol?',['Venus','Marte','Mercurio','Tierra'],2),
('¿Cuántos lados tiene un hexágono?',['5','6','7','8'],1),
('¿Qué magnitud se mide en amperios?',['Tensión','Corriente','Potencia','Resistencia'],1),
('¿Qué protocolo se utiliza para navegar por páginas web?',['HTTP','SMTP','FTP','SSH'],0),
('¿Qué resultado da 12 ÷ 3 + 2?',['2','4','6','8'],2),
('¿Qué herramienta mide tensión y resistencia?',['Multímetro','Soldador','Crimpadora','Destornillador'],0),
('¿Cuál es el sistema binario de 5?',['100','110','101','111'],2)]
QUIZ_BANK={"tech":[["¿Qué significa CPU?",["Unidad central de procesamiento","Tarjeta de vídeo","Memoria flash","Puerto de red"],0],["¿Qué tipo de memoria pierde datos al apagar el equipo?",["RAM","SSD","ROM","DVD"],0],["¿Qué interfaz es habitual para un SSD M.2 NVMe?",["PCIe","VGA","PS/2","Jack"],0],["¿Qué sistema de numeración usa solo 0 y 1?",["Binario","Decimal","Hexadecimal","Octal"],0],["¿Qué dispositivo distribuye tráfico en una red local Ethernet?",["Switch","Escáner","Proyector","Micrófono"],0],["¿Qué componente suministra energía al ordenador?",["Fuente de alimentación","Disipador","Teclado","GPU"],0],["¿Qué extensión suele corresponder a una hoja de cálculo de LibreOffice?",["ODS","ODT","ODP","PNG"],0],["¿Qué protocolo se usa para la resolución de nombres de dominio?",["DNS","HDMI","USB","SATA"],0],["¿Qué significa USB?",["Universal Serial Bus","Unidad Sólida Básica","Ultra System BIOS","Universal Screen Base"],0],["¿Qué comando de Linux lista archivos?",["ls","pwd","mkdir","cd"],0],["¿Qué dispositivo digitaliza documentos en papel?",["Escáner","Router","Altavoz","Switch"],0],["¿Qué componente procesa principalmente gráficos?",["GPU","RAM","Fuente","Disco"],0],["¿Qué programa es un sistema operativo?",["Ubuntu","Writer","Firefox","Calc"],0],["¿Qué es una copia de seguridad?",["Duplicado para recuperar datos","Antivirus","Contraseña","Cable de red"],0],["¿Qué extensión es típica de una imagen JPEG?",["jpg","exe","odt","mp3"],0]],"electric":[["¿Cuál es la unidad de tensión eléctrica?",["Voltio","Amperio","Ohmio","Watio-hora"],0],["¿Qué mide un amperímetro?",["Corriente","Resistencia","Temperatura","Frecuencia"],0],["¿Qué mide un voltímetro?",["Tensión","Corriente","Masa","Longitud"],0],["¿En qué unidad se expresa la potencia eléctrica?",["Vatio","Ohmio","Amperio","Culombio"],0],["¿Qué componente limita la corriente?",["Resistencia","Interruptor ideal cerrado","Cable ideal","Conector"],0],["¿Qué componente deja pasar corriente principalmente en un sentido?",["Diodo","Resistencia","Fusible","Bobina"],0],["¿Qué elemento protege frente a sobrecorriente al fundirse?",["Fusible","LED","Pila","Interruptor ideal"],0],["¿Con 12 V y 6 Ω, cuál es la corriente?",["2 A","6 A","12 A","72 A"],0],["¿Con 5 A y 2 Ω, cuál es la tensión?",["10 V","2 V","5 V","0,4 V"],0],["¿Dos resistencias de 10 Ω en serie equivalen a...?",["20 Ω","5 Ω","10 Ω","100 Ω"],0],["¿Dos resistencias de 10 Ω en paralelo equivalen a...?",["5 Ω","20 Ω","100 Ω","10 Ω"],0],["¿Qué material es buen conductor eléctrico?",["Cobre","Goma","Vidrio","Cerámica"],0],["¿Qué componente almacena carga eléctrica?",["Condensador","Diodo","Fusible","Interruptor"],0],["¿Qué significa LED?",["Diodo emisor de luz","Motor eléctrico","Resistencia variable","Transformador"],0],["¿Qué se usa para medir resistencia?",["Ohmímetro","Barómetro","Termómetro","Cronómetro"],0]],"math":[["¿Cuánto es 8 × 7?",["56","48","54","64"],0],["¿Cuánto es 144 ÷ 12?",["12","11","13","14"],0],["¿Cuánto es 15 % de 200?",["30","15","20","40"],0],["¿Cuánto es 3² + 4²?",["25","49","7","12"],0],["¿Cuánto es 2/3 + 1/3?",["1","2/6","3/6","1/3"],0],["¿Cuánto es 5 × (2 + 3)?",["25","13","10","30"],0],["¿Cuánto es 10 − 2 × 3?",["4","24","8","6"],0],["¿Cuánto es 0,5 × 18?",["9","18","4,5","36"],0],["¿Cuánto es 2⁵?",["32","10","25","16"],0],["¿Cuál es el perímetro de un cuadrado de lado 6?",["24","36","12","18"],0],["¿Cuál es el área de un rectángulo de 8 por 5?",["40","26","13","80"],0],["¿Cuánto es el 25 % de 80?",["20","25","40","10"],0],["¿Cuánto es 3/4 de 20?",["15","5","12","16"],0],["¿Cuánto es −4 + 9?",["5","−13","13","−5"],0],["¿Cuántos grados tiene un ángulo llano?",["180","90","360","45"],0]],"science":[["¿Qué gas utilizan las plantas en la fotosíntesis?",["Dióxido de carbono","Helio","Hidrógeno","Argón"],0],["¿Qué órgano bombea la sangre?",["Corazón","Pulmón","Hígado","Riñón"],0],["¿Qué fuerza atrae objetos hacia la Tierra?",["Gravedad","Magnetismo","Rozamiento","Empuje"],0],["¿Cuál es el símbolo químico del oxígeno?",["O","Ox","Og","H"],0],["¿Qué estado tiene el agua a 20 °C a presión normal?",["Líquido","Sólido","Gaseoso","Plasma"],0],["¿Qué órgano permite principalmente el intercambio de gases?",["Pulmón","Estómago","Páncreas","Riñón"],0],["¿Qué animal es un mamífero?",["Delfín","Tiburón","Pulpo","Trucha"],0],["¿Qué planeta tiene anillos muy visibles?",["Saturno","Marte","Mercurio","Venus"],0],["¿Qué estrella está más cerca de la Tierra?",["Sol","Sirio","Vega","Polaris"],0],["¿Cuál es la unidad de masa del SI?",["Kilogramo","Litro","Metro","Newton"],0],["¿Qué proceso convierte vapor en líquido?",["Condensación","Fusión","Sublimación","Evaporación"],0],["¿Qué órgano filtra sangre y produce orina?",["Riñón","Corazón","Pulmón","Bazo"],0],["¿Qué célula sanguínea transporta oxígeno principalmente?",["Glóbulo rojo","Plaqueta","Linfocito","Neurona"],0],["¿Qué gas es más abundante en la atmósfera terrestre?",["Nitrógeno","Oxígeno","Helio","CO₂"],0],["¿Qué instrumento mide temperatura?",["Termómetro","Voltímetro","Anemómetro","Brújula"],0]],"geo":[["¿Cuál es la capital de Portugal?",["Lisboa","Oporto","Coímbra","Braga"],0],["¿Cuál es la capital de Francia?",["París","Lyon","Marsella","Nantes"],0],["¿Qué océano baña Galicia?",["Atlántico","Índico","Pacífico","Ártico"],0],["¿En qué continente está Egipto?",["África","Europa","América","Oceanía"],0],["¿Cuál es la capital de Italia?",["Roma","Milán","Nápoles","Florencia"],0],["¿Qué río pasa por Zaragoza?",["Ebro","Tajo","Duero","Miño"],0],["¿Qué país tiene capital Tokio?",["Japón","China","Corea del Sur","Vietnam"],0],["¿En qué provincia está Vigo?",["Pontevedra","Lugo","Ourense","A Coruña"],0],["¿Cuál es la capital de Galicia?",["Santiago de Compostela","Vigo","Lugo","Ourense"],0],["¿Cuál es el océano de mayor superficie?",["Pacífico","Atlántico","Índico","Ártico"],0],["¿En qué país está la ciudad de Atenas?",["Grecia","Italia","Turquía","Egipto"],0],["¿Qué cordillera separa en parte España y Francia?",["Pirineos","Alpes","Andes","Apeninos"],0],["¿Cuál es la capital de Alemania?",["Berlín","Múnich","Hamburgo","Bonn"],0],["¿Qué continente contiene la cordillera de los Andes?",["América","Asia","Europa","África"],0],["¿Cuál es la capital de Irlanda?",["Dublín","Belfast","Cork","Galway"],0]],"history":[["¿En qué año llegó Colón a América en su primer viaje?",["1492","1453","1519","1600"],0],["¿Qué civilización construyó las pirámides de Guiza?",["Egipcia","Romana","Maya","Vikinga"],0],["¿En qué siglo comenzó la Revolución francesa?",["XVIII","XVII","XIX","XX"],0],["¿En qué año comenzó la Primera Guerra Mundial?",["1914","1918","1939","1945"],0],["¿Qué ciudad quedó sepultada por el Vesubio en el año 79?",["Pompeya","Atenas","Cartago","Esparta"],0],["¿Qué civilización creó el Coliseo?",["Romana","Griega","Egipcia","Persa"],0],["¿En qué país comenzó la Revolución Industrial?",["Reino Unido","España","Italia","Portugal"],0],["¿Qué muro cayó en 1989?",["Muro de Berlín","Muralla China","Muro de Adriano","Muralla de Lugo"],0],["¿Quién escribió Don Quijote?",["Miguel de Cervantes","Lope de Vega","Quevedo","Góngora"],0],["¿Qué invento se asocia a Gutenberg?",["Imprenta de tipos móviles","Teléfono","Bombilla","Motor de vapor"],0],["¿En qué año terminó la Segunda Guerra Mundial?",["1945","1939","1918","1950"],0],["¿En qué país se originaron los Juegos Olímpicos antiguos?",["Grecia","Italia","Egipto","Francia"],0],["¿Qué época precedió al Renacimiento en Europa occidental?",["Edad Media","Edad Contemporánea","Prehistoria","Edad del Hierro"],0],["¿A qué imperio pertenecía Constantino al inaugurar Constantinopla?",["Romano","Vikingo","Maya","Inca"],0],["¿En qué siglo se aprobó la Constitución española de 1978?",["XX","XIX","XVIII","XXI"],0]],"sports":[["¿Cuántos jugadores tiene un equipo de fútbol en el campo al empezar?",["11","10","7","12"],0],["¿Con qué parte del cuerpo se juega principalmente al balonmano?",["Manos","Pies","Cabeza","Rodillas"],0],["¿Cuántos puntos vale un tiro libre en baloncesto?",["1","2","3","4"],0],["¿En qué deporte se utiliza un volante?",["Bádminton","Tenis","Fútbol","Rugby"],0],["¿Cuántos sets suele necesitar un jugador para ganar un partido al mejor de tres?",["2","1","3","4"],0],["¿Qué deporte utiliza un tablero de 64 casillas?",["Ajedrez","Dardos","Bolos","Golf"],0],["¿Qué deporte se disputa en una piscina?",["Natación","Esgrima","Ciclismo","Hockey hierba"],0],["¿Qué deporte tiene una posición de portero y siete jugadores por equipo en pista?",["Balonmano","Tenis","Golf","Bádminton"],0],["¿Qué instrumento se usa para jugar al golf?",["Palo","Raqueta","Bate","Disco"],0],["¿Qué deporte incluye el estilo mariposa?",["Natación","Atletismo","Boxeo","Ciclismo"],0],["¿Cuántos aros tiene el símbolo olímpico?",["5","4","6","7"],0],["¿Qué deporte incluye un servicio y una red en pista de arena con dos jugadores por equipo?",["Vóley playa","Rugby","Golf","Baloncesto"],0],["¿Qué distancia tiene una maratón oficial?",["42,195 km","21 km","50 km","40 km"],0],["¿Qué deporte se practica con espada, florete o sable?",["Esgrima","Remo","Judo","Hockey"],0],["¿Cuántos jugadores de baloncesto de cada equipo están normalmente en pista?",["5","6","7","11"],0]],"culture":[["¿Qué instrumento tiene teclas blancas y negras?",["Piano","Guitarra","Trompeta","Violín"],0],["¿Qué color resulta de mezclar azul y amarillo en pigmentos habituales?",["Verde","Rojo","Violeta","Negro"],0],["¿Qué lengua tiene la palabra hello?",["Inglés","Alemán","Italiano","Portugués"],0],["¿Quién pintó Las meninas?",["Velázquez","Picasso","Dalí","Goya"],0],["¿Qué instrumento tiene normalmente seis cuerdas?",["Guitarra","Flauta","Tambor","Trompeta"],0],["¿Qué personaje de ficción vive en el 221B de Baker Street?",["Sherlock Holmes","Hércules Poirot","Drácula","Don Quijote"],0],["¿Qué tipo de texto es una receta?",["Instructivo","Poema","Noticia","Novela"],0],["¿Cuántos minutos tiene una hora?",["60","100","30","24"],0],["¿Cuántos meses tienen 31 días?",["7","6","8","5"],0],["¿Qué fruto se usa para elaborar aceite de oliva?",["Aceituna","Manzana","Pera","Uva"],0],["¿Qué instrumento musical pertenece a la familia de viento metal?",["Trompeta","Violín","Piano","Marimba"],0],["¿Qué género cinematográfico busca provocar risa?",["Comedia","Documental","Terror","Western"],0],["¿Qué pieza de ajedrez se mueve en L?",["Caballo","Torre","Alfil","Rey"],0],["¿En qué océano está la Gran Barrera de Coral australiana, escenario de Buscando a Nemo?",["Pacífico","Atlántico","Ártico","Antártico"],0],["¿Qué artista pintó Guernica?",["Picasso","Velázquez","Goya","Miró"],0]]}
QUIZ_CATEGORIES={'mix':'Todas','tech':'Informática','electric':'Electricidad','math':'Matemáticas','science':'Ciencias','geo':'Geografía','history':'Historia','sports':'Deportes','culture':'Cultura general','custom':'Preguntas propias'}
def quiz_pool(category,custom):
 rows=[]
 for line in custom:
  v=line.split('|')
  if len(v)==6 and v[-1].strip() in ('1','2','3','4') and all(x.strip() for x in v[:-1]):rows.append((v[0],v[1:5],int(v[-1])-1))
 if category=='custom':return rows
 return sum(QUIZ_BANK.values(),[]) if category=='mix' else QUIZ_BANK.get(category,[])
def draw(r,k,pool,identity=lambda x:repr(x)):
 require(bool(pool),'No hay contenido disponible para esta categoría.')
 used=r['decks'].setdefault(k,[])
 seen=r.setdefault('matchDecks',{}).setdefault(k,[])
 shared=GLOBAL_DECKS.setdefault(k,[])
 pool=list({identity(x):x for x in pool}.values())
 available=[x for x in pool if identity(x) not in seen]
 if not available:
  require(k!='quiz','No quedan preguntas distintas en esta partida.')
  seen.clear();available=pool
 fresh=[x for x in available if identity(x) not in shared and identity(x) not in used]
 if not fresh:fresh=[x for x in available if identity(x) not in shared]
 if not fresh:
  keys={identity(x) for x in available};last=shared[-1] if shared else None
  shared[:]=[x for x in shared if x not in keys]
  fresh=[x for x in available if identity(x) not in used and identity(x)!=last] or [x for x in available if identity(x)!=last] or available
 last_local=used[-1] if used else None
 fresh=[x for x in fresh if identity(x)!=last_local] or fresh
 item=random.choice(fresh);ident=identity(item)
 used.append(ident);seen.append(ident);shared.append(ident)
 del used[:-3000];del shared[:-6000]
 return item
ESCAPE_GENERATED=[(f'Calcula {a} × {b} + {c}. Introduce el código.',str(a*b+c)) for a in range(3,18) for b in range(2,12) for c in (3,7,11)]
ESCAPE=[('Candado 1: 7 × 8 + 4. Introduce el código.','60'),('Candado 2: la mitad de 144.','72'),('Candado 3: un circuito tiene 12 V y 3 Ω. ¿Cuántos amperios?','4'),('Candado 4: convierte 1010 binario a decimal.','10'),('Candado 5: 3 resistencias en serie de 10 Ω. ¿Total?','30'),('Candado 6: 2 elevado a 8.','256')]
SETS=[
[['perro','gato','conejo','hámster'],['rojo','azul','verde','amarillo'],['teclado','ratón','monitor','impresora'],['manzana','pera','uva','naranja']],
[['voltio','amperio','ohmio','vatio'],['lunes','martes','jueves','viernes'],['tenis','fútbol','baloncesto','natación'],['violín','piano','guitarra','flauta']],
[['CPU','RAM','SSD','GPU'],['Madrid','Vigo','Lugo','Sevilla'],['primavera','verano','otoño','invierno'],['salmón','atún','merluza','sardina']]]
EXTRA_GROUPS=[["lunes","martes","miércoles","jueves"],["enero","febrero","marzo","abril"],["oro","plata","cobre","hierro"],["roble","pino","abeto","olivo"],["coche","autobús","avión","barco"],["cuchara","tenedor","cuchillo","cucharón"],["camisa","pantalón","abrigo","falda"],["triángulo","cuadrado","círculo","rombo"],["café","té","infusión","cacao"],["correr","saltar","nadar","caminar"],["martillo","alicate","sierra","llave"],["rosa","tulipán","margarita","clavel"],["león","tigre","leopardo","jaguar"],["África","Asia","Europa","Oceanía"],["fresa","frambuesa","arándano","mora"],["silla","mesa","sofá","armario"],["codo","rodilla","tobillo","muñeca"],["rojo","azul","verde","amarillo"],["USB","HDMI","VGA","SATA"],["novela","poema","cuento","ensayo"],["abeja","hormiga","mosca","mariposa"],["carpeta","archivo","directorio","documento"]]
EXTRA_GROUPS+=[["mercurio","venus","marte","júpiter"],["centímetro","metro","kilómetro","milímetro"],["queso","yogur","leche","mantequilla"],["trigo","avena","cebada","centeno"],["pulgón","grillo","escarabajo","libélula"],["granito","mármol","pizarra","basalto"],["clarinete","oboe","fagot","saxofón"],["trompeta","trombón","tuba","corneta"],["cama","colchón","almohada","sábana"],["llave inglesa","destornillador","taladro","lima"],["cebolla","ajo","puerro","chalota"],["garbanzo","lenteja","alubia","guisante"],["mandarina","limón","pomelo","lima cítrica"],["tiburón","raya","pez espada","bacalao"],["delfín","ballena","orca","cachalote"],["pato","cisne","ganso","oca"],["Portugal","Francia","Italia","Alemania"],["Japón","China","India","Vietnam"],["Argentina","Chile","Perú","Brasil"],["Linux","Windows","Android","macOS"],["Writer","Calc","Impress","Base"],["HTTP","DNS","SMTP","FTP"],["diodo","transistor","resistencia","condensador"],["pila","alternador","generador","batería"],["brújula","termómetro","barómetro","anemómetro"],["cobre","plástico","madera","vidrio"],["cuaderno","lápiz","goma","sacapuntas"],["guitarra","arpa","laúd","mandolina"],["natación","waterpolo","surf","piragüismo"],["ajedrez","damas","parchís","dominó"],["béisbol","críquet","sóftbol","hockey"],["camello","llama","alpaca","dromedario"]]
WORDS=[('playa','piscina'),('ordenador','tableta'),('perro','lobo'),('pizza','empanada'),('tren','metro'),('cine','teatro'),('montaña','colina'),('móvil','reloj'),('guitarra','bajo'),('bosque','selva')]
WORDS+=[["reloj","cronómetro"],["hospital","farmacia"],["avión","helicóptero"],["tortuga","caracol"],["café","té"],["invierno","otoño"],["piano","teclado"],["ratón","touchpad"],["bicicleta","patinete"],["tiburón","delfín"],["manzana","pera"],["camisa","camiseta"],["biblioteca","librería"],["estrella","planeta"],["río","lago"],["luna","sol"],["camello","dromedario"],["búho","águila"],["fútbol","balonmano"],["tenis","pádel"],["pan","tostada"],["helado","yogur"],["pincel","rotulador"],["puerta","ventana"],["cohete","satélite"],["médico","enfermero"],["gafas","lentillas"],["estufa","radiador"],["zapato","bota"],["cuchillo","tijeras"],["teatro","circo"],["película","serie"],["balcón","terraza"],["acuario","pecera"],["sofá","sillón"],["lavadora","lavavajillas"],["lápiz","bolígrafo"],["fuego","humo"],["lluvia","nieve"],["queso","mantequilla"],["abeja","avispa"],["limón","lima"],["castillo","palacio"],["ascensor","escalera"],["carretera","autopista"],["volcán","montaña"],["cámara","prismáticos"],["mochila","maleta"],["biblioteca","museo"],["espejo","cristal"]]
WORDS+=[["taza","vaso"],["naranja","mandarina"],["caballo","burro"],["ratón","hámster"],["lámpara","linterna"],["cascada","fuente"],["esquí","snowboard"],["baloncesto","voleibol"],["camión","furgoneta"],["reina","princesa"],["tiza","rotulador"],["miel","mermelada"],["caracol","babosa"],["colchón","almohada"],["radio","altavoz"],["cuerda","cadena"],["martillo","mazo"],["gorro","sombrero"],["café","chocolate"],["pastel","galleta"],["sopa","caldo"],["gaviota","paloma"],["pato","cisne"],["moto","ciclomotor"],["libro","revista"],["pelota","balón"],["trompeta","saxofón"],["violín","viola"],["cactus","suculenta"],["arena","grava"],["túnel","puente"],["cajón","armario"],["camisa","sudadera"],["escalera","rampa"],["pincel","brocha"],["tenedor","cuchara"],["mapa","plano"],["brújula","GPS"],["tren","tranvía"],["bufanda","pañuelo"]]
BOMBS=[('Animales','perro gato león tigre elefante jirafa mono caballo vaca oveja cabra cerdo conejo ratón lobo zorro oso cebra rinoceronte hipopótamo delfín ballena tiburón pulpo calamar águila búho pato gallina paloma serpiente tortuga cocodrilo rana pingüino'),('Frutas','manzana pera uva naranja plátano banana fresa kiwi sandía melón mango papaya cereza melocotón ciruela limón mandarina piña coco higo granada arándano frambuesa albaricoque'),('Informática','cpu ram gpu ssd teclado ratón monitor impresora router switch cable fuente placa procesador memoria ventilador disco usb ethernet wifi linux windows navegador'),('Deportes','fútbol tenis baloncesto natación atletismo voleibol balonmano rugby ciclismo boxeo golf pádel hockey béisbol esgrima remo surf esquí ajedrez')]
BOMBS+=[
('Colores','rojo azul verde amarillo naranja violeta morado rosa negro blanco gris marron turquesa beige granate ocre lila cian magenta coral plata dorado celeste indigo'),
('Países','españa portugal francia italia alemania grecia japon china india brasil argentina chile peru mexico canada australia egipto marruecos irlanda noruega suecia finlandia polonia austria suiza belgica cuba colombia uruguay paraguay ecuador bolivia islandia'),
('Partes del cuerpo','cabeza mano pie brazo pierna ojo nariz boca oreja dedo rodilla codo hombro cuello espalda pecho tobillo muñeca uña pelo lengua diente labio corazon pulmon estomago'),
('Materiales','madera hierro acero cobre aluminio vidrio plastico papel carton lana algodon seda cuero goma caucho piedra granito marmol ceramica oro plata zinc estaño'),
('Instrumentos musicales','piano guitarra violin viola violonchelo contrabajo flauta trompeta trombon saxofon clarinete oboe fagot tambor bateria maracas pandereta arpa acordeon organo xilofono'),
('Profesiones','profesor medico enfermero abogado arquitecto ingeniero mecanico electricista carpintero fontanero cocinero bombero policia piloto periodista escritor pintor conductor jardinero panadero pescador agricultor veterinario fotografo')]
BOMBS+=[
('Verduras y hortalizas','patata zanahoria cebolla ajo puerro tomate pimiento pepino calabaza calabacin berenjena lechuga espinaca acelga brocoli coliflor repollo apio nabo rabano remolacha alcachofa esparrago'),
('Muebles','silla mesa sofa sillon cama armario estanteria escritorio mesilla comoda taburete banco vitrina aparador perchero libreria zapatero cabecero'),
('Prendas de vestir','camisa camiseta pantalon falda vestido abrigo chaqueta jersey sudadera bufanda gorro guante calcetin zapato bota corbata cinturon chaleco pijama bañador traje'),
('Transportes','coche autobus tren metro tranvia avion helicoptero barco lancha bicicleta moto patinete camion furgoneta taxi tractor canoa piragua velero submarino'),
('Aves','aguila halcon buho lechuza paloma gorrion canario golondrina gaviota pato cisne ganso gallina pavo avestruz emu cuervo urraca loro flamenco garza cigueña'),
('Herramientas','martillo alicate destornillador taladro sierra serrucho lima tenaza llave mazo cincel formon nivel regla metro escuadra cutter tijera torno cepillo'),
('Objetos de cocina','cuchara tenedor cuchillo cucharon olla sarten cazuela plato vaso taza bol colador rallador espatula batidora tostadora horno microondas nevera embudo'),
('Acciones deportivas','correr saltar nadar lanzar chutar pasar rematar regatear bloquear esquivar botar frenar acelerar girar pedalear remar patinar escalar marchar estirar')]
PROMPTS={
'author':['Inventad una excusa para llegar tarde.','Describe tu superpoder inútil.','¿Qué llevarías a una isla desierta?','Escribe un titular de periódico absurdo.'],
'absurd':['¿Qué no debería decir un piloto antes de despegar?','Inventa un nombre para un restaurante terrible.','¿Qué objeto sería el peor regalo de cumpleaños?','Escribe el lema de un villano incompetente.'],
'trial':['Se acusa a un personaje ficticio de robar la última croqueta. Presenta una defensa absurda.','Defiende a un robot acusado de quedarse dormido trabajando.','Argumenta por qué un dragón debería tener permiso de conducir.'],
'likely':['¿Quién sobreviviría mejor a una invasión de patos?','¿Quién improvisaría mejor un discurso?','¿Quién llegaría tarde a su propia fiesta?','¿Quién organizaría la mejor excursión?'],
'rank':['Vota al mejor improvisador.','Vota al mejor estratega.','Vota a quien mejor resolvería un misterio.','Vota a quien haría reír a todo el grupo.'],
'friends':['¿Cuál sería tu plan ideal para un sábado?','¿Qué comida elegirías para una cena?','¿Qué superpoder escogerías?','¿Qué juego llevarías a una isla?'],
'never':['Nunca he olvidado el nombre de alguien al saludar.','Nunca he enviado un mensaje al chat equivocado.','Nunca he cantado una canción inventándome la letra.','Nunca he perdido algo que tenía en la mano.','Nunca he llegado demasiado pronto a una cita.'],
'roulette':['Cuenta una anécdota graciosa, si te apetece.','Imita un sonido de animal.','Inventa una palabra y su definición.','Describe una película sin mencionar su título.','Haz un dibujo imaginario y que alguien lo adivine.'],
'mission':['Consigue que alguien diga «exactamente».','Haz que alguien mencione un animal.','Consigue que alguien diga un color.','Logra que alguien te pregunte la hora.','Introduce discretamente un refrán en la conversación.'],
'forbidden':['literalmente','vale','entonces','bueno','claro','pero','exactamente','ahora','cosa','sí','no','también']}
for _k,_items in {"likely":["¿Quién se perdería usando el GPS?","¿Quién organizaría mejor una excursión?","¿Quién ganaría un concurso de improvisación?","¿Quién adoptaría un perro que acaba de conocer?","¿Quién haría amigos en un viaje?","¿Quién olvidaría dónde dejó las llaves?","¿Quién sería mejor detective?","¿Quién construiría el mejor refugio en una isla?","¿Quién aprendería antes una canción?","¿Quién inventaría un negocio original?","¿Quién sería el primero en bailar?","¿Quién prepararía la mejor cena sorpresa?","¿Quién ganaría un concurso de preguntas?","¿Quién llevaría más equipaje del necesario?","¿Quién resolvería antes un escape room?","¿Quién se dormiría viendo una película?","¿Quién daría el mejor discurso?","¿Quién haría la mejor imitación?","¿Quién tendría más paciencia con un rompecabezas?","¿Quién cantaría en un karaoke?","¿Quién ganaría una competición de chistes?","¿Quién inventaría la solución más creativa?","¿Quién sería mejor guía turístico?","¿Quién coleccionaría objetos extraños?","¿Quién escribiría un libro?","¿Quién recordaría todos los cumpleaños?","¿Quién sería mejor presentador de televisión?","¿Quién improvisaría una comida con tres ingredientes?","¿Quién sería más puntual?","¿Quién montaría antes un mueble sin instrucciones?","¿Quién convencería al grupo de cambiar de plan?","¿Quién ganaría una partida de estrategia?","¿Quién haría las fotos más originales?","¿Quién terminaría un puzle de mil piezas?","¿Quién hablaría con un animal como si le entendiera?","¿Quién descubriría antes una pista oculta?"],"never":["Nunca he buscado las gafas mientras las llevaba puestas.","Nunca he abierto la nevera y olvidado qué buscaba.","Nunca he puesto la alarma para el día equivocado.","Nunca he montado algo sin leer las instrucciones.","Nunca he visto una película dos veces el mismo día.","Nunca he saludado a alguien pensando que era otra persona.","Nunca he tropezado sin ningún obstáculo.","Nunca he llevado una camiseta del revés por despiste.","Nunca he olvidado dónde había aparcado.","Nunca he perdido una partida por celebrar antes de tiempo.","Nunca he aprendido una frase en otro idioma por una película.","Nunca he hablado con un objeto que no funcionaba.","Nunca he preparado una receta sin medir ingredientes.","Nunca he olvidado por qué entré en una habitación.","Nunca he confundido dos palabras parecidas.","Nunca he confundido el mando con el móvil.","Nunca he dejado un puzle sin terminar.","Nunca he cantado en la ducha.","Nunca he escrito una lista y olvidado llevarla.","Nunca he contado el mismo chiste dos veces al mismo grupo.","Nunca he olvidado una contraseña recién creada.","Nunca he buscado el móvil mientras lo tenía en la mano.","Nunca he equivocado de puerta.","Nunca he inventado una palabra por error.","Nunca he reído en un momento de silencio.","Nunca he hecho una foto sin querer.","Nunca he olvidado cómo se llamaba una película.","Nunca he intentado abrir una puerta tirando en vez de empujando.","Nunca he llevado calcetines distintos sin querer.","Nunca he confundido el día de la semana."],"rank":["Vota a quien destaque contando historias.","Vota a quien destaque cocinando con lo que hay.","Vota a quien destaque organizando rutas.","Vota a quien destaque explicando juegos.","Vota a quien destaque resolviendo acertijos.","Vota a quien destaque trabajando en equipo.","Vota a quien destaque inventando películas.","Vota a quien destaque recordando detalles.","Vota a quien destaque decorando habitaciones.","Vota a quien destaque haciendo imitaciones.","Vota a quien destaque negociando tratos.","Vota a quien destaque haciendo presentaciones.","Vota a quien destaque eligiendo música.","Vota a quien destaque diseñando juegos.","Vota a quien destaque inventando historias.","Vota a quien destaque organizando picnics.","Vota a quien destaque orientándose en ciudades.","Vota a quien destaque dibujando de memoria.","Vota a quien destaque preparando sorpresas.","Vota a quien destaque resolviendo problemas bajo presión."],"friends":["¿Playa o montaña?","¿Qué mascota elegirías?","¿Qué estación prefieres?","¿Qué ciudad visitarías?","¿Dulce o salado?","¿Qué deporte aprenderías?","¿Qué instrumento tocarías?","¿Qué película volverías a ver?","¿Qué objeto llevarías de viaje?","¿Qué color elegirías para tu habitación?","¿Qué fruta elegirías para un batido?","¿Café o té?","¿Qué música prefieres?","¿Qué personaje de ficción elegirías como compañero?","¿Qué afición probarías un mes?","¿Qué invento crearías?","¿Madrugar o trasnochar?","¿Qué plato prepararías para compartir?","¿Qué animal llevarías a una aventura?","¿Qué lugar elegirías para vacaciones tranquilas?"],"author":["Inventa el peor nombre para una mascota.","Escribe un mensaje dentro de una botella.","Inventa una excusa para no recoger la habitación.","Describe un robot inútil.","Inventa un eslogan para vender una piedra.","¿Qué dirías a un pingüino parlante?","Escribe una frase para una película de aventuras.","Inventa un nombre de superhéroe basado en un objeto cotidiano.","¿Qué norma absurda pondrías en una ciudad imaginaria?","Escribe el título de tu autobiografía ficticia.","Inventa una contraseña graciosa para un castillo ficticio.","¿Qué llevaría un astronauta despistado al espacio?","Inventa un anuncio para un paraguas mágico.","Describe tu restaurante imaginario.","Inventa una celebración mundial.","Escribe un aviso para una puerta misteriosa.","Inventa una profesión del futuro.","Describe un invento imposible.","¿Qué dirías a un extraterrestre amistoso?","Inventa un lema para un equipo de exploradores."],"absurd":["¿Qué diría una tostadora parlante?","Inventa un deporte con calcetines.","¿Qué diría un gato en una entrevista de trabajo?","Inventa una asignatura absurda.","¿Cuál sería la peor función de un móvil?","Inventa un menú para gigantes.","¿Qué consejo daría un pez a un ciclista?","Inventa un nombre para una banda de patos.","¿Qué objeto sería el peor compañero de aventuras?","Inventa un premio que nadie querría ganar.","¿Qué diría un árbol parlante?","Inventa un anuncio para una almohada mágica.","¿Cuál sería la peor contraseña de un villano ficticio?","Inventa una palabra para un lunes lluvioso.","¿Qué objeto no debería aparecer en un concurso de cocina?","Inventa una excusa para un robot impuntual.","¿Cuál sería el peor nombre para una nave espacial?","Inventa un final inesperado para un cuento.","¿Qué le diría una montaña a un ascensor?","Inventa una competición para tortugas impacientes."],"trial":["Defiende a una tostadora acusada de quemar el desayuno.","Defiende a un gato acusado de ocupar todos los sillones.","Defiende a un pingüino acusado de robar una bufanda.","Defiende a un reloj acusado de llegar tarde.","Defiende a una nube acusada de estropear un picnic.","Defiende a un mago acusado de perder su sombrero.","Defiende a un robot acusado de ordenar demasiado.","Defiende a un loro acusado de copiar discursos.","Defiende a un fantasma acusado de hacer ruido.","Defiende a una bicicleta acusada de no subir una cuesta.","Defiende a un dragón acusado de tostar demasiado el pan.","Defiende a un detective acusado de esconder las pistas.","Defiende a un árbol acusado de perder sus hojas.","Defiende a un espejo acusado de copiar a todo el mundo.","Defiende a un astronauta acusado de olvidar su merienda."],"roulette":["Dibuja un animal en el aire.","Describe una fruta sin nombrarla.","Inventa un eslogan para un equipo imaginario.","Di tres cosas que llevarías a Marte.","Cuenta un chiste apto para todos.","Describe una profesión sin nombrarla.","Inventa un saludo extraterrestre.","Imita un instrumento musical.","Di tres palabras que empiecen por M.","Inventa un personaje de cuento.","Describe una canción sin cantarla.","Haz una pregunta de cultura general.","Inventa una ciudad fantástica.","Di tres usos imaginarios de una cuchara.","Cuenta una historia de diez palabras.","Inventa un anuncio para un objeto cotidiano.","Describe una película con tres palabras.","Propón una pregunta divertida.","Inventa una receta para un dragón vegetariano."],"mission":["Consigue que alguien diga «fantástico».","Consigue que alguien mencione un instrumento musical.","Haz que alguien te pregunte qué estás haciendo.","Consigue que alguien nombre una ciudad.","Haz que dos personas se pongan de acuerdo sobre un tema cotidiano.","Consigue que alguien recomiende una película.","Haz que alguien diga el nombre de una fruta.","Consigue que alguien mencione un deporte.","Haz que alguien te cuente un chiste.","Consigue que alguien diga «imposible».","Haz que alguien nombre una estación.","Consigue que alguien te pregunte por una afición.","Haz que alguien utilice un refrán.","Consigue que alguien mencione una mascota.","Haz que alguien recomiende una canción.","Consigue que alguien diga «curioso».","Haz que alguien nombre un planeta.","Consigue que alguien mencione una prenda de ropa.","Haz que alguien explique una regla de un juego.","Consigue que alguien diga «sorpresa».","Haz que alguien hable de un viaje.","Consigue que alguien diga «genial».","Haz que alguien nombre un objeto de cocina.","Consigue que alguien te pregunte por una comida.","Haz que alguien mencione un personaje ficticio.","Consigue que alguien diga «interesante».","Haz que alguien proponga un juego.","Consigue que alguien mencione una profesión.","Haz que alguien diga «perfecto».","Consigue que alguien describa su plan para el fin de semana."],"forbidden":["quizá","verdad","nunca","siempre","mucho","poco","hacer","tener","decir","ver","saber","creo","pienso","genial","perfecto","normal","igual","mejor","clase","juego","gente","tiempo","casa","día","noche","amigo","ahí","aquí","vamos","venga","pues","mira","oye","nada","todo","algo","cómo","cuando","porque"]}.items():PROMPTS[_k].extend(_items)
# Contenido adicional, apto para aula; modo amigos añade humor romántico inocente.
for _k,_items in {"author":["Escribe el primer mensaje de un extraterrestre que acaba de descubrir el WiFi.","Inventa el epitafio de un móvil al 1 % de batería.","¿Qué diría una croqueta si pudiera hablar?","Inventa una reseña de una escoba que no sabe barrer.","Escribe una declaración de amor a una patata.","Inventa un titular sobre una guerra entre calcetines.","¿Qué pone en el cartel de una tienda para fantasmas?","Escribe un anuncio para vender aire de lujo.","Inventa una ley del reino de los pingüinos.","Describe el currículum de un dragón en paro.","Escribe el nombre de una secta de tostadoras.","¿Qué consejo daría un cactus a un oso de peluche?","Inventa un rumor sobre la Luna.","Escribe la última frase de un detective que descubre que el culpable es un queso.","Inventa una contraseña que nadie querría usar.","¿Qué dice el manual de instrucciones de un amigo despistado?"],"absurd":["¿Qué sería lo peor que podría aparecer en una máquina expendedora?","¿Cómo se llamaría una academia para villanos torpes?","Inventa una aplicación para resolver un problema inexistente.","¿Qué no debería decir un dentista mientras trabaja?","¿Qué sonido haría un dinosaurio si tuviera hipo?","¿Qué superpoder sería inútil un lunes?","¿Qué diría un árbitro que no sabe las reglas?","Inventa el nombre de una película de terror sobre un táper.","¿Cuál sería la peor frase para abrir una entrevista de trabajo?","¿Cómo convencerías a un extraterrestre de que las croquetas son dinero?","¿Qué excusa daría un fantasma para no atravesar una pared?","¿Cuál sería el eslogan de un gimnasio para caracoles?","¿Qué asignatura aprobaría un gato sin estudiar?","¿Qué pediría un vampiro en una heladería?","Inventa una profesión que debería durar exactamente un minuto.","¿Qué anunciaría una aspiradora en su campaña electoral?","¿Qué objeto sería el peor compañero de piso?","Inventa una noticia absurda que incluya una cabra y un ascensor."],"trial":["Un pingüino reclama derechos de autor sobre el hielo. Defiéndelo.","Una tostadora acusa al pan de entrar sin permiso. Presenta alegaciones.","Un fantasma reclama que le devuelvan su sombra. Defiende su causa.","Un gato ha ocupado el trono del rey. Justifica su coronación.","Un dragón demanda a un bombero por competencia desleal. Defiéndelo.","Una silla exige vacaciones por exceso de trabajo. Argumenta su petición.","Un extraterrestre se niega a pagar por aparcar su platillo. Defiéndelo.","Un reloj ha llegado tarde a su propio juicio. Inventa su coartada.","Un caracol está acusado de exceso de velocidad. Presenta su defensa.","Una escoba exige ser nombrada directora de un aeropuerto.","Una gallina está acusada de poner huevos con publicidad. Defiéndela.","Un mago convirtió accidentalmente el castillo en gelatina. Presenta una defensa.","Un robot reclama que los humanos copian su forma de bailar.","Una patata se niega a participar en una tortilla. Defiéndela."],"likely":["¿Quién acabaría de alcalde de un pueblo de cabras?","¿Quién negociaría con una máquina expendedora?","¿Quién llevaría una maleta a una excursión de una hora?","¿Quién ganaría un juicio defendiendo a una tostadora?","¿Quién se haría amigo del jefe final en vez de combatirlo?","¿Quién sobreviviría a un apocalipsis de palomas?","¿Quién se presentaría a un concurso sin saber de qué trata?","¿Quién tendría un plan B que necesitase otro plan B?","¿Quién convencería a un dragón de compartir su tesoro?","¿Quién montaría un negocio vendiendo piedras con nombres?","¿Quién sería el detective más dramático del mundo?","¿Quién encontraría una excusa para llegar tarde a un partido online?","¿Quién elegiría el peor disfraz y aun así ganaría?","¿Quién sería capaz de perderse en un pasillo recto?","¿Quién terminaría organizando el cumpleaños de un desconocido?","¿Quién improvisaría el mejor discurso para una croqueta?","¿Quién pediría indicaciones a una estatua?","¿Quién inventaría una palabra y conseguiría que todos la usasen?"],"never":["Nunca he dicho «ya voy» sin haber empezado a moverme.","Nunca he discutido con un GPS.","Nunca he intentado desenredar unos auriculares y empeorado todo.","Nunca he fingido entender las instrucciones de un juego.","Nunca he culpado a un objeto de algo que hice yo.","Nunca he celebrado una victoria que todavía no había conseguido.","Nunca he llamado por otro nombre a una mascota.","Nunca he hecho una reverencia después de tropezar.","Nunca he dicho «última partida» y jugado otra.","Nunca he saludado a un maniquí por error.","Nunca he intentado apagar un aparato con el mando de otro.","Nunca he inventado una explicación absurda para un ruido.","Nunca he leído una palabra mal y seguido como si nada.","Nunca he abierto una aplicación y olvidado para qué.","Nunca he aplaudido antes de que terminara algo.","Nunca he entrado en una habitación y saludado a una pantalla."],"friends":["¿Qué objeto cotidiano convertirías en arma imaginaria contra un dragón?","¿Qué animal contratarías como secretario?","¿Qué nombre pondrías a una nave espacial?","¿Qué comida prohibirías en tu reino ficticio?","¿Qué personaje de ficción elegirías como compañero de piso?","¿Qué harías si te nombraran alcalde de Marte?","¿Qué invento absurdo comprarías por un euro?","¿Qué canción sonaría al entrar tú en una taberna medieval?","¿Qué habilidad inútil dominarías a la perfección?","¿Qué tres cosas llevarías a una fiesta en la Luna?","¿Qué mascota fantástica tendrías?","¿Qué objeto esconderías en un museo de cosas absurdas?","¿Qué premio ridículo te gustaría ganar?","¿Qué profesión tendría tu versión de un universo paralelo?"],"rank":["Vota a quien mejor interpretaría a un rey que no sabe leer su discurso.","Vota a quien mejor vendería un paraguas en el desierto.","Vota a quien improvisaría la mejor coartada ficticia.","Vota a quien sería el mejor narrador de una película de patatas.","Vota a quien podría organizar una misión de rescate de un peluche.","Vota a quien haría el mejor anuncio de una piedra.","Vota a quien diseñaría el villano más divertido.","Vota a quien negociaría mejor con un gnomo.","Vota a quien elegiría el nombre más original para un equipo.","Vota a quien explicaría mejor un invento imposible."],"roulette":["Interpreta durante veinte segundos a un rey que acaba de perder su corona.","Vende un objeto corriente como si fuera un tesoro legendario.","Improvisa un parte meteorológico para el planeta de las croquetas.","Haz una imitación de un robot que aprende a bailar.","Narra una carrera entre dos caracoles como si fuera una final olímpica.","Explica cómo funciona una nevera a un extraterrestre.","Inventa un hechizo y explica su efecto absurdo.","Representa sin hablar a un pingüino que busca un taxi.","Cuenta una hazaña inventada en diez segundos.","Haz un anuncio de un lápiz indestructible.","Crea un apodo épico para un objeto cercano.","Describe una tostadora sin usar las palabras pan ni calor.","Inventa un refrán sobre el queso.","Dirige una orquesta imaginaria durante diez segundos.","Inventa una explicación de por qué desaparecen los calcetines.","Haz de guía turístico de una habitación como si fuera un palacio."],"mission":["Consigue que alguien diga «croqueta» sin pronunciarla tú.","Logra que alguien te pregunte si estás hablando en serio.","Consigue que alguien proponga un nombre para un dragón.","Haz que alguien diga un refrán que incluya un animal.","Consigue que dos personas choquen los cinco voluntariamente.","Logra que alguien imite un animal.","Consigue que alguien pronuncie «tostadora».","Haz que alguien invente un nombre para una isla.","Logra que alguien diga «eso no tiene sentido».","Consigue que alguien te explique para qué sirve una cuchara.","Haz que alguien mencione un superpoder.","Consigue que alguien te recomiende una película de fantasía.","Haz que alguien diga «depende» dos veces en conversaciones distintas.","Consigue que alguien te pregunte por una historia inventada.","Logra que alguien proponga una palabra absurda.","Consigue que alguien nombre tres animales distintos."],"forbidden":["obviamente","depende","en serio","tranquilo","total","literal","seguro","anda","imposible","curioso","ojalá","exacto","supongo","imagina","sinceramente","ostras","increíble","espera","fácil","difícil","tío","colega","rollo","plan","claro que sí","qué va","a ver","por ejemplo"]}.items():PROMPTS[_k].extend(_items)
FRIEND_PROMPTS={"likely":["¿Quién convertiría una cita romántica en una entrevista de trabajo?","¿Quién ensayaría un mensaje coqueto con su gato?","¿Quién se enamoraría del personaje secundario más raro de una película?","¿Quién usaría una frase de ligue de hace cien años?","¿Quién montaría una cita ficticia con velas y patatas fritas?","¿Quién confundiría una indirecta romántica con instrucciones de montaje?"],"never":["Nunca he inventado una excusa para evitar una cita incómoda.","Nunca he ensayado una frase de ligue delante del espejo.","Nunca he interpretado mal un cumplido.","Nunca he escrito un mensaje romántico y lo he borrado antes de enviarlo.","Nunca he tenido un flechazo por un personaje de ficción.","Nunca he dicho algo gracioso sin querer intentando ligar."],"absurd":["Inventa la peor frase de ligue para un vampiro.","Escribe un anuncio de citas para un dragón con miedo al fuego.","¿Qué doble sentido inocente podría tener «tengo una llave»?","Inventa una excusa disparatada para una cita con un robot."],"author":["Escribe una carta de amor entre una clavija y un enchufe.","Inventa un piropo que solo entendería un fontanero.","Escribe un mensaje misterioso de una cita entre dos fantasmas."],"roulette":["Improvisa un piropo a una silla como si fuera tu amor imposible.","Representa una cita entre un mago y una tostadora.","Inventa una frase con doble sentido inocente usando «banco».","Haz un discurso romántico dedicado a una pizza."],"friends":["¿Qué frase de ligue absurda inventarías para un extraterrestre?","¿Con qué personaje ficticio tendrías una cita cómica?","¿Qué título tendría una comedia romántica sobre tu grupo?"],"trial":["Una tostadora demanda a su cita por dejarla plantada. Defiéndela.","Un vampiro está acusado de arruinar una cita por pedir ajo. Defiéndelo."],"mission":["Consigue que alguien invente una frase de ligue absurda para una patata.","Logra que alguien diga «menuda indirecta» en una conversación natural."],"rank":["Vota a quien escribiría la mejor comedia romántica absurda.","Vota a quien improvisaría el piropo más original a un objeto."]}
def prompt_pool(r,g):
 return PROMPTS[g]+(FRIEND_PROMPTS.get(g,[]) if r.get('tone')=='friends' else [])
WORDS.extend([tuple(x) for x in [["banco","silla"],["llave","cerradura"],["pila","batería"],["gato","ratón"],["ratón","teclado"],["cola","fila"],["sierra","montaña"],["copa","trofeo"],["planta","edificio"],["vela","barco"],["carta","sobre"],["ojo","aguja"],["muñeca","juguete"],["pico","pala"],["radio","antena"],["fuente","agua"],["capital","dinero"],["cura","médico"],["vino","bebida"],["nada","vacío"],["mono","simio"],["potro","caballo"],["chorizo","salchicha"],["taco","tortilla"],["pasta","dinero"],["tortilla","huevo"],["sal","pimienta"],["lima","limón"],["lima","herramienta"],["mango","fruta"],["mango","cuchillo"],["coco","cerebro"],["pera","manzana"],["cabra","cabrito"],["pulpo","calamar"],["pingüino","avestruz"],["dragón","unicornio"],["duende","gnomo"],["fantasma","zombi"],["bruja","mago"],["croqueta","albóndiga"],["calcetín","zapatilla"],["bigote","barba"],["peluca","sombrero"],["pirata","corsario"],["payaso","mimo"],["momia","esqueleto"],["tostadora","batidora"],["escoba","aspiradora"],["patata","boniato"],["queso","yogur"],["chicle","caramelo"],["cactus","rosal"],["caracol","babosa"],["tortuga","liebre"],["paloma","gaviota"],["mosquito","mosca"],["cangrejo","langosta"],["burro","mula"],["hipopótamo","rinoceronte"],["jirafa","elefante"],["pijama","albornoz"],["paraguas","sombrilla"],["táper","fiambrera"],["chupete","biberón"],["trono","taburete"],["corona","tiara"],["espada","sable"],["escudo","armadura"],["castillo","palacio"],["mazmorra","cueva"],["taberna","posada"],["poción","brebaje"],["hechizo","conjuro"],["tesoro","botín"],["alfombra","moqueta"],["colchón","almohada"],["cocodrilo","caimán"],["avestruz","emú"],["medusa","anémona"],["sirena","alarma"],["bomba","motor"],["gancho","anzuelo"],["trompa","nariz"],["polo","helado"],["banda","orquesta"],["tambor","bombo"],["piano","órgano"],["laúd","guitarra"],["corchea","negra"],["motor","turbina"],["biela","pistón"],["embrague","freno"],["volante","timón"],["rueda","llanta"],["novela","cuento"],["quijote","principito"],["libro","revista"],["marco","cuadro"],["tinta","tóner"],["pluma","bolígrafo"],["flecha","cursor"],["nube","servidor"],["virus","bacteria"],["red","malla"],["puerto","muelle"],["cámara","objetivo"],["lente","cristal"],["código","clave"],["mouse","ratón"],["ping","latencia"],["batería","tambor"],["pelota","balón"],["raqueta","pala"],["portería","canasta"],["arco","flecha"],["zapatilla","sandalia"],["camello","dromedario"],["ensalada","gazpacho"],["flan","natillas"],["mermelada","miel"],["champiñón","seta"],["tiburón","delfín"],["canguro","koala"],["panda","mapache"],["pulsera","reloj"],["bucle","nudo"],["volcán","géiser"],["satélite","cometa"],["meteorito","asteroide"],["carnaval","disfraz"],["tormenta","huracán"],["grifo","manguera"],["candado","cerrojo"]]])
EXTRA_GROUPS.extend([["croqueta","albóndiga","empanadilla","buñuelo"],["dragón","unicornio","fénix","grifo"],["bruja","mago","hechicero","nigromante"],["pirata","corsario","bucanero","filibustero"],["pingüino","avestruz","emú","kiwi"],["cactus","aloe","agave","euforbia"],["tostadora","batidora","licuadora","freidora"],["bigote","barba","perilla","patillas"],["peluca","boina","sombrero","gorra"],["bufón","payaso","mimo","malabarista"],["castillo","palacio","fortaleza","alcázar"],["mazmorra","calabozo","celda","prisión"],["esqueleto","momia","fantasma","zombi"],["espada","sable","estoque","florete"],["redonda","blanca","negra","corchea"],["rock","jazz","reggae","salsa"],["quijote","ulises","principito","lazarillo"],["prólogo","epílogo","índice","apéndice"],["biela","pistón","cigüeñal","válvula"],["gasolina","diésel","queroseno","etanol"],["pizarra","tiza","borrador","rotulador"],["sombrilla","toalla","bañador","chanclas"],["ladrar","maullar","relinchar","mugir"],["sapo","rana","salamandra","tritón"],["manzana","pera","ciruela","melocotón"],["café","cacao","té","mate"],["queso","yogur","nata","mantequilla"],["dado","ficha","tablero","peón"],["alfil","torre","caballo","reina"],["truco","magia","ilusión","prestidigitación"],["papel","cartón","cartulina","pergamino"],["linux","windows","android","macos"],["megabyte","gigabyte","terabyte","petabyte"],["voltio","amperio","ohmio","vatio"],["muñeca","codo","rodilla","tobillo"],["destornillador","alicate","martillo","serrucho"],["goma","silicona","plástico","caucho"],["moto","coche","camión","autobús"],["tren","tranvía","metro","funicular"],["barco","canoa","piragua","kayak"],["avión","helicóptero","avioneta","planeador"],["tiburón","delfín","ballena","orca"],["gamba","langostino","cangrejo","bogavante"],["tarántula","escorpión","garrapata","ácaro"],["pimienta","comino","orégano","canela"],["llave","candado","cerrojo","cerradura"],["marco","cristal","persiana","alféizar"],["foco","bombilla","lámpara","farola"],["polo","helado","sorbete","granizado"],["circo","teatro","cine","auditorio"]])
BOMBS.extend([tuple(x) for x in [["Criaturas fantásticas","dragón unicornio fénix grifo duende hada elfo orco troll ogro sirena centauro minotauro kraken basilisco quimera gnomo cíclope pegaso"],["Palabras con varios significados","banco gato ratón planta sierra copa vela carta cola pico muñeca radio fuente capital cura manga mango lima mono polo banda puerto red nube virus casco hoja pluma llave paso"],["Instrumentos y percusión","guitarra piano laúd violín arpa flauta oboe clarinete trompeta trombón saxofón tambor bombo caja platillo triángulo xilófono maraca pandereta acordeón órgano"],["Comidas de fiesta","croqueta pizza empanada tortilla patata aceituna queso bocadillo canapé albóndiga nacho patatas chocolate tarta flan galleta helado bizcocho churro"],["Objetos para disfrazarse","peluca máscara capa sombrero antifaz corona tiara bigote barba guante bota túnica chaleco pañuelo careta casco diadema armadura"],["Objetos de una mazmorra ficticia","llave candado cofre antorcha cadena piedra puerta mapa escalera reja cuerda escudo casco tesoro pergamino poción cristal gema"],["Cosas de una playa","arena agua mar ola toalla sombrilla bañador chancla crema protector socorrista concha roca alga gaviota nevera cubo pala flotador"],["Partes de un motor térmico","pistón biela cigüeñal válvula bujía culata bloque cilindro cárter volante inyector colector árbol correa cadena junta filtro bomba"],["Objetos de una biblioteca","libro novela revista estante mesa silla ficha marcapáginas lápiz papel ordenador catálogo diccionario enciclopedia atlas cuaderno"],["Palabras que empiezan por Ñ","ñandú ñame ñu ñoño ñora ñapa ñaque ñoñez ñoclo ñandutí"],["Animales con cuatro patas","perro gato caballo vaca oveja cabra león tigre elefante jirafa burro mula cebra lobo zorro oso conejo tortuga cocodrilo hipopótamo"],["Cosas de una taberna de fantasía","mesa silla banco jarra vaso plato cuchara pan queso sopa chimenea vela lámpara barril mantel taburete puerta ventana laúd"]]])
ESCAPE.extend([tuple(x) for x in [["Me llamas para abrir una puerta y también puedo cerrar el agua. ¿Qué soy?","llave"],["Tengo dientes, pero no muerdo; ordeno el pelo. ¿Qué soy?","peine"],["Tengo teclas y no abro cerraduras; soy un instrumento de 88 teclas en su versión estándar. ¿Qué soy?","piano"],["Puedo estar en un parque o guardar dinero. ¿Qué soy?","banco"],["Soy un animal y también sirvo para mover el cursor. ¿Qué soy?","ratón"],["Me encienden para iluminar y también puedo impulsar un barco. ¿Qué soy?","vela"],["Puedo crecer en una maceta o ser un piso de un edificio. ¿Qué soy?","planta"],["Soy un instrumento y también almaceno energía eléctrica. ¿Qué soy?","batería"],["Tengo agujas y doy la hora, pero no coso. ¿Qué soy?","reloj"],["Tengo hojas y no soy un árbol; puedes leerme. ¿Qué soy?","libro"],["Tengo corona y escamas; soy una fruta tropical. ¿Qué soy?","piña"],["Me llevo a la playa y doy sombra. ¿Qué soy?","sombrilla"],["Soy el número de patas de tres arañas. Introduce el código.","24"],["Dos dragones tienen tres cofres cada uno y cada cofre tiene cinco monedas. ¿Cuántas monedas hay?","30"],["Un mago tenía 40 pociones y regaló 13. ¿Cuántas conserva?","27"],["Un caracol recorre 4 metros al día. ¿Cuántos metros recorre en 7 días?","28"]]])
for _k,_items in {"tech":[["¿Qué tecla suele borrar el carácter a la izquierda del cursor?",["Retroceso","Escape","Mayúsculas","La de pedir perdón"],0],["Si un ratón de ordenador no tiene cola, ¿cómo suele conectarse?",["Inalámbricamente","Por HDMI","Con gasolina","Por telepatía"],0],["¿Qué significa que un programa se ha colgado?",["No responde","Está en una percha","Ha ganado un premio","Ha cambiado de idioma"],0],["¿Qué comando de Linux muestra el directorio actual?",["pwd","ls","cd","abracadabra"],0]],"electric":[["Si un circuito abierto tiene una pila ideal y una lámpara, ¿qué ocurre?",["No circula corriente","La lámpara hace magia","La pila se multiplica","La resistencia se vuelve azul"],0],["¿Qué se mide en ohmios?",["Resistencia","Temperatura","Velocidad","Paciencia del electricista"],0],["¿Qué elemento abre o cierra un circuito?",["Interruptor","Altavoz","Brújula","Varita mágica"],0]],"math":[["Si tienes tres croquetas y te comes dos, ¿cuántas te quedan sin comer?",["1","2","3","Las que sueñes"],0],["Un dragón tiene dos alas. ¿Cuántas alas tienen seis dragones iguales?",["12","8","6","36"],0],["¿Cuánto es 2 + 2 × 3?",["8","12","10","El resultado depende del dragón"],0],["Un fantasma tiene 20 monedas y pierde el 25 %. ¿Cuántas conserva?",["15","5","10","25"],0]],"science":[["¿Qué animal es un anfibio?",["Rana","Cocodrilo","Delfín","Tostadora"],0],["¿Qué necesitan las plantas para realizar la fotosíntesis?",["Luz","WiFi","Gasolina","Una contraseña"],0],["¿Qué parte del cuerpo humano late normalmente?",["Corazón","Rodilla","Pelo","Calcetín"],0],["¿Cuál de estos animales tiene ocho patas?",["Araña","Mosca","Gato","Gallina"],0]],"geo":[["¿En qué país se encuentra la ciudad de Oporto?",["Portugal","España","Italia","Mordor"],0],["¿Qué océano separa Europa de gran parte de América?",["Atlántico","Pacífico","Índico","Océano de croquetas"],0],["¿Cuál es la capital de Italia?",["Roma","Milán","Nápoles","Pizza"],0]],"history":[["¿En qué año llegó Colón a América en su primer viaje?",["1492","1789","1969","Cuando se inventó el GPS"],0],["¿Qué civilización construyó las pirámides de Guiza?",["Egipcia antigua","Vikinga","Romana","Los gnomos"],0],["¿Qué invento se asocia a Gutenberg en Europa?",["Imprenta de tipos móviles","Teléfono","Radio","Máquina de hacer memes"],0]],"sports":[["¿Cuántos jugadores de un equipo de fútbol pueden estar en el campo al comenzar un partido reglamentario?",["11","7","5","Los que quepan"],0],["¿Qué deporte utiliza una canasta?",["Baloncesto","Tenis","Natación","Ajedrez"],0],["¿Qué pieza de ajedrez se desplaza en forma de L?",["Caballo","Torre","Alfil","Dragón"],0],["¿Qué deporte se juega lanzando una pelota con la mano hacia una portería?",["Balonmano","Golf","Esquí","Parchís"],0]],"culture":[["¿Quién escribió Don Quijote?",["Miguel de Cervantes","Federico García Lorca","Pablo Neruda","El propio caballo"],0],["¿Qué instrumento tiene normalmente 88 teclas en su versión de piano acústico moderno estándar?",["Piano","Laúd","Tambor","Triángulo"],0],["¿Qué significa «banco de peces»?",["Grupo de peces","Entidad financiera submarina","Silla acuática","Un pez con dinero"],0],["¿Qué palabra puede nombrar un animal y un dispositivo informático?",["Ratón","Guitarra","Sillón","Tostadora"],0],["¿Qué palabra puede referirse a un vegetal o a un piso de un edificio?",["Planta","Piedra","Puerta","Pájaro"],0],["¿Qué palabra puede referirse a un recipiente para beber o a un trofeo?",["Copa","Sierra","Pico","Banco"],0],["¿Qué figura musical suele valer la mitad de una negra?",["Corchea","Blanca","Redonda","Croqueta"],0],["¿Qué palabra puede referirse a una herramienta de corte y a una cordillera?",["Sierra","Lima","Pila","Gato"],0]]}.items():QUIZ_BANK[_k].extend(_items)
WOLF_SCENES=[
 'En el pueblo de las croquetas desaparecen los panes. El lobo elige una víctima.',
 'La aldea de los magos torpes se queda a oscuras. El lobo elige una víctima.',
 'En la villa de los calcetines perdidos todos duermen. El lobo elige una víctima.',
 'La luna ilumina el castillo de los pingüinos. El lobo elige una víctima.',
 'En el reino de los caracoles veloces llega la noche. El lobo elige una víctima.',
 'Los habitantes de la aldea de las tostadoras cierran las ventanas. El lobo elige una víctima.',
 'Noche en el puerto de los piratas despistados. El lobo elige una víctima.',
 'La taberna del dragón cierra sus puertas. El lobo elige una víctima.']
BETRAY_SCENES=[
 'El rey ofrece una croqueta legendaria. Negociad alianzas antes de decidir en secreto.',
 'Sois piratas ante un cofre misterioso. Prometed repartir el botín o traicionad en secreto.',
 'Una empresa de tostadoras ofrece un contrato imposible. Negociad; luego decidid en secreto.',
 'Un dragón os pide custodiar su tesoro. Acordad un plan antes de elegir cooperar o traicionar.',
 'Una nave de gnomos tiene una última plaza de honor. Negociad y después decidid en secreto.',
 'Un mago promete un premio si confiáis entre vosotros. ¿Podéis fiaros de las promesas?']
def require(ok,msg):
 if not ok: raise ValueError(msg)
def norm(x):return ''.join(c for c in unicodedata.normalize('NFD',str(x).strip().lower()) if unicodedata.category(c)!='Mn')
def key():return secrets.token_urlsafe(24)
def now():return time.time()
def clean(x,n=160):return str(x).strip()[:n]
def admin(token):return token in ADMINS and ADMINS[token]>now()
def score(r,p,n):r['players'][p]['points']=round(r['players'][p]['points']+n,1)
def people(r,alive=False):return [p for p,v in r['players'].items() if not alive or v.get('alive',True)]
def summary(r):return dict(code=r['code'],game=r['game'],category=r['category'],stage=r['stage'],round=r['round'],players=[dict(name=v['name'],points=v['points']) for v in r['players'].values()])
def catalog():return [dict(id=k,category=v[0],name=v[1],kind=v[2]) for k,v in CATALOG.items()]
def prune():
 for t,e in list(ADMINS.items()):
  if e<now():del ADMINS[t]
 for c,r in list(ROOMS.items()):
  if now()-r['last']>7200 and not (r.get('kind')=='mission' and r['stage'] in ('play','result')):close(r)
def close(r):
 ARCHIVE.append(summary(r));del ARCHIVE[:-60]
 for t,c in list(TOKENS.items()):
  if c==r['code']:del TOKENS[t]
 ROOMS.pop(r['code'],None)
def room(token):
 c=TOKENS.get(token);require(c in ROOMS,'Sala cerrada o sesión caducada.');r=ROOMS[c];r['last']=now();tick(r);return r
def ishost(r,t):return t==r['host'] or admin(t)
def create(data,reserved=None):
 g=data.get('game');require(g in CATALOG,'Juego no válido.')
 c,n,k=CATALOG[g];plan=data.get('plan',[])
 if k=='tournament':
  if g=='devil':plan=['quiz','impostor','connections','betray','bomb']
  require(isinstance(plan,list) and 1<=len(plan)<=12 and all(x in CATALOG and CATALOG[x][2] not in ('tournament','wolf','codesecret') for x in plan),'Selecciona de 1 a 12 pruebas.')
  if any(CATALOG[x][0]=='fiesta' for x in plan):c='fiesta'
 else:plan=[g]
 code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
 while code in ROOMS or code in (reserved or {}):code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
 host=key()
 rounds=1 if k in ('mission','codesecret') else max(1,min(12,int(data.get('rounds',5))))
 promptmode=data.get('promptMode','auto');require(promptmode in ('auto','choose'),'Modo de preguntas inválido.')
 tone=data.get('tone','mixed');require(tone in ('mixed','friends'),'Estilo no válido.')
 quizcat=data.get('quizCategory','mix');require(quizcat in QUIZ_CATEGORIES,'Categoría no válida.')
 custom=clean(data.get('custom',''),6000).splitlines()
 if any(CATALOG[x][2] in ('quiz','battle','auction') for x in plan):
  needed=rounds if k!='tournament' else sum(CATALOG[x][2] in ('quiz','battle','auction') for x in plan)
  require(len({norm(q[0]) for q in quiz_pool(quizcat,custom)})>=needed,'No hay suficientes preguntas distintas para las rondas elegidas.')
 r=dict(code=code,host=host,game=g,category=c,plan=plan,rounds=rounds if k!='tournament' else len(plan),initialRounds=rounds if k!='tournament' else len(plan),quizCategory=quizcat,promptMode=promptmode,tone=tone,decks={},matchDecks={},match=1,players={},stage='lobby',round=0,last=now(),locked=False,seconds=max(15,min(120,int(data.get('seconds',40)))),auto=data.get('auto',True) is not False,resultSeconds=8,custom=[clean(x) for x in custom if x.strip()],result='',deadline=0,sub={},choices=[],question='',private={},votes={},solved={},used=[],current=g)
 ROOMS[code]=r;TOKENS[host]=code;return dict(code=code,token=host)
def reset_phase(r,stage,seconds=None):
 r.update(stage=stage,sub={},deadline=now()+(seconds or r['seconds']),result='')
def start_round(r):
 r['round']+=1
 if r['round']>r['rounds']:
  r.update(stage='finish',deadline=0,result='Torneo o partida finalizada.',round=r['rounds'],private={},claims=[]);return
 g=r['plan'][(r['round']-1)%len(r['plan'])];k=CATALOG[g][2];r.update(current=g,kind=k,private={},choices=[],question='',sub={},votes={},result='',solved={},used=[],claims=[],verified=[],chat=[],decisions=[])
 reset_phase(r,'play')
 i=r['round']-1;ps=people(r)
 custom=r['custom']
 if k=='codesecret':
  words=[]
  for _ in range(25):words.append(draw(r,'codesecret',[w for w in CS_WORDS if not any(codigo_secreto.same_word(w,x) for x in words)],codigo_secreto.norm))
  codigo_secreto.start(r,words)
 elif k in ('quiz','battle','auction'):
  pool=quiz_pool(r['quizCategory'],custom);q,opts,answer=draw(r,'quiz',pool,lambda x:norm(x[0]));order=list(range(len(opts)));random.shuffle(order);r.update(question=q,choices=[opts[j] for j in order],answer=order.index(answer))
 elif k=='escape':
  q,a=draw(r,'escape',ESCAPE+ESCAPE_GENERATED);r.update(question=q,answer=a)
 elif k=='connections':
  pool=[g for board in SETS for g in board]+EXTRA_GROUPS;groups=[];usedwords=set()
  for _ in range(4):
   g=draw(r,'groups',[g for g in pool if not usedwords.intersection(map(norm,g))],lambda x:'|'.join(sorted(map(norm,x))));groups.append(g);usedwords.update(map(norm,g))
  words=sum(groups,[]);random.shuffle(words);r.update(question='Forma cuatro grupos de cuatro palabras. +2 por grupo, y +3/+2/+1 a los tres primeros en completar el tablero.',choices=words,groups=groups,deadline=now()+max(60,r['seconds']))
  r['solved']={p:[] for p in ps};r['completed']=[]
 elif k=='impostor':
  pair=draw(r,'impostorWords',WORDS);a,b=random.sample(pair,2);spy=draw(r,'spy',ps);order=ps[:];random.shuffle(order);r.update(spy=spy,secret=a,clueOrder=order,clueIndex=0,texts={},active=order[0],question=('Por turnos: escribe una pista de una sola palabra. Las pistas se revelarán juntas al votar y se pueden repetir.' if g=='infiltrado' else 'Por turnos: da una pista de una sola palabra. Escucha las pistas anteriores.'),deadline=now()+min(30,r['seconds']))
  r['private']={p:('Eres el impostor. No tienes palabra.' if g=='impostor' else '¡Eres el infiltrado! No tienes palabra secreta. Improvisa una pista e intenta pasar desapercibido. Las pistas se revelarán al votar.') if p==spy else 'Tu palabra: '+a for p in ps}
 elif k=='bomb':
  q,words=draw(r,'bomb',BOMBS);r.update(question='Categoría: '+q+' · +1 por palabra válida; −2 si repites, pasas o se agota el tiempo.',valid=words.split(),active=draw(r,'bombPlayer',ps),deadline=now()+min(12,r['seconds']),passed=0)
 elif k=='wolf':
  if i==0:
   for v in r['players'].values():v['alive']=True
   wolf=draw(r,'wolf',ps);r['wolf']=wolf
  r['private']={p:('Eres el lobo' if p==r['wolf'] else 'Eres aldeano') for p in ps}
  r.update(stage='night',question=draw(r,'wolfScene',WOLF_SCENES),deadline=now()+r['seconds'])
 elif k=='betray':
  r.update(stage='negotiate',question=draw(r,'betrayScene',BETRAY_SCENES),choices=[],chat=[],deadline=now()+r['seconds'])
 elif k=='mission':
  tasks=prompt_pool(r,g);r['private']={p:draw(r,'mission:'+g,tasks) for p in ps}
  r.update(question=('Evita pronunciar tu palabra durante la reunión.' if g=='forbidden' else 'Cumple tu misión sin que los demás la descubran.')+' No hay límite de tiempo. Puedes comunicar tu estado; solo el organizador termina la prueba.',choices=['Cumplida','Aún no / paso'],deadline=0,verified=[])
 elif k=='roulette':
  r.update(question=draw(r,g,prompt_pool(r,g)),active=draw(r,'roulettePlayer',ps),choices=['Hecho','Paso'])
 elif g in ('likely','never'):
  if r['promptMode']=='choose':
   r.update(stage='prompt',question='El organizador está eligiendo la siguiente pregunta.',deadline=0,choices=[])
  else:publish_prompt(r,draw(r,g,custom or prompt_pool(r,g),norm))
 elif k=='social':
  r.update(question=draw(r,g,custom or prompt_pool(r,g),norm),choices=[])
 elif k=='friends':
  target=draw(r,'friendsPlayer',ps);r.update(question='Predice la respuesta de '+r['players'][target]['name']+': '+draw(r,g,custom or prompt_pool(r,g)),target=target)
 else:r['question']=draw(r,g,custom or prompt_pool(r,g))
def publish_prompt(r,question):
 g=r['current'];q=clean(question,240);require(q,'Escribe una pregunta.')
 reset_phase(r,'play')
 r.update(question=q+(' · Puedes votarte a ti mismo. +2 si coincides con la opción más votada; los empates no puntúan.' if g=='likely' else ''),choices=[] if g=='likely' else ['Me ha pasado','No me ha pasado','Prefiero no responder'])
def finish(r,msg):
 r.update(stage='result',deadline=now()+r['resultSeconds'] if r['auto'] and r.get('kind')!='mission' else 0,result=msg)
def label(r,p):return r['players'].get(p,{}).get('name','?')
def pub(r,p):return r['players'][p]['public']
def internal(r,p):return next((t for t,v in r['players'].items() if v['public']==p),None)
def options(r,token):
 k=r.get('kind');stage=r['stage'];ps=people(r,k=='wolf')
 if stage=='vote':
  if k in ('impostor','wolf','social'):return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
  if k=='author':return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
  if k=='textvote':return [{'v':pub(r,p),'label':v} for p,v in r['texts'].items() if p!=token]
 if stage=='night' and token==r.get('wolf'):return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
 if k=='social' and stage=='play':return [{'v':pub(r,p),'label':label(r,p)+(' (tú)' if p==token else '')} for p in ps if r['current']=='likely' or p!=token]
 if k=='connections':return [{'v':w,'label':w} for w in r['choices'] if not any(w in r['groups'][j] for j in r['solved'].get(token,[]))]
 return [{'v':str(i),'label':x} for i,x in enumerate(r.get('choices',[]))]
def expected(r):
 ps=people(r,r.get('kind')=='wolf')
 k=r.get('kind')
 if r['stage']=='night':return [r['wolf']]
 if k=='impostor' and r['stage']=='play':return [r['active']]
 if k=='impostor' and r['stage']=='lastguess':return [r['spy']]
 if k in ('bomb','roulette'):return [r['active']]
 if k=='author' and r['stage']=='vote':return [p for p in ps if p!=r['author']]
 if k=='textvote' and r['stage']=='vote':return [p for p in ps if any(x!=p for x in r['texts'])]
 if k=='connections':return ps
 return ps
def next_clue(r):
 r['clueIndex']+=1
 if r['clueIndex']>=len(r['clueOrder']):
  reset_phase(r,'vote');r['question']='Todas las pistas están reveladas. ¿Quién es el infiltrado? Vota en secreto.' if r['current']=='infiltrado' else '¿Quién es el impostor? Vota en secreto.'
 else:r['active']=r['clueOrder'][r['clueIndex']];r['deadline']=now()+min(30,r['seconds'])
def settle(r):
 k=r['kind'];sub=r['sub'];ps=people(r);stage=r['stage']
 if k in ('quiz','battle','auction','escape'):
  winners=[]
  for p,v in sub.items():
   correct=norm(v['value'])==norm(r['answer'])
   if correct:winners.append(label(r,p))
   n=(v['bid'] if correct else -v['bid']) if k=='auction' else (3 if correct else -1) if k=='battle' else (2 if correct else 0)
   score(r,p,n)
  if k in ('quiz','battle','escape'):
   fastest=[p for p,v in sub.items() if norm(v['value'])==norm(r['answer'])]
   if fastest:score(r,fastest[0],2)
  a=r['choices'][r['answer']] if isinstance(r['answer'],int) else r['answer']
  finish(r,'Respuesta: '+a+'. Aciertos: '+(', '.join(winners) or 'ninguno')+(' · Más rápido: '+label(r,fastest[0])+' (+2)' if k in ('quiz','battle','escape') and fastest else ''))
 elif k=='connections':finish(r,'Grupos: '+' / '.join(', '.join(g) for g in r['groups'])+(' · Orden de finalización: '+', '.join(label(r,p) for p in r['completed']) if r['completed'] else ''))
 elif k=='impostor':
  spy=r['spy']
  if stage=='play':
   r['texts'][r['active']]='(sin pista)';next_clue(r);return
  if stage=='lastguess':
   correct=norm(sub.get(spy,{}).get('value',''))==norm(r['secret'])
   if correct:score(r,spy,3)
   else:
    for p in r['correctVoters']:score(r,p,2)
   finish(r,'El '+('infiltrado' if r['current']=='infiltrado' else 'impostor')+' era '+label(r,spy)+'. Palabra: '+r['secret']+'. '+('¡Adivinó la palabra y gana 3 puntos!' if correct else 'No acertó: los votantes correctos ganan 2 puntos.'));return
  counts={}
  for voter,v in sub.items():
   candidate=v['value']
   if voter in ps and candidate in ps and candidate!=voter:counts[candidate]=counts.get(candidate,0)+1
  leaders=[p for p,n in counts.items() if n==max(counts.values())] if counts else []
  hits=[p for p,v in sub.items() if v['value']==spy and p!=spy]
  role='infiltrado' if r['current']=='infiltrado' else 'impostor'
  detail='Votos: '+(', '.join(label(r,p)+': '+str(n) for p,n in sorted(counts.items(),key=lambda x:-x[1])) or 'ninguno')
  if leaders==[spy]:
   r['correctVoters']=hits;reset_phase(r,'lastguess',20);r['question']=detail+' · El '+role+' fue el más votado: '+label(r,spy)+'. Tiene 20 segundos para adivinar la palabra secreta.';return
  reason='Empate en el primer puesto' if len(leaders)>1 else 'Sin votos' if not leaders else 'El más votado fue '+label(r,leaders[0])
  score(r,spy,3);finish(r,detail+' · '+reason+'. El '+role+' era '+label(r,spy)+' y gana 3 puntos. Palabra: '+r['secret'])
 elif k=='bomb':
  score(r,r['active'],-2);finish(r,'Se agotó el tiempo de '+label(r,r['active'])+' (−2 puntos). Palabras aceptadas: '+', '.join(r['used']))
 elif k=='wolf':
  if stage=='night':
   v=sub.get(r['wolf'],{}).get('value')
   if v in r['players'] and v!=r['wolf']:r['players'][v]['alive']=False
   if len(people(r,True))<=2:score(r,r['wolf'],5);r['rounds']=r['round'];finish(r,'El lobo gana. Era '+label(r,r['wolf']));return
   reset_phase(r,'vote');r['question']='Amanece. '+(label(r,v)+' ha sido eliminado. ' if v else 'Nadie ha sido eliminado. ')+'Votad al sospechoso.';return
  counts={}
  for v in sub.values():counts[v['value']]=counts.get(v['value'],0)+1
  leaders=[p for p,n in counts.items() if n==max(counts.values())] if counts else []
  if len(leaders)==1:
   p=leaders[0];r['players'][p]['alive']=False
   if p==r['wolf']:
    for a in people(r):
     if a!=p:score(r,a,3)
    r['rounds']=r['round'];finish(r,'Los aldeanos ganan. El lobo era '+label(r,p));return
  if len(people(r,True))<=2:score(r,r['wolf'],5);r['rounds']=r['round'];finish(r,'El lobo gana. Era '+label(r,r['wolf']));return
  finish(r,'Eliminado: '+label(r,leaders[0]) if len(leaders)==1 else 'Empate: nadie eliminado.')
 elif k in ('textvote','author'):
  if stage=='play':
   r['texts']={p:v['value'] for p,v in sub.items()}
   if not r['texts']:finish(r,'No se recibieron respuestas.');return
   if k=='author':
    r['author']=random.choice(list(r['texts']));q='¿Quién escribió: «'+r['texts'][r['author']]+'»?'
   else:q='Vota la respuesta más divertida. No puedes votarte.'
   reset_phase(r,'vote');r['question']=q
   if not expected(r):finish(r,'No hay suficientes respuestas para votar.')
   return
  if k=='author':
   hits=[p for p,v in sub.items() if v['value']==r['author']]
   for p in hits:score(r,p,2)
   finish(r,'Autor: '+label(r,r['author'])+'. '+str(len(hits))+' aciertos.')
  else:
   counts={}
   for v in sub.values():counts[v['value']]=counts.get(v['value'],0)+1
   for p,n in counts.items():score(r,p,n)
   finish(r,'Votos: '+(', '.join(label(r,p)+': '+str(n) for p,n in counts.items()) or 'ninguno'))
 elif k=='social':
  counts={}
  for v in sub.values():counts[v['value']]=counts.get(v['value'],0)+1
  detail='Votos: '+(', '.join(label(r,p)+': '+str(n) for p,n in sorted(counts.items(),key=lambda x:-x[1])) or 'ninguno')
  if r['current']=='likely':
   leaders=[p for p,n in counts.items() if n==max(counts.values())] if counts else []
   if len(leaders)==1:
    winner=leaders[0];hits=[p for p,v in sub.items() if v['value']==winner]
    for p in hits:score(r,p,2)
    finish(r,detail+' · Más votado: '+label(r,winner)+'. +2 puntos para '+', '.join(label(r,p) for p in hits)+'.')
   else:finish(r,detail+(' · Empate: nadie puntúa.' if leaders else ' · Sin votos: nadie puntúa.'))
  else:
   for p,n in counts.items():score(r,p,n)
   finish(r,detail)
 elif k=='friends':
  target=r['target'];answer=sub.get(target,{}).get('value','')
  hits=[p for p,v in sub.items() if p!=target and answer and norm(v['value'])==norm(answer)]
  for p in hits:score(r,p,2)
  finish(r,'Respuesta de '+label(r,target)+': '+(answer or 'sin respuesta')+'. Aciertos: '+str(len(hits)))
 elif k=='betray':
  if stage=='negotiate':
   reset_phase(r,'play',20);r.update(question='Las promesas no son vinculantes. Elige en secreto: cumplir tu alianza o traicionar.',choices=['Cooperar','Traicionar']);return
  # Pairwise prisoner's dilemma, normalized by number of other responding players.
  matrix={('0','0'):3,('0','1'):0,('1','0'):5,('1','1'):1}
  decisions={p:v['value'] for p,v in sub.items() if v['value'] in ('0','1')}
  outcome=[]
  for p in ps:
   v=decisions.get(p);others=[a for q,a in decisions.items() if q!=p]
   n=round(sum(matrix[(v,a)] for a in others)/len(others),1) if v is not None and others else 0
   score(r,p,n);outcome.append(dict(name=label(r,p),choice={'0':'Cooperó','1':'Traicionó'}.get(v,'No respondió'),points=n))
  r['decisions']=outcome;r['lastBetray']=outcome
  finish(r,'Decisiones reveladas. Los puntos son la media de tus resultados frente a los demás jugadores que respondieron.')
 elif k=='mission':
  r['claims']=[p for p,v in sub.items() if v['value']=='0'];r['verified']=[]
  finish(r,'La misión ha terminado. El organizador revisa los objetivos y confirma los resultados. No hay cuenta atrás.')
 elif k=='roulette':finish(r,'Reto '+('completado' if any(v['value']=='0' for v in sub.values()) else 'omitido')+'.')
 elif k=='never':
  finish(r,'Me ha pasado: '+str(sum(v['value']=='0' for v in sub.values()))+' · No: '+str(sum(v['value']=='1' for v in sub.values()))+' · Sin respuesta o paso: '+str(len(ps)-sum(v['value'] in ('0','1') for v in sub.values())))
def tick(r):
 if r['stage'] in ('play','vote','night','lastguess','negotiate') and r['deadline'] and r['deadline']<=now():settle(r)
 elif r['stage']=='result' and r['auto'] and r['deadline'] and r['deadline']<=now():start_round(r)
def submit(r,t,data):
 require(r['stage'] in ('play','vote','night','lastguess') and t in expected(r),'No es tu turno.')
 k=r['kind'];v=clean(data.get('value',''),300);require(v,'Introduce una respuesta.')
 if k=='mission':
  require(v in ('0','1'),'Opción no válida.');r['sub'][t]=dict(value=v);return
 if k=='connections':
  words=[norm(x) for x in v.split(',')];require(len(words)==4 and len(set(words))==4,'Selecciona cuatro palabras distintas.')
  match=next((i for i,g in enumerate(r['groups']) if set(words)==set(map(norm,g))),None)
  require(match is not None,'No forman un grupo. Prueba otra combinación.')
  require(match not in r['solved'][t],'Ya resolviste ese grupo.');r['solved'][t].append(match);score(r,t,2)
  if len(r['solved'][t])==4:
   r['completed'].append(t);score(r,t,max(0,4-len(r['completed'])))
  if all(len(x)==4 for x in r['solved'].values()):settle(r)
  return
 if k=='bomb':
  w=norm(v)
  if w=='__paso__':
   score(r,t,-2);finish(r,label(r,t)+' pasó el turno (−2 puntos).');return
  if w in r['used']:
   score(r,t,-2);finish(r,label(r,t)+' repitió una palabra (−2 puntos).');return
  require(w in list(map(norm,r['valid'])),'Palabra no reconocida por el banco. Prueba otra antes de que termine el tiempo.')
  r['used'].append(w);score(r,t,1)
  if len(set(r['used']))>=len(set(map(norm,r['valid']))):finish(r,'¡Categoría completada!');return
  ps=people(r);r['active']=ps[(ps.index(t)+1)%len(ps)];r['deadline']=now()+min(12,r['seconds']);return
 if k=='impostor' and r['stage']=='play':
  require(re.fullmatch(r'[^\W\d_]+(?:-[^\W\d_]+)*',v,re.UNICODE),'Escribe una sola palabra.')
  require(t==r['spy'] or norm(v)!=norm(r['secret']),'No reveles la palabra secreta.')
  if r['current']!='infiltrado':require(norm(v) not in [norm(x) for x in r['texts'].values()],'No repitas una pista.')
  r['texts'][t]=v;next_clue(r);return
 require(t not in r['sub'],'Ya has respondido.')
 opts=options(r,t)
 if opts:require(v in [x['v'] for x in opts],'Opción no válida.')
 if (r['stage']=='vote' and k in ('impostor','wolf','author','textvote','social')) or (r['stage']=='night' and k=='wolf') or (r['stage']=='play' and k=='social'):
  v=internal(r,v);require(v is not None,'Voto no válido.')
 bid=max(1,min(5,int(data.get('bid',1)))) if k=='auction' else 0
 r['sub'][t]=dict(value=v,bid=bid)
 if all(p in r['sub'] for p in expected(r)):settle(r)
def action(token,data,check_password,reserved=None):
 prune();op=data.get('op')
 if op=='login':
  check_password(data.get('password'));require(len(ADMINS)<50,'Demasiadas sesiones administrativas.');t=key();ADMINS[t]=now()+28800;return dict(admin=t)
 if op=='logout':ADMINS.pop(token,None);return {'ok':True}
 if op=='create':
  require(admin(token),'Acceso de administrador necesario.');require(len(ROOMS)<30,'Servidor ocupado.');return create(data,reserved)
 if op=='resume':
  require(admin(token),'Acceso de administrador necesario.');r=ROOMS.get(data.get('code'));require(r,'Sala no disponible.');return dict(token=r['host'],code=r['code'])
 if op=='join':
  code=clean(data.get('code'),6).upper();r=ROOMS.get(code);require(r and r['stage']=='lobby' and not r['locked'],'Sala no disponible o cerrada.')
  require(len(r['players'])<12,'Sala llena.');name=clean(data.get('name',''),40)
  require(name and norm(name) not in [norm(x['name']) for x in r['players'].values()],'Elige otro apodo.')
  t=key();TOKENS[t]=code;r['players'][t]=dict(name=name,points=0,alive=True,public=secrets.token_hex(8));return dict(token=t,code=code)
 r=room(token)
 if op=='submit':require(token in r['players'],'Solo jugadores.');submit(r,token,data)
 elif op in ('csClue','csGuess','csPass'):
  require(r.get('kind')=='codesecret' and token in r['players'],'Solo jugadores de Código Secreto.');codigo_secreto.action(r,token,data)
 elif op=='negotiate':
  require(token in r['players'] and r.get('kind')=='betray' and r['stage']=='negotiate','No se puede negociar ahora.')
  message=clean(data.get('message',''),160);require(message,'Escribe una propuesta.')
  require(sum(x['player']==token for x in r['chat'])<4,'Máximo cuatro propuestas por ronda.')
  r['chat'].append(dict(player=token,text=message))
 else:
  require(ishost(r,token),'Solo el administrador.')
  if op=='start':
   require(r['stage']=='lobby','Partida ya iniciada.');minimum=4 if any(g in ('wolf','codesecret') for g in r['plan']) else 3 if any(CATALOG[g][2]=='impostor' for g in r['plan']) else 2
   require(len(r['players'])>=minimum,'Se necesitan '+str(minimum)+' jugadores.');start_round(r)
  elif op=='prompt':
   require(r['stage']=='prompt' and r['current'] in ('likely','never'),'No se está eligiendo pregunta.')
   g=r['current'];q=clean(data.get('question',''),240)
   if data.get('random') is True:q=draw(r,g,prompt_pool(r,g),norm)
   else:
    require(q,'Escribe una pregunta o elige una predefinida.');ident=norm(q);seen=r['matchDecks'].setdefault(g,[]);require(ident not in seen,'Ya se ha utilizado esta pregunta en la partida.');seen.append(ident);r['decks'].setdefault(g,[]).append(ident);shared=GLOBAL_DECKS.setdefault(g,[]);shared.append(ident);del shared[:-6000]
   publish_prompt(r,q)
  elif op=='replay':
   require(r['stage']=='finish','Termina la partida antes de repetir.');ARCHIVE.append(summary(r));del ARCHIVE[:-60]
   r.update(stage='lobby',round=0,rounds=r['initialRounds'],match=r['match']+1,matchDecks={},deadline=0,question='',result='',private={},sub={},votes={},solved={},used=[],claims=[],verified=[],chat=[],decisions=[],lastBetray=[],choices=[],kind=None,current=r['game'],locked=False)
   for v in r['players'].values():v.update(points=0,alive=True)
  elif op=='next':
   require(r['stage']=='result' and data.get('round',r['round'])==r['round'],'La ronda ya ha cambiado o aún no ha terminado.')
   if r.get('kind')=='mission':
    for p in r['verified']:score(r,p,2)
   start_round(r)
  elif op=='force':require(r['stage'] in ('play','vote','night','lastguess','negotiate'),'No hay fase activa.');settle(r)
  elif op=='lock':r['locked']=not r['locked']
  elif op=='close':close(r)
  elif op=='kick':
   require(r['stage']=='lobby','Solo en sala de espera.');p=internal(r,data.get('player'));require(p in r['players'],'Jugador no válido.');del r['players'][p];TOKENS.pop(p,None)
  elif op=='validate':
   require(r['stage']=='result' and r.get('kind')=='mission','No disponible.');p=internal(r,data.get('player'));require(p in r['players'],'Jugador no válido.')
   if p in r['verified']:r['verified'].remove(p)
   else:r['verified'].append(p)
  else:raise ValueError('Acción no válida.')
 return {'ok':True}
def state(token):
 prune()
 if admin(token):return dict(admin=True,catalog=catalog(),rooms=[summary(r) for r in ROOMS.values()],archive=ARCHIVE)
 if token not in TOKENS:return {'guest':True}
 r=room(token);host=ishost(r,token);k=r.get('kind');stage=r['stage'];player=token in r['players']
 out=summary(r);out.update(host=host,player=player,match=r['match'],auto=r['auto'],current=CATALOG[r['current']][1],kind=k,question=r['question'],deadline=r['deadline'],result=r['result'],total=r['rounds'],answered=token in r['sub'] and k!='mission',responseCount=len(r['sub']),eligible=player and stage in ('play','vote','night','lastguess') and token in expected(r) and (k!='connections' or len(r['solved'].get(token,[]))<4),me=label(r,token) if player else '',private=r['private'].get(token,''),options=options(r,token) if player and stage in ('play','vote','night','lastguess') and token in expected(r) else [],serverTime=now())
 if k=='impostor' and stage in ('play','vote','lastguess','result'):
  # No enviar al navegador las pistas ajenas antes de la votación en El infiltrado.
  hidden=r['current']=='infiltrado' and stage=='play'
  out['clues']=[dict(name=label(r,p),text=v) for p,v in r['texts'].items() if not hidden or p==token]
  if hidden:out['clueProgress']={'done':len(r['texts']),'total':len(r['clueOrder'])}
  if stage=='play':out['active']=label(r,r['active'])
 if k=='bomb' and stage=='play':out.update(active=label(r,r['active']),used=r['used'])
 if k=='connections':out['solved']=len(r['solved'].get(token,[]));out['completedCount']=len(r.get('completed',[]))
 if k=='codesecret' and stage in ('codeplay','result','finish'):
  out['cs']=codigo_secreto.view(r,token)
 if k=='wolf':out['alive']=[label(r,p) for p in people(r,True)]
 if k=='mission':
  out['missionStatus']=r['sub'].get(token,{}).get('value','')
 if k=='betray':
  out['chat']=[dict(name=label(r,x['player']),text=x['text']) for x in r['chat']]
  out['canNegotiate']=player and stage=='negotiate' and sum(x['player']==token for x in r['chat'])<4
  if stage=='result':out['decisions']=r['decisions']
  if stage=='negotiate':out['previousDecisions']=r.get('lastBetray',[])
 if host:
  out.update(locked=r['locked'],playerIds=[dict(id=pub(r,p),name=label(r,p)) for p in people(r)],claims=[dict(id=pub(r,p),name=label(r,p),mission=r['private'].get(p,''),claimed=p in r.get('claims',[]),verified=p in r.get('verified',[])) for p in people(r) if stage=='result' and k=='mission'])
 return out
