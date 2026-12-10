"""Locuciones y asociaciones de situación en español.
Las locuciones de WordNet se procesan al cargar el diccionario.
Las filas manuales son reglas de juego, no estimaciones de un modelo entrenado.
"""
from collections import defaultdict
from itertools import combinations
from contexto import norm

STOP=set("a al ante bajo con contra de del desde durante en entre hacia hasta mediante para por segun sin sobre tras y e o u el la los las un una unos unas que se su sus".split())
GENERIC=set("cosa objeto elemento tipo clase forma manera parte lugar persona ser grupo hecho caso medio sistema proceso producto animal".split())
EXPRESSIONS={}
def pair(a,b):return tuple(sorted((norm(a),norm(b))))
def index_phrases(phrases):
    out={}
    for phrase in phrases:
        words=[norm(w) for w in phrase.replace('_',' ').replace('-',' ').split()]
        if not 2<=len(words)<=6 or not all(w.isalpha() for w in words):continue
        content=list(dict.fromkeys(w for w in words if w not in STOP and len(w)>1))
        if not 2<=len(content)<=3:continue
        for a,b in combinations(content,2):
            # Una locución de dos términos es más específica que una de tres.
            value=96. if len(content)==2 else 88.
            if a in GENERIC or b in GENERIC:value=min(value,85.)
            k=pair(a,b)
            if value>out.get(k,0.):out[k]=value
    return out

