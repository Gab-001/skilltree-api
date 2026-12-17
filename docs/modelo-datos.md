# SkillTree API - Modelo de datos

## 1. Introduccion

SkillTree utiliza PostgreSQL 15 como sistema de gestion de base
de datos relacional, SQLAlchemy como ORM y Alembic para gestionar
la evolucion del esquema.

El modelo contiene ocho tablas de dominio, 37 columnas,
ocho claves primarias, ocho claves foraneas, cinco restricciones
de unicidad adicionales a las claves primarias y seis restricciones CHECK.

La tabla alembic_version pertenece a la infraestructura de migraciones
y no forma parte del dominio educativo.

## 2. Diagrama entidad-relacion fisico

```mermaid
erDiagram
    usuarios ||--o{ progresos_habilidad : registra
    usuarios ||--o{ intentos : realiza
    rutas_aprendizaje ||--o{ habilidades : contiene
    habilidades ||--o{ progresos_habilidad : posee
    habilidades ||--o| evaluaciones : dispone
    evaluaciones ||--o{ preguntas : contiene
    evaluaciones ||--o{ intentos : recibe
    preguntas ||--o{ opciones : ofrece

    usuarios {
        integer id PK
        varchar(255) email UK
        varchar(255) password_hash
        varchar(20) rol
        boolean activo
    }

    rutas_aprendizaje {
        integer id PK
        varchar(150) nombre UK
        text descripcion "Nullable"
        boolean activa
    }

    habilidades {
        integer id PK
        varchar(150) nombre
        text descripcion "Nullable"
        varchar(20) tipo
        integer ruta_id FK
    }

    progresos_habilidad {
        integer id PK
        integer usuario_id FK
        integer habilidad_id FK
        varchar(20) estado
        timestamptz fecha "Nullable"
    }

    evaluaciones {
        integer id PK
        varchar(150) titulo
        integer nota_minima_aprobacion
        integer habilidad_id FK,UK
    }

    preguntas {
        integer id PK
        varchar(500) enunciado
        integer orden
        integer evaluacion_id FK
    }

    opciones {
        integer id PK
        varchar(500) texto
        boolean es_correcta
        integer pregunta_id FK
    }

    intentos {
        integer id PK
        timestamptz fecha
        integer calificacion
        boolean aprobado
        integer usuario_id FK
        integer evaluacion_id FK
    }
```

## 3. Diccionario de datos

### usuarios

Representa las cuentas registradas en la plataforma.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| email | VARCHAR(255) | No | UNIQUE |
| password_hash | VARCHAR(255) | No | Hash de password |
| rol | VARCHAR(20) | No | CHECK |
| activo | BOOLEAN | No | Estado de la cuenta |

### rutas_aprendizaje

Agrupa las habilidades correspondientes a una trayectoria educativa.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| nombre | VARCHAR(150) | No | UNIQUE |
| descripcion | TEXT | Si | Opcional |
| activa | BOOLEAN | No | Estado de la ruta |

### habilidades

Representa las competencias que pueden adquirir los estudiantes.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| nombre | VARCHAR(150) | No | Obligatorio |
| descripcion | TEXT | Si | Opcional |
| tipo | VARCHAR(20) | No | CHECK |
| ruta_id | INTEGER | No | FK rutas_aprendizaje.id |

### progresos_habilidad

Resuelve la relacion muchos a muchos entre usuarios y habilidades.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| usuario_id | INTEGER | No | FK usuarios.id |
| habilidad_id | INTEGER | No | FK habilidades.id |
| estado | VARCHAR(20) | No | CHECK |
| fecha | TIMESTAMPTZ | Si | Fecha de progreso |

La combinacion usuario_id y habilidad_id debe ser unica.

### evaluaciones

Define la evaluacion correspondiente a una habilidad.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| titulo | VARCHAR(150) | No | Obligatorio |
| nota_minima_aprobacion | INTEGER | No | CHECK |
| habilidad_id | INTEGER | No | FK y UNIQUE |

La unicidad de habilidad_id garantiza que una habilidad
no pueda tener mas de una evaluacion.

### preguntas

Contiene los enunciados de cada evaluacion.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| enunciado | VARCHAR(500) | No | Obligatorio |
| orden | INTEGER | No | CHECK |
| evaluacion_id | INTEGER | No | FK evaluaciones.id |

La combinacion evaluacion_id y orden debe ser unica.

### opciones

Representa las respuestas posibles de una pregunta.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| texto | VARCHAR(500) | No | Obligatorio |
| es_correcta | BOOLEAN | No | Indicador de respuesta correcta |
| pregunta_id | INTEGER | No | FK preguntas.id |

### intentos

Conserva el historial de evaluaciones realizadas.

| Campo | Tipo PostgreSQL | Nullable | Restriccion |
|---|---|---|---|
| id | INTEGER | No | PK |
| fecha | TIMESTAMPTZ | No | Fecha del intento |
| calificacion | INTEGER | No | CHECK |
| aprobado | BOOLEAN | No | Resultado |
| usuario_id | INTEGER | No | FK usuarios.id |
| evaluacion_id | INTEGER | No | FK evaluaciones.id |

## 4. Cardinalidades

