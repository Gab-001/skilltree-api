# SkillTree API - Seguridad

## 1. Objetivo

Proteger las credenciales, controlar el acceso a los recursos
y garantizar el aislamiento de informacion entre estudiantes.

## 2. Autenticacion

SkillTree utiliza JWT como mecanismo de autenticacion.

El login recibe las credenciales mediante un formulario OAuth2.

Si son validas, genera un access token firmado.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as API
    participant DB as PostgreSQL

    U->>A: Email y password
    A->>DB: Consultar usuario
    DB-->>A: Usuario y hash
    A->>A: Verificar password
    A->>A: Generar JWT
    A-->>U: Access token
    U->>A: Solicitud con Bearer token
    A->>A: Validar token
    A->>DB: Verificar usuario activo
    A-->>U: Respuesta autorizada
```

## 3. Hashing de passwords

Las passwords nuevas se almacenan mediante bcrypt.

El sistema mantiene compatibilidad con hashes anteriores Argon2id.

El limite de bcrypt es de 72 bytes, por lo que se valida
la longitud de las nuevas passwords en UTF-8.

Las passwords anteriores de Argon2id pueden verificarse
sin aplicarles el limite especifico de bcrypt.

No se almacenan passwords en texto plano.

No se implementa una migracion automatica de hashes anteriores.

## 4. Tokens JWT

Configuracion:

| Variable | Funcion |
|---|---|
| JWT_SECRET_KEY | Clave de firma |
| JWT_ALGORITHM | Algoritmo HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Duracion del token |

La duracion predeterminada es de 30 minutos.

La clave de firma requiere al menos 64 caracteres.

El token contiene:

- sub: identificador del usuario.
- iat: fecha de emision.
- exp: fecha de expiracion.
- type: tipo de token.

JWT firmado no significa JWT cifrado.

No deben incluirse passwords ni informacion sensible
en el contenido del token.

## 5. Autorizacion RBAC

RBAC significa Role-Based Access Control.

Los roles implementados son:

- administrador
- estudiante

Las dependencias de FastAPI verifican los permisos
antes de ejecutar las operaciones protegidas.

Dependencias principales:

- get_current_user
- require_admin
- require_student

## 6. Aislamiento de datos

Las operaciones de aprendizaje utilizan el identificador
del usuario autenticado.

El estudiante no puede seleccionar arbitrariamente
la identidad de otro estudiante.

Los endpoints administrativos permiten seleccionar
un estudiante solamente despues de verificar el rol administrador.

## 7. Proteccion de respuestas correctas

Se utilizan schemas de salida diferenciados.

Los administradores pueden consultar el campo es_correcta.

Los estudiantes reciben las opciones sin dicho indicador.

Esta proteccion se aplica en el backend.

## 8. Rate limiting

Se utiliza SlowAPI para limitar solicitudes por direccion IP.

| Operacion | Limite |
|---|---|
| Registro | 5 por minuto |
| Login | 10 por minuto |
| Registrar intento | 30 por minuto |
| Adquirir habilidad manual | 30 por minuto |
| Limite predeterminado | 120 por minuto |

El health check esta exento del limite.

El almacenamiento de contadores es en memoria.

Los limites son adecuados para la instancia individual del MVP,
pero no constituyen un sistema distribuido de proteccion.

## 9. Gestion de secretos

Los archivos sensibles no deben incorporarse al repositorio:

- .env
- .env.docker
- .env.test

Los archivos de ejemplo contienen valores de referencia.

El script scripts/setup.ps1 genera credenciales aleatorias
mediante un generador criptografico.

Si existe un archivo .env, el script no lo sobrescribe.

## 10. Seguridad de infraestructura

- La API Docker se ejecuta con un usuario no privilegiado.
- PostgreSQL no publica su puerto hacia el anfitrion.
- La API escucha en la interfaz local del anfitrion.
- Las pruebas utilizan una base de datos independiente.
- Los archivos de entorno se excluyen del contexto Docker.

## 11. Limitaciones

El MVP no incluye:

- HTTPS configurado para despliegue publico.
- Refresh tokens.
- Revocacion centralizada de tokens.
- Recuperacion de passwords.
- Autenticacion multifactor.
- Rate limiting distribuido.
- Auditoria avanzada de eventos de seguridad.

La desactivacion de una cuenta impide utilizar sus tokens
mientras la cuenta permanezca inactiva.

Si se reactiva, un token anterior podria volver a ser valido
si todavia no ha expirado.

Estas limitaciones deben considerarse antes de un despliegue publico.

## 12. Archivos principales

- app/core/security.py
- app/core/security_config.py
- app/core/config.py
- app/core/rate_limit.py
- app/api/dependencies.py
- app/services/usuario_service.py
- app/schemas/usuario.py
- app/api/v1/endpoints/auth.py
- tests/unit/test_security.py
- tests/integration/test_auth.py
- tests/integration/test_rbac.py
- tests/integration/test_rate_limit.py
- tests/integration/test_progreso_admin.py
