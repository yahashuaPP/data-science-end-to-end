# Semana 2, Sesión 1: Formulación de problemas de negocio y métricas de éxito

> Objetivo: traducir el problema de negocio de tu proyecto propio en un problema de ciencia de datos con una métrica de éxito medible y un criterio de decisión explícito.

**Lectura previa de esta sesión:** ["Data Science: How to Frame the Business Problems as Machine-Learning Problems (Part I)"](https://vinaysays.medium.com/data-science-how-to-frame-the-business-problems-as-machine-learning-problems-part-i-f4c71993f147), Vinay Roy.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Lectura:

**¿Qué pasos sugiere el artículo antes de convertir un problema de negocio en un proyecto de machine learning?**

Definir el objetivo de negocio, traducirlo a una predicción concreta y medible, comprobar que existan los datos para esa predicción, definir una métrica de éxito y decidir qué acción se toma con la predicción.

**¿Por qué, según el artículo, a veces conviene preferir una solución basada en reglas simples en vez de un modelo?**

Porque una regla simple es más barata, más fácil de explicar y de mantener, y a veces resuelve el problema casi igual de bien. Un modelo se justifica solo si mejora claramente sobre la regla.

## Ejercicio 1: un servicio de streaming

Enunciado: un servicio de streaming quiere reducir cuántos usuarios cancelan su suscripción cada mes.

**Respuesta 1, antes de ver la solución:** ¿qué predicción concreta usarías aquí, en una sola frase?

Predecir la probabilidad de que un usuario cancele su suscripción en los próximos 30 días.

**Respuesta 2:** si el umbral de decisión bajara de 70% a 30%, ¿a cuántos más usuarios se contactaría, y qué le pasaría al costo del equipo de retención?

Se contactaría a muchos más usuarios: todos los que tienen entre 30% y 70% de probabilidad, que suelen ser varias veces los que pasan de 70%. El costo del equipo de retención crece en la misma proporción, y muchos de esos contactos serían falsas alarmas.

**La formulación completa, tal como la resuelvo yo:**

Predicción: probabilidad de cancelar en 30 días. Datos: uso, historial de pagos, cancelaciones pasadas. Métrica: tasa de cancelación de los contactados contra un grupo de control. Umbral: contactar sobre 70%, por el costo del equipo de retención.

## Ejercicio 2: una universidad

Enunciado: una universidad quiere identificar a qué estudiantes ofrecerles tutoría académica antes de que abandonen la carrera.

**Respuesta 1, antes de ver la solución:** ¿qué dato hace falta aquí que no estaba disponible en el Ejercicio 1?

Una etiqueta de abandono histórica de la universidad (quién abandonó y cuándo) y datos académicos como notas y asistencia, que la universidad tiene que reunir de distintos sistemas.

**Respuesta 2:** si el umbral de decisión fuera 90% en vez de 60%, ¿qué tipo de estudiante se quedaría sin tutoría que sí la necesitaba?

Estudiantes en riesgo moderado: los que tienen entre 60% y 90% de probabilidad de abandonar, que sí necesitaban la tutoría y la habrían aprovechado, pero que el sistema ya no marcaría.

**La formulación completa, tal como la resuelvo yo:**

Predicción: probabilidad de abandonar en el próximo semestre. Datos: notas, asistencia, créditos, abandonos históricos. Métrica: tasa de abandono de los que recibieron tutoría contra un grupo comparable. Umbral: 60%, porque no detectar a un estudiante que abandona cuesta más que una tutoría de más.

## Durante el ConcepTest

**Tu voto** (A, B o C):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto. No hay una respuesta ya construida esta vez: defiende tu elección de umbral con una razón de negocio concreta.

**Respuesta:** ¿qué necesitas predecir exactamente? Debe ser un evento o valor concreto y medible, no el objetivo de negocio completo.

Para un artículo científico (una publicación de un investigador), la probabilidad de que un award de financiamiento sea pertinente para él, es decir, que ese award financie trabajo como el suyo.

**Datos:** ¿qué datos necesitas para esa predicción? ¿Existen ya, o hay que conseguirlos?

Awards de financiamiento (financiador, país, campo, monto) y publicaciones con sus autores y países, de OpenAlex. Ya existen y son públicos; la etiqueta sale de las publicaciones que reconocen un award.

**Métrica de éxito:** ¿cómo medirás si el proyecto funcionó? Debe ser verificable con datos existentes, idealmente con un punto de comparación (grupo de control o línea base).

Recall de awards pertinentes en el período de prueba (awards desde 2020), comparado con la línea base que recomienda por coincidencia de campo.

**Umbral de decisión:** ¿en qué punto esa predicción se convierte en una acción? ¿Por qué ese punto y no otro? Nombra qué tipo de error (falsa alarma o caso no detectado) es cuesta más caro a tu proyecto.

Se recomienda el award si la probabilidad pasa de un umbral bajo (0.10). El error más caro es el caso no detectado: un investigador que no se entera de un award que era para él, comparado con unos minutos de leer una recomendación que no servía.


## Antes de la próxima sesión

Pregunta: ya tienes una predicción concreta y una métrica medible, ¿pero es realista conseguir esos datos, y hay evidencia de que el negocio va a actuar sobre esa predicción?

Los datos sí: OpenAlex es público y ya trae los enlaces entre awards y publicaciones. Que el usuario actúe es lo que no está probado: no hay evidencia todavía de que un investigador postule a un award por recibir la recomendación. Habría que medirlo con los clics o postulaciones.
