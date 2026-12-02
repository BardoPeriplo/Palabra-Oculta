# Palabra oculta — aula online
Servidor Python con salas privadas por código, juego multijugador y laboratorio semántico. Sin dependencias de servidor. IA MiniLM en el navegador del profesor; mantener la pestaña abierta. Las salas son temporales, se pierden al reiniciar el servidor. Usar apodos, no datos personales.

Render: Web Service, Python, plan Free, build `pip install -r requirements.txt`, start `python servidor.py`, health check `/health`. El servidor escucha en la variable PORT. No necesita API keys ni base de datos. No usar varias instancias (estado en memoria).

## Acceso de administrador (Periplo Games)
Configurar la variable de entorno ADMIN_PASSWORD en Render con una contraseña privada de al menos 12 caracteres. Sin esta variable, crear salas queda deshabilitado. Nunca guardar la contraseña en GitHub. El servidor comprueba la contraseña con comparación de tiempo constante y limita los intentos fallidos. Los alumnos entran por código y apodo. El administrador puede bloquear nuevas incorporaciones o cerrar una sala; las puntuaciones pertenecen únicamente a esa sala y no se guardan tras reinicios.
