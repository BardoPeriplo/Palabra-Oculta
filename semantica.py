"""Motor híbrido: relaciones directas curadas, sin dependencia externa."""
import unicodedata, re, math
import calibracion
def norm(word):
    # Conservar ñ: no confundir caña y cana.
    s=unicodedata.normalize('NFD',str(word).strip().lower())
    return unicodedata.normalize('NFC',''.join(c for c in s if c not in ('\u0301','\u0308','\u0300','\u0302')))
def key(a,b):return tuple(sorted((norm(a),norm(b))))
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
# Flexión de número: solo formas verificadas contra el vocabulario.
def canonical(w):
    w=norm(w)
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
def evaluate(a,b,raw,threshold,corrections,*,strength=None):
    if same_word(a,b):return 100.0,'misma palabra o flexión'
    # Sin medidas de fondo, no fiarse del coseno bruto para una pareja desconocida.
    base=calibracion.score(strength,threshold) if strength is not None else min(75.,calibracion.score(max(0.,raw-.45),threshold))
    if obvious_derivative(a,b):return min(80.0,base),'derivado evidente'
    k=key(canonical(a),canonical(b))
    if k in corrections:return corrections[k],'corrección del administrador'
    if k in WEAK_CAPS:return min(base,WEAK_CAPS[k]),'contraste de calibración'
    edge=EDGES.get(k)
    if edge:
        floor=edge[0] if edge[1] in ('sinónimo','contraste conceptual') or k in STRONG else 82.
        bonus=floor-max(0,threshold-.52)*25
        if bonus>=base:return round(bonus,1),edge[1]
    return base,'modelo semántico calibrado'
def valid_word(w):
    return isinstance(w,str) and 0<len(w)<=50 and re.fullmatch(r'[^\W\d_]+(?:-[^\W\d_]+)*',w,re.UNICODE) is not None
def correction(a,b,value):
    if not valid_word(a) or not valid_word(b) or same_word(a,b) or obvious_derivative(a,b):raise ValueError('Usa dos palabras diferentes, sin derivados evidentes.')
    v=float(value)
    if not math.isfinite(v) or not 0<=v<=100:raise ValueError('La puntuación debe estar entre 0 y 100.')
    return key(canonical(a),canonical(b)),round(v,1)
