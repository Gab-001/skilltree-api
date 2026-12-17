# SkillTree API - Arquitectura de software

## 1. Enfoque arquitectonico

SkillTree utiliza una arquitectura monolitica modular organizada
por capas.

La aplicacion se ejecuta como un unico backend, pero sus
responsabilidades se distribuyen entre modulos especializados.

No se trata de una arquitectura de microservicios ni de una
implementacion estricta de Clean Architecture.

## 2. Componentes principales

```mermaid
flowchart TD
    CLIENTE[Cliente HTTP / Swagger UI]
    CLIENTE --> FASTAPI[FastAPI]
    FASTAPI --> MIDDLEWARE[Middleware y rate limiting]
    MIDDLEWARE --> ROUTER[API Router v1]
    ROUTER --> ENDPOINTS[Endpoints]
    ENDPOINTS --> DEP[Dependencias de seguridad]
    ENDPOINTS --> SCHEMAS[Schemas Pydantic]
    ENDPOINTS --> SERVICES[Servicios de negocio]
    DEP --> SECURITY[JWT y hashing]
    DEP --> SESSION[Sesion SQLAlchemy]
    SERVICES --> SESSION
    SERVICES --> MODELS[Modelos ORM]
    SESSION --> DB[(PostgreSQL)]
    MODELS -. Mapeo relacional .-> DB
    ALEMBIC[Alembic] --> DB
    CONFIG[Pydantic Settings] --> SECURITY
    CONFIG --> SESSION
```

## 3. Capas y responsabilidades

### Presentacion HTTP

Ubicacion: app/api/v1/endpoints/

Responsabilidades:

- Definir rutas HTTP.
- Recibir parametros y cuerpos de solicitudes.
- Declarar dependencias.
- Invocar servicios.
- Definir modelos de respuesta.
- Gestionar codigos de estado HTTP.

### Validacion y serializacion

Ubicacion: app/schemas/

Utiliza Pydantic para:

- Validar entradas.
- Restringir valores permitidos.
- Definir contratos de la API.
- Serializar objetos.
- Controlar los campos expuestos al cliente.

Los schemas no representan directamente las tablas de PostgreSQL.

### Logica de negocio

Ubicacion: app/services/

Implementa:

- Gestion del catalogo educativo.
- Autenticacion de usuarios.
- Gestion de evaluaciones.
- Correccion de respuestas.
- Registro de intentos.
- Adquisicion de habilidades.
- Calculo del progreso.

Los servicios son reutilizados por diferentes endpoints.

### Persistencia

Ubicaciones: app/models/ y app/db/

Responsabilidades:

- Definir entidades ORM.
- Establecer relaciones.
- Configurar el motor de base de datos.
- Administrar sesiones.
- Ejecutar operaciones mediante SQLAlchemy.
- Gestionar transacciones.

El proyecto utiliza SQLAlchemy directamente desde los servicios.
No incorpora una capa Repository independiente.

### Infraestructura transversal

Ubicacion: app/core/

Centraliza:

- Configuracion mediante variables de entorno.
- Hashing y verificacion de passwords.
- Generacion y validacion de JWT.
- Rate limiting.

## 4. Inyeccion de dependencias

FastAPI utiliza Depends para resolver componentes requeridos
durante el procesamiento de solicitudes.

Dependencias principales:

- get_db: proporciona una sesion de base de datos.
- get_current_user: identifica al usuario autenticado.
- require_admin: exige el rol administrador.
- require_student: exige el rol estudiante.

La inyeccion de dependencias facilita la reutilizacion y
permite sustituir componentes durante las pruebas.