# Ejemplos lingüísticos independientes del diccionario externo.
BUILTIN_PHRASES="""llave de paso
crema solar
protector solar
animal de compañía
perro doméstico
perro de guardia
ratón de ordenador
trampa para ratones
ratón de campo
ventana corredera
marco de ventana
banco de madera
banco de peces
banco de sangre
tarjeta de crédito
cuenta bancaria
cepillo de dientes
pasta de dientes
cinturón de seguridad
coche de carreras
coche de policía
coche de bomberos
camión de bomberos
máquina de escribir
máquina de coser
caja de herramientas
caja fuerte
rueda de repuesto
silla de ruedas
mesa de comedor
mesa de noche
gafas de sol
gafas de buceo
traje de baño
toalla de playa
sombrilla de playa
protección solar
filtro solar
crema hidratante
crema de manos
castillo de arena
balón de fútbol
pista de tenis
campo de fútbol
copa de vino
vaso de agua
taza de café
botella de agua
botella de vino
aceite de oliva
zumo de naranja
leche de vaca
pan de molde
tarta de cumpleaños
vela de cumpleaños
árbol de Navidad
luces de Navidad
muñeco de nieve
copo de nieve
reloj de arena
reloj de pulsera
pila alcalina
batería recargable
pila de platos
pila de libros
cable de alimentación
fuente de alimentación
memoria de acceso aleatorio
disco duro
placa base
tarjeta gráfica
red informática
puerto USB
motor eléctrico
corriente eléctrica
circuito eléctrico
interruptor de luz
lámpara de techo
bombilla LED
llave inglesa
llave de contacto
llave de tuercas
llave de agua
llave de gas
puerta corredera
persiana enrollable
cristal de ventana
marco de fotos
marco de puerta
barco de vela
tabla de surf
chaleco salvavidas
cinturón de seguridad
saco de dormir
ropa de cama
cama elástica
perro lazarillo
perro pastor
gato doméstico
gato hidráulico
oso polar
oso de peluche
caballito de mar
estrella de mar
diente de león
boca de incendio
planta baja
planta eléctrica
planta industrial
raíz cuadrada
cola de caballo
cola de espera
papel de regalo
papel higiénico
hoja de papel
hoja de cálculo
luna llena
luna de miel
estación de tren
estación de servicio
estación espacial
puerto marítimo
puerto deportivo
carta de restaurante
carta de amor
baraja de cartas
juego de mesa
código secreto
código postal
código fuente
clave de acceso
red de pesca
red social
nube de almacenamiento
virus informático
caballo de Troya
sierra eléctrica
sierra circular
sierra de montaña
copa del mundo
copa de árbol
timbre de puerta
campana de iglesia
escoba de bruja
varita mágica
pico de montaña
pico de pájaro
pico de loro
canal de televisión
canal de agua
radio de bicicleta
radio de comunicación
muelle de carga
muelle de barco
bomba de agua
bomba de aire
tubo de escape
tubo de ensayo
freno de mano
caja de cambios
volante de coche
carnet de conducir
paso de peatones
paso de montaña
asiento de conductor
asiento de avión
agujero negro
agujero de ratón
queso de cabra
queso de oveja
queso rallado
ratón inalámbrico
ratón óptico
saltar a la comba
pista de baile
pista de aterrizaje
alas de avión
ala de pájaro
trompa de elefante
cuello de jirafa
pelo rubio
pelo rizado
pelo liso
pelo canoso
peinar el pelo
champú para el pelo
motor de combustión
motor eléctrico
instrumento musical
nota musical
clave de sol
clave de fa"""
BUILTIN=index_phrases(BUILTIN_PHRASES.splitlines())
# Asociaciones habituales en escenas, cultura popular y relaciones funcionales.
# No se propagan entre integrantes de un grupo ni entre acepciones.
SCENES="""ratón|97|queso
ratón|95|trampa|ordenador|clic
ratón|85|agujero|madriguera|señalar
ratón|78|indicar|pequeño
llave|96|puerta|cerradura|grifo|abrir
llave|95|paso
llave|88|agua|gas|tubería|candado|cerrar
playa|96|sombrilla
playa|95|socorrista|costa|orilla
playa|94|bronceado|bañador
playa|91|chiringuito|toalla|bañarse|olas
playa|88|crema|protector|surf|chanclas
playa|80|protección|quemadura|calor|brisa
playa|75|helado|turista
perro|96|compañía|doméstico|ladrar
perro|90|gato|aullar|paseo
cine|95|película|pantalla|palomitas|proyección
cine|86|butaca|entrada|refresco
colegio|92|mochila|recreo|pizarra|deberes
hospital|93|camilla|enfermera|quirófano|urgencias
avión|94|aeropuerto|embarque|azafata
avión|86|maleta|pasaporte|turbulencia
tren|94|estación|andén|billete
carretera|92|asfalto|semáforo|tráfico
coche|92|gasolina|garaje|matrícula|aparcamiento
cocina|93|sartén|olla|receta|fogón
cocina|85|delantal|especias|fregadero
café|94|desayuno|taza|cafetera
café|85|azúcar|leche|bar
cumpleaños|96|tarta|velas|felicidades
cumpleaños|90|regalo|globos|soplar
navidad|96|villancico|nochebuena|belén
navidad|90|turrón|regalos|árbol|reno
lluvia|96|paraguas|mojar
lluvia|88|charco|chubasquero|nube
nieve|94|esquí|trineo|copos
nieve|88|guantes|bufanda|invierno
montaña|94|senderismo|cima|escalada
montaña|88|mochila|refugio|botas
fútbol|95|gol|portería|balón
fútbol|88|árbitro|penalti|césped
música|97|melodía|ritmo|instrumento|solfeo
música|96|piano|guitarra|percusión|corchea|laúd|partitura|pentagrama|armonía|orquesta
música|94|bailar|concierto|sinfonía|cantar
música|89|auriculares|cuerda
pelo|98|cabello
pelo|96|peinar|peine|peluca|champú|melena|calvicie
pelo|94|rubio|rizado|liso|canoso|flequillo|peluquería|rapar|trenza|mechón
pelo|90|cabeza|barba|secador|caspa
motor|96|coche|combustión|propulsión|pistón|cigüeñal
motor|94|avión|biela|potencia|girar|turbina
motor|89|fuerza|velocidad|aceleración|gasolina|diésel|tracción
libro|96|lectura|leer|página|novela
libro|95|quijote|principito|biblia|subrayar
libro|94|biblioteca|ulises
libro|88|marcapáginas|librería|portada|lápiz|anotar
libro|70|olor
libro|65|mancha
jardín|94|césped|flores|regar
jardín|86|manguera|maceta|tierra
piscina|94|cloro|nadar|socorrista
piscina|85|bañador|gorro|toalla
pescado|93|espina|mar|pescadería
pesca|94|anzuelo|caña|cebo
barco|92|puerto|ancla|marinero
pirata|94|tesoro|parche|corsario
pirata|87|loro|barco|mapa
dentista|95|diente|caries|muela
dentista|88|taladro|consulta|empaste
bombero|95|incendio|manguera|extintor
bombero|86|casco|escalera|sirena
ordenador|93|teclado|ratón|pantalla|informática
ordenador|85|escritorio|enchufe|archivo
impresora|94|tinta|tóner|papel
móvil|93|llamar|teléfono|pantalla
móvil|85|cargador|batería|mensaje
cama|94|almohada|colchón|dormir
cama|88|sábana|manta|descanso
baño|94|ducha|lavabo|inodoro
baño|85|jabón|toalla|espejo
ducha|94|agua|grifo|jabón
puerta|94|cerradura|pomo|llave
puerta|88|bisagra|marco|timbre
ventana|94|cortina|persiana|cristal
ventana|88|ventilar|mirar|exterior
zapato|94|cordón|suela|calzado
zapato|86|pie|calcetín|caminar
guitarra|94|cuerda|púa|traste
piano|94|tecla|teclado|pianista
reloj|94|hora|minuto|segundo
reloj|88|muñeca|alarma|aguja
banco|94|préstamo|hipoteca|asiento
banco|86|parque|madera|descanso
gato|94|maullar|ronronear|bigote
gato|89|ratón|arañar|ovillo
abeja|95|miel|colmena|polen
abeja|90|flor|aguijón|zumbar
rana|95|anfibio|renacuajo
rana|92|salto|saltar|charca
rana|86|verde|insecto
limón|95|ácido|cítrico
limón|88|amarillo|limonada|zumo
fuego|95|llama|humo|quemar
fuego|88|ceniza|calor|chimenea
hielo|95|congelar|frío
hielo|85|cubo|nevera|derretir
corazón|95|latido|latir|sangre
corazón|90|amor|pulso|bombeo"""
SCENE={}
for row in SCENES.splitlines():
    a,n,*rest=row.split('|')
    for b in rest:
        k=pair(a,b);SCENE[k]=max(SCENE.get(k,0.),float(n))
def association(forms_a,forms_b,threshold,external=True):
    best=0.;source=None
    for a in forms_a:
        for b in forms_b:
            if a==b:continue
            k=pair(a,b)
            options=[(BUILTIN.get(k,0.),'expresión habitual'),(SCENE.get(k,0.),'asociación contextual registrada')]
            if external:options.append((EXPRESSIONS.get(k,0.),'WordNet · expresión compuesta'))
            for v,kind in options:
                if v>best:best,source=v,kind
    if not best:return 0.,None
    return min(98.,round(best+max(0.,.52-threshold)*35-max(0.,threshold-.52)*25,1)),source
