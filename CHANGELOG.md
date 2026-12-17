# Changelog

Todos los cambios relevantes de SkillTree API se documentaran
en este archivo.

## [1.0.0] - 2026-12-17

Primera version estable del MVP de SkillTree API.

### Funcionalidades

- Registro y autenticacion de usuarios.
- Autorizacion basada en roles.
- Administracion de rutas de aprendizaje.
- Gestion de habilidades manuales y evaluadas.
- Gestion de evaluaciones, preguntas y opciones.
- Correccion automatica de evaluaciones.
- Registro e historial de intentos.
- Adquisicion de habilidades.
- Calculo dinamico del progreso.
- Consultas administrativas de estudiantes.

### Seguridad

- Hashing de passwords mediante bcrypt.
- Compatibilidad con hashes Argon2id anteriores.
- Autenticacion JWT.
- Control de acceso RBAC.
- Rate limiting.
- Configuracion mediante Pydantic Settings.
- Aislamiento de informacion entre estudiantes.

### Infraestructura

- PostgreSQL 15.
- SQLAlchemy y Alembic.
- Docker y Docker Compose.
- Migraciones automaticas.
- Health checks.
- Persistencia mediante volumen Docker.
- Entorno independiente de testing.
- Script de configuracion inicial.

### Calidad

- 158 pruebas automatizadas exitosas.
- 34 pruebas unitarias.
- 124 pruebas de integracion.
- 90% de cobertura.
- 1144 sentencias analizadas.
- 41 archivos con cobertura completa.
- Ruff sin errores.
- Dependencias verificadas.
- Testing exitoso desde un clon limpio.

### Documentacion

- README.
- Arquitectura de software.
- Modelo de datos y DER fisico.
- Reglas de negocio.
- Seguridad.
- Testing y calidad.
- Matriz de trazabilidad.

### Alcance

Version correspondiente al MVP del Trabajo Final
del Bootcamp Backend de Silicon Misiones.
