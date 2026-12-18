RUTASUR FLEET & SERVICE - API REST

API REST para gestionar clientes, vehículos, categorías de servicio y órdenes de trabajo de un taller mecánico. Está hecha con Django y Django REST Framework, usa MySQL como base de datos y JWT para la autenticación, con permisos distintos según el rol del usuario.


TECNOLOGÍAS

- Python 3.12 o superior
- Django 6.0 y Django REST Framework
- MySQL 8.0 (con el driver PyMySQL)
- JWT con djangorestframework-simplejwt

Se usa Django 6.0 porque Django 6.1 exige MySQL 8.4 o superior.


INSTALACIÓN

Paso 1 - Clonar el repositorio e instalar las dependencias:

    git clone <URL_DEL_REPOSITORIO>
    cd rutaSurAPI
    pip install -r requirements.txt

Paso 2 - Crear el archivo .env copiando .env.example y completando los datos de tu MySQL:

    SECRET_KEY=una-clave-larga-y-aleatoria
    DEBUG=True
    DB_NAME=rutasur_db
    DB_USER=tu_usuario_mysql
    DB_PASSWORD=tu_clave_mysql
    DB_HOST=localhost
    DB_PORT=3306

El archivo .env no se sube al repositorio.

Paso 3 - Crear la base de datos. Hay dos formas:

Opción A (recomendada): importar el respaldo respaldo_rutasur.sql. Trae la estructura, los datos de prueba y los usuarios de demostración.

- En MySQL Workbench: Server > Data Import > Import from Self-Contained File, elegir respaldo_rutasur.sql e importar.
- En la consola cmd de Windows, Linux o macOS: mysql -u root -p < respaldo_rutasur.sql

Opción B: migraciones y datos iniciales. Primero crear la base en MySQL:

    CREATE DATABASE rutasur_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

Y luego, en la terminal:

    python manage.py migrate
    python manage.py loaddata datos_iniciales
    python manage.py createsuperuser

Con esta opción hay que crear el usuario técnico a mano desde /admin/, sin marcar "Es staff".

Paso 4 - Levantar el servidor:

    python manage.py runserver

La API queda en http://127.0.0.1:8000/api/


DATOS PRECARGADOS

- 3 clientes
- 3 categorías de servicio (2 activas y 1 inactiva: Latonería y pintura)
- 4 vehículos asociados a distintos clientes
- 6 órdenes de trabajo (2 INGRESADA, 2 EN_REPARACION y 2 FINALIZADA)


AUTENTICACIÓN Y ROLES

Todos los endpoints piden un token JWT, excepto el login.

Usuarios de demostración (vienen en respaldo_rutasur.sql):

- Administrador: usuario admin, contraseña admin
- Técnico: usuario tecnico1, contraseña tectest1

Son cuentas de demostración. Si no funcionan, se puede crear el administrador con python manage.py createsuperuser.

Para obtener un token:

    POST /api/token/

    {
      "username": "admin",
      "password": "admin"
    }

La respuesta trae dos valores: access y refresh. El token access dura 30 minutos y el refresh dura 1 día. Para renovar el acceso se usa POST /api/token/refresh/ con el valor de refresh.

En cada request hay que enviar el encabezado: Authorization: Bearer <access>

Permisos por rol:

- Clientes y categorías: cualquier usuario autenticado puede leer. Solo el administrador puede crear, editar y borrar.
- Vehículos y órdenes: administrador y técnico pueden leer, crear y editar. Solo el administrador puede borrar.

Sin token la API responde 401. Con un rol sin permiso responde 403.


ENDPOINTS

Todas las rutas terminan en / y trabajan solo con JSON.

- POST /api/token/ : login, devuelve access y refresh
- POST /api/token/refresh/ : renueva el token de acceso
- GET, POST /api/clientes/ : lista y crea clientes
- GET, PUT, PATCH, DELETE /api/clientes/{id}/ : detalle, edición y borrado
- GET, POST /api/categorias/ : lista y crea categorías (filtro opcional ?activa=true o ?activa=false)
- GET, PUT, PATCH, DELETE /api/categorias/{id}/ : detalle, edición y borrado
- GET, POST /api/vehiculos/ : lista y crea vehículos
- GET, PUT, PATCH, DELETE /api/vehiculos/{id}/ : detalle, edición y borrado
- GET, POST /api/ordenes/ : lista y crea órdenes de trabajo
- GET, PUT, PATCH, DELETE /api/ordenes/{id}/ : detalle, edición y borrado


EJEMPLOS DE PAYLOAD

