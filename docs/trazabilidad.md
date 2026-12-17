# SkillTree API - Matriz de trazabilidad

## 1. Objetivo

Relacionar los requerimientos del SRS de SkillTree con
los componentes implementados y sus evidencias de validacion.

## 2. Requerimientos funcionales

| ID | Requerimiento | Implementacion | Evidencia |
|---|---|---|---|
| RF-01 | Registro y autenticacion | auth.py, usuario_service.py, crear_admin.py | test_auth.py |
| RF-02 | Administracion de rutas | rutas.py, ruta_service.py | test_catalogo.py |
| RF-03 | Administracion de habilidades | habilidades.py, habilidad_service.py | test_catalogo.py |
| RF-04 | Gestion de evaluaciones | evaluaciones.py, preguntas.py, opciones.py | test_evaluaciones.py |
| RF-05 | Consulta de contenido educativo | aprendizaje.py, aprendizaje_service.py | test_aprendizaje.py, test_rbac.py |
| RF-06 | Adquisicion de habilidades manuales | progreso_service.py | test_aprendizaje.py |
| RF-07 | Correccion y registro de intentos | intento_service.py | test_calificacion.py, test_aprendizaje.py |
| RF-08 | Adquisicion por aprobacion | intento_service.py, progreso_service.py | test_aprendizaje.py |
| RF-09 | Progreso e historial de estudiantes | progreso_ruta_service.py, intento_service.py, usuarios.py | test_progreso_rutas.py, test_historial.py, test_progreso_admin.py |

## 3. Requerimientos no funcionales

| ID | Requerimiento | Implementacion | Evidencia |
|---|---|---|---|
| RNF-01 | PostgreSQL mediante Docker | compose.yaml | Servicio db healthy |
| RNF-02 | SQLAlchemy y Alembic | app/models, alembic | Migraciones y alembic check |
| RNF-03 | Roles diferenciados | dependencies.py | test_rbac.py |
| RNF-04 | bcrypt y JWT | security.py, security_config.py | test_security.py, test_auth.py |
| RNF-05 | Rate limiting | rate_limit.py | test_rate_limit.py |
| RNF-06 | Pydantic Settings | config.py, security_config.py | Configuracion externa y ejecucion Docker |
| RNF-07 | Calidad de codigo | pyproject.toml | Ruff sin errores |
| RNF-08 | Inicio mediante Docker Compose | compose.yaml, scripts/setup.ps1 | Arranque local y clon limpio validados |

## 4. Evidencias generales

- 44 operaciones HTTP.
- 40 operaciones protegidas.
- 4 operaciones publicas.
- 8 tablas del dominio.
- 2 migraciones versionadas.
- 158 pruebas automatizadas exitosas.
- 90% de cobertura global reportada.
- API y PostgreSQL con estado healthy.
- Migraciones aplicadas correctamente.
- Sin operaciones de migracion pendientes detectadas.
- Archivos sensibles excluidos del control de versiones.

## 5. Criterios de aceptacion

| Criterio | Estado |
|---|---|
| Requerimientos funcionales implementados | Validacion tecnica realizada |
| Requerimientos no funcionales implementados | Validacion tecnica local realizada |
| README con instrucciones | Incorporado |
| Repositorio versionado | Incorporado |
| Instalacion desde otro entorno | Clon limpio validado en el mismo equipo; otro equipo pendiente |
| Acceso del evaluador al repositorio | Pendiente de confirmacion |

## 6. Alcance excluido

- Frontend.
- Certificados.
- Inteligencia artificial.
- Prerrequisitos entre habilidades.
- Rol docente independiente.
- Persistencia individual de respuestas.

## 7. Referencias

- SRS del proyecto SkillTree API.
- Codigo fuente del repositorio.
- Esquema OpenAPI.
- Migraciones Alembic.
- Pruebas automatizadas.
- Resultados de auditoria del 17 de diciembre de 2026.

La matriz debe actualizarse si cambian los requerimientos,
la implementacion o las evidencias de validacion.