| Entidad origen | Entidad destino | Cardinalidad |
|---|---|---|
| RutaAprendizaje | Habilidad | 1 a 0..N |
| Habilidad | Evaluacion | 1 a 0..1 |
| Evaluacion | Pregunta | 1 a 0..N |
| Pregunta | Opcion | 1 a 0..N |
| Usuario | ProgresoHabilidad | 1 a 0..N |
| Habilidad | ProgresoHabilidad | 1 a 0..N |
| Usuario | Intento | 1 a 0..N |
| Evaluacion | Intento | 1 a 0..N |

Las cardinalidades representan las restricciones estructurales
de la base de datos.

Una evaluacion puede existir temporalmente sin preguntas mientras
el administrador configura su contenido. Su disponibilidad para
los estudiantes depende de las validaciones de negocio.

## 5. Restricciones CHECK

| Restriccion | Tabla | Regla |
|---|---|---|
| ck_usuarios_rol | usuarios | administrador o estudiante |
| ck_habilidades_tipo | habilidades | manual o evaluada |
| ck_evaluaciones_nota_minima | evaluaciones | Entre 0 y 100 |
| ck_progresos_estado | progresos_habilidad | pendiente o adquirida |
| ck_intentos_calificacion | intentos | Entre 0 y 100 |
| ck_preguntas_orden_positivo | preguntas | orden > 0 |

## 6. Restricciones UNIQUE

| Tabla | Columnas | Proposito |
|---|---|---|
| usuarios | email | Evitar cuentas duplicadas |
| rutas_aprendizaje | nombre | Evitar nombres duplicados |
| evaluaciones | habilidad_id | Una evaluacion por habilidad |
| preguntas | evaluacion_id, orden | Evitar posiciones duplicadas |
| progresos_habilidad | usuario_id, habilidad_id | Un progreso por usuario y habilidad |

Las restricciones compuestas se aplican a la combinacion
de columnas y no a cada columna de manera independiente.

## 7. Valores predeterminados

Los modelos SQLAlchemy definen los siguientes valores mediante
el parametro default de mapped_column:

| Tabla | Campo | Valor |
|---|---|---|
| usuarios | rol | estudiante |
| usuarios | activo | True |
| rutas_aprendizaje | activa | True |
| progresos_habilidad | estado | pendiente |
| opciones | es_correcta | False |
| intentos | fecha | Fecha actual UTC |
| intentos | calificacion | 0 |
| intentos | aprobado | False |

Estos valores son gestionados por SQLAlchemy.

Las migraciones actuales no declaran server_default para
estos campos. Por lo tanto, no deben interpretarse como
valores DEFAULT definidos directamente en PostgreSQL.

## 8. Integridad referencial

Las claves foraneas garantizan que los registros relacionados
referencien entidades existentes.

Las migraciones no declaran eliminacion en cascada mediante
ON DELETE CASCADE.

La aplicacion controla las operaciones de eliminacion y
las dependencias entre entidades mediante sus servicios.

Esta estrategia permite proteger informacion historica y
evitar eliminaciones accidentales de registros relacionados.

## 9. Normalizacion

El modelo separa las entidades segun sus responsabilidades
y utiliza claves foraneas para representar sus relaciones.

La entidad ProgresoHabilidad resuelve una relacion N:M.

El porcentaje de progreso de una ruta no se almacena como
un campo independiente. Se calcula a partir de las habilidades
existentes y del estado de adquisicion del estudiante.

Esto evita mantener un porcentaje redundante que podria
quedar desactualizado al modificar una ruta.

La calificacion y el resultado de un intento si se almacenan
para preservar el historial de evaluaciones realizadas.

## 10. Integridad estructural y reglas de negocio

PostgreSQL garantiza:

- Existencia de claves primarias.
- Integridad de claves foraneas.
- Unicidad de registros segun las restricciones declaradas.
- Valores permitidos por restricciones CHECK.
- Nulabilidad y tipos de datos.

La capa de servicios garantiza:

- Permisos de administradores y estudiantes.
- Adquisicion correcta de habilidades.
- Disponibilidad de evaluaciones completas.
- Existencia de exactamente una opcion correcta por pregunta
  en las evaluaciones disponibles.
- Correspondencia entre preguntas y respuestas enviadas.
- Calificacion automatica.
- Actualizacion del progreso.
- Proteccion del historial de intentos.

La integridad estructural no reemplaza las reglas de negocio.

## 11. Migraciones

| Revision | Descripcion |
|---|---|
| 167946e9de2d | Creacion del esquema inicial de ocho tablas |
| 84a76fce8b87 | Restriccion UNIQUE sobre el nombre de las rutas |

```mermaid
flowchart LR
    A[Base de datos vacia] --> B[167946e9de2d]
    B --> C[84a76fce8b87]
    C --> D[HEAD]
```

Comandos de verificacion:

```bash
docker compose exec api python -m alembic current
docker compose exec api python -m alembic history
docker compose exec api python -m alembic check
```

## 12. Fuentes de implementacion

- app/models/
- app/db/base.py
- app/db/session.py
- alembic/env.py
- alembic/versions/167946e9de2d_crear_esquema_inicial_skilltree.py
- alembic/versions/84a76fce8b87_agregar_unicidad_al_nombre_de_rutas.py

Documento correspondiente al MVP de SkillTree API.