Cliente - POST /api/clientes/

    {
      "rut": "18.456.789-k",
      "nombre": "Pedro Rojas",
      "correo": "pedro.rojas@correo.cl",
      "telefono": "+56955556666"
    }

La respuesta es 201 y el RUT se guarda normalizado: "18456789-K".

Categoría - POST /api/categorias/

    {
      "nombre": "Revisión eléctrica",
      "descripcion": "Diagnóstico del sistema eléctrico.",
      "activa": true
    }

Vehículo - POST /api/vehiculos/

    {
      "patente": "cdfg90",
      "marca": "Suzuki",
      "modelo": "Swift",
      "anio": 2019,
      "propietario": 1
    }

La respuesta es 201, con la patente en mayúsculas y el nombre del propietario:

    {
      "id": 5,
      "patente": "CDFG90",
      "marca": "Suzuki",
      "modelo": "Swift",
      "anio": 2019,
      "propietario": 1,
      "propietario_nombre": "Juan Pérez"
    }

Orden de trabajo - POST /api/ordenes/

    {
      "folio": "OT-0100",
      "vehiculo": 1,
      "categoria": 1,
      "diagnostico": "",
      "costo_total": "60000.00",
      "estado": "INGRESADA"
    }

La respuesta es 201 e incluye, además de los IDs, la patente y el nombre de la categoría:

    {
      "id": 7,
      "folio": "OT-0100",
      "vehiculo": 1,
      "vehiculo_patente": "BJKL12",
      "categoria": 1,
      "categoria_nombre": "Mantención preventiva",
      "diagnostico": "",
      "costo_total": "60000.00",
      "estado": "INGRESADA",
      "fecha_creacion": "2026-12-17T22:02:11.890442-03:00"
    }

Los estados posibles son INGRESADA, EN_REPARACION y FINALIZADA.


REGLAS DE VALIDACIÓN

- Cliente: el RUT no puede tener espacios y debe llevar guion verificador (por ejemplo 12345678-5). Se normaliza antes de guardar. El RUT y el correo son únicos.
- Vehículo: el año debe estar entre 1960 y 2027. La patente se guarda en mayúsculas, debe tener al menos 6 caracteres alfanuméricos y es única.
- Orden de trabajo: el costo total debe ser mayor a 0.
- Orden de trabajo: no se puede crear ni actualizar una orden con una categoría inactiva.
- Orden de trabajo: no se puede dejar una orden como FINALIZADA si el diagnóstico tiene menos de 15 caracteres.
- Borrado: no se puede eliminar un vehículo ni una categoría que tenga órdenes asociadas (responde 400).


CÓDIGOS DE RESPUESTA

- 200: operación correcta (lectura, edición o borrado). Ejemplo al borrar: {"detail": "Registro eliminado correctamente."}
- 201: recurso creado.
- 400: validación fallida. Ejemplo: {"categoria": ["La categoría \"Latonería y pintura\" está inactiva y no puede asociarse a una orden."]}
- 401: falta el token o es inválido. Ejemplo: {"detail": "Las credenciales de autenticación no se proveyeron."}
- 403: el rol no tiene permiso. Ejemplo: {"detail": "Usted no tiene permiso para realizar esta acción."}
- 404: el ID no existe. Ejemplo: {"detail": "No Cliente matches the given query."} (el nombre del modelo cambia según el recurso)


COLECCIÓN DE PRUEBAS

El archivo RutaSur_API.postman_collection.json tiene 54 requests ordenados en carpetas: autenticación, un bloque por cada tabla (CRUD exitoso, errores 400 por cada regla y errores 404) y pruebas de seguridad (401 y 403).

Para usarla en Postman:

- Importar el archivo con el botón Import.
- Revisar que la variable baseUrl sea http://127.0.0.1:8000
- Ejecutar primero la carpeta 00 Autenticación, que guarda los tokens sola.
- Ejecutar el resto de las carpetas o usar el Collection Runner. Cada bloque crea y borra sus propios registros de prueba, así que se puede repetir sin alterar los datos precargados.


ESTRUCTURA DEL PROYECTO

    rutaSurAPI/
        manage.py
        requirements.txt
        .env.example
        respaldo_rutasur.sql
        RutaSur_API.postman_collection.json
        rutaSurAPI/        configuración del proyecto (settings, urls)
        taller/
            models.py        los 4 modelos
            serializers.py   validaciones
            views.py         vistas de la API
            permissions.py   permisos por rol
            urls.py          rutas
            fixtures/        datos iniciales
            migrations/


USO DE IA

El registro del apoyo de IA en el desarrollo está en el archivo DESARROLLO_IA.md
