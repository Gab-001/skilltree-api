# SkillTree API

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)
![Tests](https://img.shields.io/badge/Tests-158%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-90%25-brightgreen)

## 1. Descripcion

SkillTree API es una plataforma backend de aprendizaje basada en
competencias, orientada a la organizacion de rutas educativas,
habilidades, evaluaciones y seguimiento del progreso de estudiantes.

El sistema permite representar un proceso de aprendizaje mediante
habilidades que pueden adquirirse manualmente o mediante la aprobacion
de evaluaciones.

El proyecto fue desarrollado como trabajo final del Bootcamp de
Desarrollo Backend de Silicon Misiones, durante 2026.

## 2. Objetivos

- Organizar contenidos educativos mediante rutas de aprendizaje.
- Administrar habilidades y evaluaciones.
- Registrar estudiantes y gestionar sus permisos.
- Automatizar la correccion de evaluaciones.
- Registrar intentos y calcular el progreso individual.
- Proporcionar una API REST segura, mantenible y documentada.
- Garantizar una instalacion reproducible mediante Docker.

## 3. Caracteristicas principales

- Registro y autenticacion de usuarios.
- Autorizacion basada en roles (RBAC).
- Autenticacion mediante JWT.
- Gestion de rutas de aprendizaje.
- Gestion de habilidades manuales y evaluadas.
- Evaluaciones de opcion multiple.
- Correccion automatica de respuestas.
- Historial de intentos.
- Adquisicion automatica de habilidades evaluadas.
- Seguimiento del progreso por ruta.
- Consultas administrativas de estudiantes.
- Validacion de datos e integridad referencial.
- Paginacion y filtros en operaciones de listado.
- Rate limiting.
- Documentacion interactiva mediante Swagger UI.
- Migraciones de base de datos.
- Pruebas unitarias y de integracion.
- Infraestructura Docker con persistencia de datos.

## 4. Stack tecnologico

| Tecnologia | Responsabilidad |
|---|---|
| Python 3.11 | Lenguaje de programacion |
| FastAPI | Framework de desarrollo de la API |
| Uvicorn | Servidor ASGI |
| PostgreSQL 15 | Base de datos relacional |
| SQLAlchemy | ORM y acceso a datos |
| Alembic | Migraciones de base de datos |
| Pydantic | Validacion y serializacion |
| Pydantic Settings | Configuracion mediante variables de entorno |
| PyJWT | Generacion y validacion de tokens |
| pwdlib / bcrypt | Hashing de passwords |
| Argon2id | Compatibilidad con hashes anteriores |
| SlowAPI | Limitacion de solicitudes |
| Pytest | Pruebas automatizadas |
| Coverage | Medicion de cobertura |
| Ruff | Analisis estatico y formato |
| Docker Compose | Orquestacion de servicios |
| Git | Control de versiones |

## 5. Arquitectura

SkillTree utiliza una arquitectura modular organizada por capas,
con separacion entre la interfaz HTTP, la logica de negocio,
la validacion y la persistencia.

```mermaid
flowchart TD
    C[Cliente / Swagger UI] --> API[FastAPI - Endpoints]
    API --> AUTH[Autenticacion y autorizacion]
    API --> SC[Pydantic - Schemas]
    API --> S[Servicios de negocio]
    S --> ORM[SQLAlchemy - Modelos]
    ORM --> DB[(PostgreSQL)]
    M[Alembic] --> DB
    CFG[Configuracion de entorno] --> API
    CFG --> ORM
```

### Estructura del proyecto

```text
skilltree-api/
|-- app/
|   |-- api/
|   |   |-- dependencies.py
|   |   `-- v1/
|   |       |-- endpoints/
|   |       `-- router.py
|   |-- core/
|   |-- db/
|   |-- models/
|   |-- schemas/
|   |-- scripts/
|   |-- services/
|   `-- main.py
|-- alembic/
|   `-- versions/
|-- scripts/
|   `-- setup.ps1
|-- tests/
|   |-- unit/
|   `-- integration/
|-- Dockerfile
|-- Dockerfile.test
|-- compose.yaml
|-- compose.test.yaml
|-- requirements.txt
|-- requirements-dev.txt
|-- pyproject.toml
|-- alembic.ini
|-- .env.example
`-- README.md
```

### Responsabilidades

- **Endpoints:** reciben solicitudes HTTP y devuelven respuestas.
- **Schemas:** validan entradas y definen estructuras de salida.
- **Services:** implementan las reglas de negocio.
- **Models:** representan las entidades persistidas.
- **DB:** configura el motor y las sesiones de base de datos.
- **Core:** centraliza configuracion, seguridad y rate limiting.
- **Alembic:** administra la evolucion del esquema relacional.
- **Tests:** verifica el comportamiento del sistema.

## 6. Modelo de datos

El dominio se compone de ocho entidades principales.

| Entidad | Responsabilidad |
|---|---|
| Usuario | Identidad, autenticacion y rol |
| RutaAprendizaje | Agrupacion de habilidades |
| Habilidad | Competencia que puede adquirirse |
| ProgresoHabilidad | Estado de una habilidad para un estudiante |
| Evaluacion | Instrumento de evaluacion de una habilidad |
| Pregunta | Enunciado de una evaluacion |
| Opcion | Respuesta posible de una pregunta |
| Intento | Resultado de una evaluacion realizada |

### Diagrama conceptual

```mermaid
erDiagram
    USUARIO ||--o{ PROGRESO_HABILIDAD : registra
    HABILIDAD ||--o{ PROGRESO_HABILIDAD : posee
    RUTA_APRENDIZAJE ||--o{ HABILIDAD : contiene
    HABILIDAD ||--o| EVALUACION : dispone
    EVALUACION ||--o{ PREGUNTA : contiene
    PREGUNTA ||--o{ OPCION : ofrece
    USUARIO ||--o{ INTENTO : realiza
    EVALUACION ||--o{ INTENTO : recibe
```

La relacion entre usuarios y habilidades es de muchos a muchos,
resuelta mediante la entidad ProgresoHabilidad.

Cada habilidad evaluada puede tener como maximo una evaluacion.

## 7. Requisitos previos

Para ejecutar el sistema mediante Docker:

- Git.
- Docker Desktop o Docker Engine con Docker Compose v2.
- PowerShell para utilizar el script automatizado de instalacion.

Docker debe estar iniciado y configurado para ejecutar
contenedores Linux.

No es necesario instalar Python ni PostgreSQL directamente
en el equipo para ejecutar la aplicacion mediante Docker.

## 8. Instalacion

### 8.1. Clonar el repositorio

```bash
git clone https://github.com/Gab-001/skilltree-api.git
cd skilltree-api
```

### 8.2. Generar la configuracion

En Windows, desde PowerShell:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/setup.ps1
```

El script genera el archivo `.env` con credenciales aleatorias.

Si el archivo ya existe, no lo sobrescribe.

En otros sistemas operativos se puede copiar `.env.example`
a `.env` y completar las variables manualmente.

Utilizar una password de PostgreSQL segura, preferentemente
alfanumerica o hexadecimal, y una clave JWT aleatoria de
al menos 64 caracteres.

No utilizar los valores de ejemplo como credenciales reales.

### 8.3. Construir e iniciar los servicios

```bash
docker compose up -d --build
```

### 8.4. Verificar el estado

```bash
docker compose ps -a
```

Se esperan los siguientes servicios:

| Servicio | Estado esperado |
|---|---|
| db | Running / Healthy |
| migrate | Exited (0) |
| api | Running / Healthy |

El servicio `migrate` finaliza correctamente despues de aplicar
las migraciones. No necesita permanecer en ejecucion.

### 8.5. Verificar la API

Acceder a:

- API: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Health check: http://127.0.0.1:8000/api/v1/health

Respuesta esperada del health check:

```json
{
  "status": "ok",
  "api": "online",
  "database": "connected"
}
```

## 9. Infraestructura Docker

```mermaid
flowchart LR
    U[Usuario] -->|Puerto 8000| API[API FastAPI]
    API --> DB[(PostgreSQL)]
    MIG[Alembic] --> DB
    DB --> VOL[(Volumen persistente)]
    MIG -. Migraciones exitosas .-> API
```

La infraestructura esta compuesta por tres servicios:

- `db`: ejecuta PostgreSQL 15.
- `migrate`: aplica las migraciones de Alembic.
- `api`: ejecuta SkillTree mediante Uvicorn.

La API inicia despues de que PostgreSQL este disponible
y las migraciones hayan finalizado correctamente.

La base de datos no expone su puerto al equipo anfitrion.
La API se publica en la interfaz local 127.0.0.1.

### Comandos de administracion

```bash
docker compose ps -a
docker compose logs -f api
docker compose logs migrate
docker compose stop
docker compose start
docker compose down
```

El comando `docker compose down` conserva el volumen de datos.

No utilizar `docker compose down -v` si se desea conservar
la informacion almacenada en PostgreSQL.

## 10. Usuarios y autenticacion

### Crear un administrador

```bash
docker compose exec api python -m app.scripts.crear_admin
```

El script solicita email, password y confirmacion.

Los administradores no se crean mediante el registro publico.

### Registrar un estudiante

Desde Swagger UI, utilizar:

```text
POST /api/v1/auth/register
```

Ejemplo de solicitud:

```json
{
  "email": "estudiante@example.com",
  "password": "Ejemplo-SkillTree-2026"
}
```

La cuenta se registra automaticamente con el rol estudiante.

### Iniciar sesion

```text
POST /api/v1/auth/login
```

El endpoint recibe datos de formulario OAuth2:

- `username`: email del usuario.
- `password`: password del usuario.

La respuesta contiene un access token JWT.

En Swagger UI, utilizar el boton **Authorize** e introducir
el email y la password correspondientes.

Las solicitudes autenticadas utilizan:

```text
Authorization: Bearer <access_token>
```

## 11. Roles y permisos

| Operacion | Administrador | Estudiante |
|---|---|---|
| Consultar rutas y habilidades | Si | Si |
| Administrar rutas y habilidades | Si | No |
| Administrar evaluaciones | Si | No |
| Administrar preguntas y opciones | Si | No |
| Consultar respuestas correctas | Si | No |
| Gestionar estado de usuarios | Si | No |
| Adquirir habilidades manuales | No | Si |
| Realizar evaluaciones | No | Si |
| Consultar progreso propio | No | Si |
| Consultar intentos propios | No | Si |
| Consultar progreso de estudiantes | Si | No |
| Consultar intentos de estudiantes | Si | No |

La autorizacion se aplica en el backend mediante dependencias
de FastAPI. No depende de restricciones visuales de un frontend.

## 12. API REST

Prefijo principal:

```text
/api/v1
```

La API cuenta con 44 operaciones HTTP:
40 protegidas y 4 publicas, segun el esquema OpenAPI validado.

### Sistema y autenticacion

| Metodo | Endpoint | Acceso |
|---|---|---|
| GET | / | Publico |
| GET | /health | Publico |
| POST | /auth/register | Publico |
| POST | /auth/login | Publico |
| GET | /auth/me | Autenticado |

El endpoint raiz `/` no utiliza el prefijo `/api/v1`.

### Recursos educativos

Los siguientes recursos cuentan con operaciones CRUD:

| Recurso | Endpoint base |
|---|---|
| Rutas | /rutas |
| Habilidades | /habilidades |
| Evaluaciones | /evaluaciones |
| Preguntas | /preguntas |
| Opciones | /opciones |

Operaciones disponibles:

- POST: crear.
- GET: listar.
- GET por ID: consultar.
- PUT por ID: actualizar.
- DELETE por ID: eliminar cuando las reglas de negocio lo permiten.

### Administracion de usuarios

| Metodo | Endpoint |
|---|---|
| GET | /usuarios |
| GET | /usuarios/{usuario_id} |
| PUT | /usuarios/{usuario_id} |
| GET | /usuarios/{usuario_id}/progreso/rutas |
| GET | /usuarios/{usuario_id}/progreso/rutas/{ruta_id} |
| GET | /usuarios/{usuario_id}/intentos |

### Aprendizaje

| Metodo | Endpoint |
|---|---|
| GET | /aprendizaje/evaluaciones |
| GET | /aprendizaje/evaluaciones/{evaluacion_id} |
| POST | /aprendizaje/intentos |
| GET | /aprendizaje/intentos |
| POST | /aprendizaje/progreso/manual |
| GET | /aprendizaje/progreso |
| GET | /aprendizaje/progreso/rutas |
| GET | /aprendizaje/progreso/rutas/{ruta_id} |

Consultar Swagger UI para conocer los parametros, schemas,
respuestas y restricciones de cada operacion.

## 13. Flujo de aprendizaje

Ejemplo: una ruta de Desarrollo Backend con dos habilidades.

1. El administrador crea una ruta de aprendizaje.
2. Agrega una habilidad manual: Variables y tipos de datos.
3. Agrega una habilidad evaluada: Funciones en Python.
4. Configura una evaluacion con preguntas y opciones.
5. Un estudiante se registra e inicia sesion.
6. El estudiante adquiere la habilidad manual.
7. El sistema calcula un progreso del 50%.
8. El estudiante realiza la evaluacion.
9. El backend corrige las respuestas y registra el intento.
10. Si alcanza la nota minima, adquiere la habilidad evaluada.
11. El progreso de la ruta alcanza el 100%.
12. El administrador puede consultar los resultados.

```mermaid
flowchart TD
    A[Estudiante autenticado] --> B[Seleccionar habilidad]
    B --> C{Tipo de habilidad}
    C -->|Manual| D[Registrar adquisicion]
    C -->|Evaluada| E[Realizar evaluacion]
    E --> F[Corregir respuestas]
    F --> G[Registrar intento]
    G --> H{Alcanza nota minima}
    H -->|Si| D
    H -->|No| I[Conservar progreso anterior]
    D --> J[Consultar progreso actualizado]
```

## 14. Reglas de negocio

- Una habilidad pertenece a una ruta de aprendizaje.
- Una habilidad puede ser manual o evaluada.
- Las habilidades evaluadas no pueden adquirirse manualmente.
- Una evaluacion disponible requiere preguntas validas.
- Cada pregunta debe tener al menos dos opciones y exactamente
  una respuesta correcta para que la evaluacion este disponible.
- Las respuestas enviadas deben pertenecer a la pregunta indicada.
- No se permiten preguntas duplicadas en un mismo intento.
- Deben responderse todas las preguntas de la evaluacion.
- Los intentos registran calificacion y resultado de aprobacion.
- Aprobar una evaluacion permite adquirir la habilidad asociada.
- Reprobar un intento posterior no elimina una habilidad adquirida.
- El progreso de una ruta se calcula a partir de sus habilidades.
- Una ruta sin habilidades tiene progreso cero y no esta completada.
- Las rutas inactivas no estan disponibles para el aprendizaje.
- Las evaluaciones con intentos registrados tienen restricciones
  de modificacion para preservar la coherencia historica.

### Calificacion

```text
calificacion = (respuestas_correctas * 100) // total_preguntas
```

La calificacion se expresa como un entero entre 0 y 100.

### Progreso

```text
progreso = (habilidades_adquiridas / total_habilidades) * 100
```

El porcentaje se redondea a dos decimales.

Todas las habilidades tienen el mismo peso dentro de una ruta.

## 15. Seguridad

El sistema incorpora:

- Hashing bcrypt para nuevas passwords.
- Compatibilidad con hashes anteriores Argon2id.
- Validacion de longitud de passwords.
- JWT con expiracion configurable.
- Control de acceso basado en roles.
- Verificacion del estado activo del usuario.
- Restriccion de acceso a informacion de otros estudiantes.
- Schemas diferenciados para respuestas administrativas y educativas.
- Rate limiting.
- Variables de entorno para configuracion sensible.
- Credenciales excluidas del repositorio.
- Ejecucion de la aplicacion Docker con un usuario no privilegiado.

Las passwords no se almacenan en texto plano.

### Limitaciones de seguridad del MVP

El rate limiting utiliza almacenamiento en memoria, adecuado
para la instancia individual utilizada en este proyecto.

No se implementan refresh tokens, revocacion centralizada,
recuperacion de passwords ni autenticacion multifactor.

La infraestructura esta preparada para ejecucion local.
Un despliegue publico requiere configuracion adicional,
incluyendo HTTPS, gestion de secretos y politicas de respaldo.

## 16. Migraciones

Alembic administra la evolucion del esquema de PostgreSQL.

Las migraciones se aplican automaticamente durante el inicio
de los servicios Docker.

### Consultar revision actual

```bash
docker compose exec api python -m alembic current
```

### Verificar consistencia del esquema

```bash
docker compose exec api python -m alembic check
```

### Consultar historial

```bash
docker compose exec api python -m alembic history
```

El proyecto no utiliza `create_all()` como mecanismo
de inicializacion del esquema de produccion.

## 17. Testing

El proyecto incluye pruebas unitarias y de integracion.

Las pruebas cubren:

- Calificacion de evaluaciones.
- Calculo de progreso.
- Hashing y verificacion de passwords.
- Autenticacion.
- Roles y permisos.
- Gestion del catalogo educativo.
- Evaluaciones y respuestas.
- Adquisicion de habilidades.
- Historial de intentos.
- Consultas administrativas.
- Aislamiento de datos entre estudiantes.
- Rate limiting.
- Health check.

### Ejecutar pruebas mediante Docker

Desde la raiz del repositorio, con `.env` configurado:

```bash
docker compose build api
docker compose -f compose.test.yaml build
docker compose -f compose.test.yaml up --abort-on-container-exit --exit-code-from tests
```

El entorno de testing utiliza una instancia PostgreSQL independiente
y almacenamiento temporal.

No utiliza la base de datos principal de la aplicacion.

Al finalizar:

```bash
docker compose -f compose.test.yaml down
```

### Resultados de la auditoria

Resultados obtenidos el 17 de diciembre de 2026:

| Metrica | Resultado |
|---|---|
| Pruebas ejecutadas | 158 |
| Pruebas exitosas | 158 |
| Fallos | 0 |
| Cobertura global reportada | 90% |
| Archivos con cobertura completa | 41 |
| Codigo de salida | 0 |

Estos valores corresponden a una ejecucion real del entorno
de testing y pueden variar en futuras versiones.

## 18. Desarrollo local

Para trabajar sobre el codigo fuente sin ejecutar la API
dentro de Docker, se requiere Python 3.11 y una instancia
PostgreSQL independiente correctamente configurada.

En Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Configurar `DATABASE_URL` en `.env` con las credenciales
de la instancia PostgreSQL local.

Aplicar migraciones:

```bash
python -m alembic upgrade head
```

Ejecutar la API:

```bash
python -m uvicorn app.main:app --reload
```

Detener previamente el servicio API de Docker si esta
utilizando el puerto 8000.

La base de datos del contenedor principal no publica
el puerto 5432 hacia el equipo anfitrion.

### Calidad de codigo

```bash
python -m ruff check .
python -m ruff format --check .
python -m pip check
```

### Pruebas unitarias locales

```bash
python -m pytest tests/unit -q
```

Para ejecutar pruebas de integracion fuera de Docker
es necesario configurar una base de datos independiente
llamada `skilltree_test` mediante `.env.test` y aplicar
las migraciones correspondientes.

Se recomienda utilizar Docker para las pruebas de integracion.

## 19. Decisiones de diseno

- Separacion de responsabilidades mediante capas.
- Reutilizacion de servicios de negocio.
- Persistencia relacional con integridad referencial.
- Migraciones versionadas.
- Progreso calculado a partir del estado de las habilidades.
- Registro independiente de intentos.
- Autorizacion basada en roles.
- Proteccion de respuestas correctas.
- Configuracion externa mediante variables de entorno.
- Entornos de ejecucion y testing independientes.
- Desarrollo incremental mediante hitos y commits.

## 20. Alcance y limitaciones

SkillTree es un MVP backend.

No incluye actualmente:

- Frontend de usuario final.
- Certificados educativos.
- Inteligencia artificial.
- Desbloqueo de habilidades mediante prerrequisitos.
- Rol docente independiente.
- Almacenamiento individual de cada respuesta de un intento.
- Infraestructura de despliegue publico de alta disponibilidad.

Estas funcionalidades pueden incorporarse en futuras versiones.

## 21. Autoria

**Gabriela Rodriguez**

Trabajo Final - Bootcamp de Desarrollo Backend

Silicon Misiones - 2026

Proyecto: SkillTree API

Repositorio:
https://github.com/Gab-001/skilltree-api

## 22. Documentacion tecnica

- [Arquitectura de software](docs/arquitectura.md)
- [Modelo de datos y DER fisico](docs/modelo-datos.md)
- [Reglas de negocio](docs/reglas-negocio.md)
- [Seguridad](docs/seguridad.md)
- [Testing y calidad](docs/testing.md)
- [Matriz de trazabilidad](docs/trazabilidad.md)
