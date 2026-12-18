REGISTRO DEL USO DE IA EN EL DESARROLLO


HERRAMIENTA

Usé Claude como asistente durante todo el proyecto, en una conversación continua. Trabajé paso a paso: Claude proponía las explicaciones, y yo configuraba y probaba cada parte en mi computador antes de seguir con la siguiente.


PARA QUÉ LA USÉ

- Armar un plan por etapas.
- Perfeccionar los modelos, serializers, vistas, rutas y permisos.
- Entender y resolver errores a partir de los mensajes de la terminal y capturas de pantalla.
- Generar los datos iniciales, la colección de pruebas y la documentación.


ETAPAS Y CÓMO LAS VERIFIQUÉ

- Entorno y proyecto: creé el proyecto Django y la app taller. Verifiqué con migrate y levantando el servidor.
- Modelos: Cliente, CategoriaServicio, Vehiculo y OrdenTrabajo. Verifiqué que las tablas se crearan en MySQL Workbench.
- Serializers: validaciones de RUT, año, patente, costo, categoría inactiva y diagnóstico mínimo. Las probé con Thunder Client (201 y 400).
- Vistas y rutas: un ViewSet por recurso y el filtro por categorías activas. Probé cada endpoint.
- Seguridad: JWT y permisos por rol (administrador y técnico). Probé los códigos 401 y 403 con el token de cada usuario.
- Datos: archivo de datos iniciales (fixture) y respaldo .sql desde Workbench. Verifiqué con loaddata y consultando las órdenes.
- Pruebas: colección de 54 requests con casos exitosos, errores 400 por cada regla, 404 y seguridad.


TIPOS DE CONSULTA QUE HICE

- Que analizara la guía y propusiera un plan paso a paso.
- Que revisara mi settings.py y me explicara errores de migración (enviando capturas de la terminal).
- Que armara los serializers con todas las validaciones de la guía.
- Que definiera roles simples para proteger los endpoints con JWT.
- Que revisara el proyecto completo, ejecutara las pruebas pendientes y corrigiera lo que estuviera mal.


DECISIONES QUE TOMÉ YO

- Dependencias mínimas: Claude propuso al inicio django-filter y python-decouple. Las descarté para usar solo lo que pide la guía. El filtro por activa lo resolví con get_queryset y el archivo .env se lee con una función propia.
- Driver de MySQL: mantuve PyMySQL, que ya había usado durante el semestre, en vez de mysqlclient, que fue la primera sugerencia.
- Versión de Django: usé Django 6.0 porque la 6.1 no funciona con mi MySQL 8.0 (ver más abajo).
- Roles: la guía pide proteger los endpoints según el rol pero no los define. Acepté la propuesta de administrador y técnico, con restricciones de borrado y de escritura en clientes y categorías.
- RUT: validé el formato mínimo que pide la guía (sin espacios y con guion verificador), sin calcular el dígito verificador.


ERRORES QUE APARECIERON Y CÓMO SE RESOLVIERON

Claude no acertó en todo. Tuve que resolver por mi mano:

- Problema: pymysql.install_as_MySQLdb estaba sin paréntesis y no hacía nada. Solución: agregué los paréntesis.
- Problema: Django 6.1.3 exige MySQL 8.4 o superior y mi servidor es 8.0.46 (error NotSupportedError al migrar). Solución: instalé Django 6.0, comprobando que sí soporta MySQL 8.0.
- Problema: una línea de views.py se cortó al pegarla (objects.select) y dio AttributeError. Solución: restauré la línea completa.
- Problema: el usuario técnico tenía marcada la opción "Es staff" y podía crear clientes. Lo detecté porque un POST devolvió 201 en vez de 403. Solución: desmarqué la opción y repetí la prueba, que ya dio 403.
- Problema: recibía 401 y 301 al usar URLs sin la barra final. Solución: todas las URLs terminan en /.
- Problema: en views.py había clases duplicadas y la segunda CategoriaServicioViewSet pisaba a la primera, por lo que /api/categorias/ daba error 500. Lo detectó la ejecución completa de las pruebas. Solución: dejé una sola definición por clase, con sus permisos y el filtro.
- Problema: la SECRET_KEY y la clave de MySQL estaban escritas en settings.py. Solución: las moví a un archivo .env que no se sube a Git, y agregué .env.example.

Además, los datos cargados con loaddata no pasan por los serializers, así que validé sus valores a mano con un script contra las reglas de la guía.


DETALLES DE SEGURIDAD QUE FUÍ APLICANDO

- Tokens de acceso de vida corta (30 minutos) y de refresco de 1 día.
- Permiso por defecto restrictivo (IsAuthenticated) y permisos específicos por recurso y rol.
- Credenciales y SECRET_KEY fuera del código, con .gitignore y .env.example.
- Revisar la unicidad del RUT y la patente después de normalizarlos, para que no se dupliquen con otro formato.
- Manejo de ProtectedError para responder 400 en vez de un error 500 al borrar registros con órdenes asociadas.
- Respuestas solo en JSON, con mensajes de error claros.


CÓMO VERIFIQUÉ EL RESULTADO

- Pruebas manuales con Thunder Client durante el desarrollo (códigos 201, 400, 401, 403 y 404).
- La colección completa de 54 requests se ejecutó sin fallas y de forma repetible. Esta ejecucion se hizo de mano con Claude, siendo ella quien me daba los ejemplos de ejecucion y yo repitiendo el proceso


LIMITACIONES Y MEJORAS POSIBLES

- No hay paginación en los listados.
- No se calcula el dígito verificador del RUT.
- La configuración es de desarrollo (DEBUG=True y ALLOWED_HOSTS vacío).
- Los roles se distinguen solo con is_staff. Usar grupos y permisos de Django sería más flexible.
- No hay pruebas automatizadas dentro del repositorio (tests.py está vacío).
