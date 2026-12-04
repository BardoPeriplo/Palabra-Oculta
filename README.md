# Palabra oculta — aula online
Servidor Python con salas privadas por código, juego multijugador y laboratorio semántico. Sin dependencias de servidor. IA MiniLM en el navegador del profesor; mantener la pestaña abierta. Las salas son temporales, se pierden al reiniciar el servidor. Usar apodos, no datos personales.

Render: Web Service, Python, plan Free, build `pip install -r requirements.txt`, start `python servidor.py`, health check `/health`. El servidor escucha en la variable PORT. No necesita API keys ni base de datos. No usar varias instancias (estado en memoria).

## Acceso de administrador (Periplo Games)
Configurar la variable de entorno ADMIN_PASSWORD en Render con una contraseña privada de al menos 12 caracteres. Sin esta variable, crear salas queda deshabilitado. Nunca guardar la contraseña en GitHub. El servidor comprueba la contraseña con comparación de tiempo constante y limita los intentos fallidos. Los alumnos entran por código y apodo. El administrador puede bloquear nuevas incorporaciones o cerrar una sala; las puntuaciones pertenecen únicamente a esa sala y no se guardan tras reinicios.

## Periplo Games
La raíz sirve el catálogo privado con acceso ADMIN_PASSWORD. Palabra Oculta sigue en /palabra y enlaces antiguos ?room=. Los nuevos juegos usan /hub-action y /hub-state, tokens separados, PIN de seis dígitos en fiesta, códigos de sala y control de administrador. Historial y puntuaciones en memoria; exportación JSON para salas nuevas. Torneo personalizado combina pruebas compatibles y conserva puntos. No hay base de datos ni cuentas de alumnos. No almacenar información personal. Las pruebas sociales y de fiesta son voluntarias, sin consumo obligatorio.

## Catálogo público
La portada muestra exclusivamente nombres y descripciones aptas para público general, sin botones de creación, códigos de salas ni clasificaciones. La creación se valida en el servidor. Un formulario permite entrar a cualquier juego, incluido Palabra Oculta; el PIN solo aparece si se necesita. El panel autenticado permite crear Palabra Oculta sin introducir de nuevo la contraseña.

## Avance automático
Predeterminado para todos los juegos. Palabra Oculta asigna una de las cinco opciones a los 30 s si el jugador no elige; al terminar las pistas/respuestas, muestra el resultado 8 s y avanza automáticamente de fase o turno. Los demás juegos muestran los resultados 8 s; misiones con validación pendiente, 20 s (las no validadas no puntúan). El servidor comprueba los plazos al recibir las consultas periódicas de los navegadores. Se puede seleccionar modo manual al crear/iniciar la partida o adelantar un resultado. Palabra Oculta en modo IA sigue necesitando la pestaña del profesor abierta para calcular los porcentajes; el árbitro manual sigue siendo manual.
