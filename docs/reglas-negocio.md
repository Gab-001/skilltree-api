# SkillTree API - Reglas de negocio

## 1. Usuarios

- El registro publico crea exclusivamente estudiantes.
- Los administradores se crean mediante un script independiente.
- El email debe ser unico.
- Los usuarios inactivos no pueden autenticarse ni utilizar endpoints protegidos.
- El cambio de rol no esta habilitado en el MVP.
- Un administrador no puede desactivar su propia cuenta.

## 2. Rutas de aprendizaje

- Cada ruta tiene un nombre unico.
- Una ruta puede contener multiples habilidades.
- Las rutas inactivas no estan disponibles para el aprendizaje.
- No se permite eliminar rutas con habilidades asociadas.

## 3. Habilidades

Existen dos tipos:

- Manual: el estudiante registra directamente su adquisicion.
- Evaluada: requiere aprobar una evaluacion.

Una habilidad evaluada no puede adquirirse mediante el endpoint manual.

No se permite cambiar el tipo o la ruta de una habilidad cuando
existen evaluaciones o progresos asociados.

## 4. Evaluaciones

- Una habilidad puede tener como maximo una evaluacion.
- Solo las habilidades evaluadas pueden tener evaluaciones.
- La nota minima de aprobacion debe estar entre 0 y 100.
- Una evaluacion disponible debe contener al menos una pregunta.
- Cada pregunta debe tener al menos dos opciones.
- Cada pregunta debe tener exactamente una opcion correcta.
- Los estudiantes no reciben el indicador de respuesta correcta.

## 5. Validacion de respuestas

Para registrar un intento:

- Deben responderse todas las preguntas.
- No se permiten preguntas duplicadas.
- Cada opcion debe pertenecer a la pregunta correspondiente.
- La evaluacion debe estar disponible.
- El usuario debe tener rol estudiante.

Las solicitudes invalidas no deben generar intentos validos.

## 6. Calificacion

La calificacion se calcula mediante division entera:

    calificacion = (aciertos * 100) // total_preguntas

Ejemplos:

| Aciertos | Preguntas | Calificacion |
|---|---|---|
| 0 | 3 | 0 |
| 1 | 3 | 33 |
| 2 | 3 | 66 |
| 3 | 3 | 100 |

Un intento se aprueba cuando:

    calificacion >= nota_minima_aprobacion

## 7. Adquisicion de habilidades

La adquisicion de una habilidad evaluada ocurre automaticamente
cuando el estudiante aprueba su evaluacion.

El intento y la adquisicion se gestionan dentro de la misma
transaccion de negocio.

La combinacion usuario y habilidad es unica.

Repetir una adquisicion no debe generar registros duplicados.

Un intento desaprobado posterior no elimina una habilidad adquirida.

## 8. Progreso por ruta

El progreso se calcula dinamicamente:

    porcentaje = (adquiridas / total_habilidades) * 100

Todas las habilidades tienen el mismo peso.

El resultado se redondea a dos decimales.

| Total | Adquiridas | Progreso | Completada |
|---|---|---|---|
| 0 | 0 | 0% | No |
| 4 | 1 | 25% | No |
| 4 | 2 | 50% | No |
| 4 | 4 | 100% | Si |

Una habilidad sin registro de adquisicion se considera pendiente.

El porcentaje no se almacena como un atributo independiente.

Modificar el contenido de una ruta puede cambiar su porcentaje
de progreso, porque el calculo utiliza las habilidades actuales.

## 9. Historial

Cada intento conserva:

- Usuario.
- Evaluacion.
- Fecha.
- Calificacion.
- Resultado de aprobacion.

No se almacenan individualmente las respuestas enviadas.

Las evaluaciones con intentos registrados tienen restricciones
de modificacion para proteger la coherencia historica.

## 10. Consultas administrativas

Los administradores pueden consultar:

- Progreso de estudiantes por ruta.
- Detalle de habilidades adquiridas y pendientes.
- Historial de intentos.

Estas operaciones son exclusivamente de lectura.

Se permite consultar estudiantes desactivados.

Los estudiantes solo pueden consultar su propia informacion.

## 11. Codigos HTTP

| Codigo | Significado |
|---|---|
| 200 | Operacion exitosa |
| 201 | Recurso creado |
| 204 | Eliminacion exitosa sin contenido |
| 401 | Autenticacion requerida o invalida |
| 403 | Permisos insuficientes |
| 404 | Recurso inexistente o no disponible |
| 409 | Conflicto con reglas de negocio |
| 422 | Datos o respuestas invalidas |
| 429 | Limite de solicitudes excedido |
| 503 | Base de datos no disponible |

## 12. Implementacion

Las reglas se implementan principalmente en:

- app/services/usuario_service.py
- app/services/ruta_service.py
- app/services/habilidad_service.py
- app/services/evaluacion_service.py
- app/services/aprendizaje_service.py
- app/services/intento_service.py
- app/services/progreso_service.py
- app/services/progreso_ruta_service.py
