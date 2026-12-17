# SkillTree API - Testing y calidad

## 1. Estrategia

El proyecto utiliza pruebas unitarias y de integracion.

Las pruebas unitarias verifican componentes individuales.

Las pruebas de integracion verifican la interaccion entre
FastAPI, servicios, autenticacion, SQLAlchemy y PostgreSQL.

## 2. Herramientas

| Herramienta | Funcion |
|---|---|
| Pytest | Ejecucion de pruebas |
| pytest-cov | Medicion de cobertura |
| Coverage | Analisis de cobertura |
| TestClient | Solicitudes HTTP de prueba |
| Ruff | Analisis estatico y formato |
| Docker Compose | Entorno reproducible |
| PostgreSQL | Persistencia real de integracion |

## 3. Pruebas unitarias

| Archivo | Responsabilidad |
|---|---|
| test_calificacion.py | Calculo de calificaciones |
| test_progreso.py | Calculo del progreso |
| test_security.py | Hashing y verificacion de passwords |

Total: 34 pruebas unitarias.

## 4. Pruebas de integracion

| Archivo | Responsabilidad |
|---|---|
| test_auth.py | Registro y autenticacion |
| test_rbac.py | Roles y permisos |
| test_catalogo.py | Rutas y habilidades |
| test_evaluaciones.py | Evaluaciones, preguntas y opciones |
| test_aprendizaje.py | Motor educativo |
| test_progreso_rutas.py | Progreso por ruta |
| test_historial.py | Historial de intentos |
| test_rate_limit.py | Limites de solicitudes |
| test_health.py | Estado del sistema |
| test_progreso_admin.py | Consultas administrativas y aislamiento |

Total: 124 pruebas de integracion.

## 5. Fixtures

Las fixtures proporcionan componentes reutilizables:

- Motor de base de datos de testing.
- Sesiones SQLAlchemy.
- Cliente HTTP.
- Usuarios administradores.
- Usuarios estudiantes.
- Headers de autenticacion.
- Contenido educativo de prueba.

La dependencia get_db se sustituye durante las pruebas
para utilizar la sesion correspondiente al entorno de testing.

## 6. Aislamiento

Las pruebas de integracion utilizan una base de datos
independiente denominada skilltree_test.

Las sesiones de prueba utilizan transacciones y savepoints.

Al finalizar cada prueba se revierte la transaccion externa.

Esto permite verificar operaciones que realizan commit
sin conservar sus modificaciones entre pruebas.

## 7. Entorno Docker

```mermaid
flowchart LR
    TEST[Contenedor Pytest] --> DB[(PostgreSQL testing)]
    DB --> TMP[Almacenamiento temporal]
    MIG[Alembic] --> DB
    TEST --> COV[Reporte de cobertura]
```

El entorno de testing utiliza almacenamiento temporal
y no comparte la base de datos principal.

Antes de ejecutar las pruebas se aplican las migraciones
y se verifica la consistencia del esquema.

## 8. Ejecucion completa

```bash
docker compose build api
docker compose -f compose.test.yaml build
docker compose -f compose.test.yaml up --abort-on-container-exit --exit-code-from tests
```

Es importante reconstruir primero la imagen de la aplicacion,
porque la imagen de testing deriva de ella.

Al finalizar:

```bash
docker compose -f compose.test.yaml down
```

## 9. Calidad estatica

```bash
python -m ruff check .
python -m ruff format --check .
python -m pip check
```

## 10. Resultados obtenidos

Auditoria del 17 de diciembre de 2026:

| Metrica | Resultado |
|---|---|
| Pruebas unitarias | 34 |
| Pruebas de integracion | 124 |
| Total | 158 |
| Exitosas | 158 |
| Fallidas | 0 |
| Cobertura global reportada | 90% |
| Sentencias analizadas | 1143 |
| Sentencias sin cubrir | 97 |
| Ramas analizadas | 136 |
| Ramas parcialmente cubiertas | 20 |
| Archivos con cobertura completa | 41 |
| Duracion de la ejecucion | 92.04 segundos |
| Codigo de salida | 0 |

## 11. Interpretacion de cobertura

La cobertura indica que partes del codigo fueron ejecutadas
durante las pruebas.

Una cobertura del 90% no garantiza la ausencia de errores.

Tampoco significa que se hayan probado todas las combinaciones
posibles de entradas y estados del sistema.

El valor reportado corresponde a una ejecucion con
medicion de sentencias y ramas.

## 12. Pruebas pendientes para una evolucion futura

- Pruebas de carga.
- Pruebas de estres.
- Pruebas sistematicas de concurrencia.
- Auditorias externas de seguridad.
- Pruebas de recuperacion ante fallos.
- Pruebas de despliegue distribuido.

Estas pruebas exceden la estrategia implementada para el MVP.

## 13. Validacion desde un clon limpio

Fecha: 17 de diciembre de 2026.

Se clono el repositorio en un directorio independiente,
utilizando una configuracion nueva y un proyecto Docker separado.

Resultado de las pruebas automatizadas:

- Total: 158.
- Exitosas: 158.
- Fallidas: 0.

La validacion demuestra que las pruebas pueden ejecutarse
desde un clon limpio sin depender del entorno virtual
ni de la base de datos original.

La comprobacion se realizo en el mismo equipo fisico.
