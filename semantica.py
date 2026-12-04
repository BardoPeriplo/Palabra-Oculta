"""Motor híbrido: relaciones directas curadas, sin dependencia externa."""
import unicodedata, re, math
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
    c=max(0,min(1,raw))
    return min(94.9,round(95*(c/t)**1.2,1)) if c<t else round(95+5*(c-t)/(1-t),1)
def evaluate(a,b,raw,threshold,corrections):
    if same_word(a,b):return 100.0,'misma palabra o flexión'
    if obvious_derivative(a,b):return min(80.0,scale(raw,threshold)),'derivado evidente'
    k=key(canonical(a),canonical(b))
    if k in corrections:return corrections[k],'corrección del administrador'
    base=scale(raw,threshold);edge=EDGES.get(k)
    if edge:
        # Ajuste por dificultad: las relaciones directas califican en normal;
        # en difícil se exige mayor cercanía del modelo o una relación fuerte.
        bonus=edge[0]-(max(0,threshold-.52)*25)
        if bonus>=base:return round(bonus,1),edge[1]
    return base,'modelo semántico'
def valid_word(w):
    return isinstance(w,str) and 0<len(w)<=50 and re.fullmatch(r'[^\W\d_]+(?:-[^\W\d_]+)*',w,re.UNICODE) is not None
def correction(a,b,value):
    if not valid_word(a) or not valid_word(b) or same_word(a,b) or obvious_derivative(a,b):raise ValueError('Usa dos palabras diferentes, sin derivados evidentes.')
    v=float(value)
    if not math.isfinite(v) or not 0<=v<=100:raise ValueError('La puntuación debe estar entre 0 y 100.')
    return key(canonical(a),canonical(b)),round(v,1)