## 5. Ciclo de una solicitud autenticada

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as FastAPI
    participant D as Dependencias
    participant S as Servicio
    participant DB as PostgreSQL

    C->>A: Solicitud HTTP con JWT
    A->>D: Resolver dependencias
    D->>D: Validar token
    D->>DB: Consultar usuario
    DB-->>D: Usuario y rol
    D->>D: Verificar permisos
    D-->>A: Usuario autorizado
    A->>S: Ejecutar operacion
    S->>DB: Consultar o modificar datos
    DB-->>S: Resultado
    S-->>A: Resultado de negocio
    A-->>C: Respuesta HTTP serializada
```

El diagrama representa el flujo logico exitoso.
El orden concreto de resolucion de dependencias y validacion
puede variar segun la operacion.

## 6. Registro de un intento

```mermaid
sequenceDiagram
    participant E as Estudiante
    participant API as Endpoint
    participant S as IntentoService
    participant P as ProgresoService
    participant DB as PostgreSQL

    E->>API: Enviar respuestas
    API->>S: Registrar intento
    S->>DB: Consultar y bloquear evaluacion
    S->>S: Validar respuestas
    S->>S: Calcular calificacion
    S->>DB: Registrar intento
    alt Evaluacion aprobada
        S->>P: Adquirir habilidad
        P->>DB: Insertar o actualizar progreso
    end
    S->>DB: Confirmar transaccion
    S-->>API: Intento registrado
    API-->>E: Resultado de evaluacion
```

El registro del intento y la adquisicion de la habilidad
se gestionan dentro de la misma transaccion de negocio.

## 7. Reutilizacion de servicios

Las consultas de progreso e historial se implementan mediante
servicios compartidos.

```mermaid
flowchart LR
    E[Endpoint estudiante] --> P[Servicios compartidos]
    A[Endpoint administrador] --> P
    P --> DB[(PostgreSQL)]
```

El estudiante utiliza su propia identidad autenticada.

El administrador puede seleccionar el identificador de un
estudiante existente.

La diferencia se encuentra en la autorizacion y la identidad
consultada, no en la formula de progreso.

## 8. Infraestructura de ejecucion

```mermaid
flowchart TD
    U[Cliente local] --> API[Contenedor API]
    API --> DB[Contenedor PostgreSQL]
    MIG[Contenedor Migraciones] --> DB
    MIG -. Finalizacion exitosa .-> API
    DB --> VOL[(Volumen persistente)]
```

Docker Compose coordina:

1. Inicio de PostgreSQL.
2. Verificacion de disponibilidad de la base de datos.
3. Aplicacion de migraciones.
4. Inicio de la API.
5. Verificacion del estado de salud de la API.

## 9. Infraestructura de testing

El entorno de pruebas utiliza:

- Una imagen derivada de la imagen de aplicacion.
- Dependencias adicionales de desarrollo.
- Una instancia PostgreSQL independiente.
- Almacenamiento temporal para la base de datos.
- Migraciones reales.
- Pytest y Coverage.

La separacion evita que las pruebas de integracion modifiquen
los datos de la aplicacion principal.

## 10. Decisiones arquitectonicas

| Decision | Justificacion |
|---|---|
| Monolito modular | Reducir complejidad operativa del MVP |
| Separacion por capas | Organizar responsabilidades |
| Servicios reutilizables | Evitar duplicacion de logica |
| PostgreSQL | Integridad y transacciones relacionales |
| SQLAlchemy | Mapeo ORM y gestion de persistencia |
| Alembic | Versionado del esquema |
| Pydantic | Contratos y validacion de datos |
| JWT | Autenticacion mediante tokens |
| Docker Compose | Reproducibilidad del entorno |
| Pytest | Verificacion automatizada |

## 11. Limitaciones y evolucion

La arquitectura actual no incorpora:

- Microservicios.
- Colas de mensajes.
- Cache distribuida.
- Repository Pattern independiente.
- Observabilidad distribuida.
- Infraestructura de alta disponibilidad.

Estas capacidades no son necesarias para el alcance actual.

Su incorporacion futura debera responder a necesidades
concretas del sistema y no solamente a preferencias tecnologicas.
