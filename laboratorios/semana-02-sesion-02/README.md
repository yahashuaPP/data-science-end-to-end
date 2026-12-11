# Semana 2, Sesión 2: Diseño de proyectos, viabilidad, riesgos y gestión de expectativas

> Objetivo de la sesión: evaluar la viabilidad técnica y de negocio de tu proyecto propio, e identificar al menos dos riesgos que podrían invalidar tus supuestos, antes de invertir en su desarrollo.

**Lectura previa de esta sesión:** ["Assessing the Feasibility of Research and Data Science Projects"](https://towardsdatascience.com/assessing-the-feasibility-of-research-and-data-science-projects-dcd8fe3215ae/), Towards Data Science.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Antes de la sesión, responde por tu cuenta a partir de la lectura previa:

**¿Qué es el ORA Score y qué dos probabilidades combina?**

Es una estimación de la probabilidad de éxito de un proyecto: P(S) = P(T) × P(C), la probabilidad de éxito técnico por la probabilidad de que el negocio adopte el resultado.

**¿Por qué evaluar solo la viabilidad técnica no alcanza para aprobar un proyecto?**

Porque un modelo que funciona técnicamente no sirve si nadie lo usa o si el negocio no cambia ninguna decisión con él. Si P(C) es baja, el producto P(T) × P(C) también lo es.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere reducir el spam que llega a la bandeja de entrada de sus usuarios.

**Respuesta 1, antes de ver la solución:** con lo que sabes de viabilidad técnica y de negocio, ¿qué predicción y qué datos usarías aquí?

Predecir si un correo es spam, con correos marcados por los usuarios como etiqueta.

**Respuesta 2:** aunque este proyecto parece sencillo y viable, ¿qué riesgo le pondrías?

Que los spammers cambien sus mensajes para evadir el filtro (adversarial), y que un falso positivo esconda un correo importante y el usuario deje de confiar en el filtro.

**La formulación completa, tal como la resuelvo yo:**

Viabilidad técnica alta: hay muchos datos etiquetados por los usuarios. Viabilidad de negocio alta: la acción (mover a spam) es automática. Riesgos: evasión de los spammers y falsos positivos en correos importantes.

## Ejercicio 2: una cadena de clínicas dentales

Enunciado: una cadena de clínicas dentales quiere que un sistema recomiende automáticamente qué tratamiento ofrecer a cada paciente, a partir de su historial.

**Respuesta 1, antes de ver la solución:** comparado con el filtro de spam del Ejercicio 1, ¿qué esperas que sea más difícil de conseguir en este caso?

Los datos y las etiquetas: historiales clínicos con buena calidad, permisos para usarlos, y saber qué tratamiento fue el correcto, cosa que no queda registrada de forma clara.

**Respuesta 2:** ¿qué podría salir mal con la forma en que se entrenó este sistema, si solo se probó en una sucursal?

Que aprendiera los hábitos de esa sucursal (sus dentistas, su tipo de pacientes, sus precios) y no generalice a las demás.

**La formulación completa, tal como la resuelvo yo:**

Viabilidad técnica media: datos sensibles y etiquetas dudosas. Viabilidad de negocio dudosa: el dentista decide y puede ignorar la recomendación. Riesgos: no generalizar fuera de la sucursal de entrenamiento y recomendar tratamientos por rentabilidad y no por necesidad.

## Durante la discusión socrática: el caso IBM Watson for Oncology y Stitch Fix

**Pregunta de apertura:** ¿a cuál de los dos casos (Watson o Stitch Fix) se parece más el riesgo de generalización que identificaste en el Ejercicio 2?

A Watson for Oncology: se entrenó con casos de un solo hospital y no generalizó a otros contextos.

**Tu voto** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto propio. No hay una respuesta ya construida esta vez.

### Paso 1: premortem cruzado en pareja (6 minutos)

Hazle a tu compañero, sobre su proyecto, exactamente esta pregunta, y anota lo que responda. Después, cambien de rol.

> "Estamos en la semana 16 del semestre. Tu proyecto no funcionó: nadie lo usa, o los resultados no fueron los esperados. ¿Qué fue lo que pasó?"

Respuesta de tu compañero sobre tu proyecto:

Nadie usó las recomendaciones porque los awards recomendados ya estaban cerrados cuando llegaban, o eran de países donde el investigador no podía postular. El supuesto que se rompe es que un award pertinente es también uno al que el investigador puede postular a tiempo.

### Paso 2: Canvas de Viabilidad y Riesgos (6 minutos, individual)

Llena la plantilla completa: [`plantilla-canvas-viabilidad-riesgos.md`](./plantilla-canvas-viabilidad-riesgos.md). Copia el archivo con el nombre `canvas-<tu-nombre>.md` en esta misma carpeta antes de llenarlo. Si tu profesor pidió usar el tablero de Miro del curso en vez de este archivo, llena ahí las mismas siete secciones.

Incluye al menos dos riesgos, cada uno con el supuesto concreto que rompe (no una descripción genérica). Usa la respuesta del premortem del Paso 1 como punto de partida.

### Paso 3: intercambio final (3 minutos)

Intercambia tu canvas con tu pareja. Anota una pregunta o una duda sobre el suyo:

Anoto la duda sobre el canvas de mi pareja: ¿cómo va a saber si el resultado fue bueno sin un grupo de comparación?

## Antes de la próxima sesión

El Canvas que llenaste hoy es la base directa del **PSet 1: Propuesta del proyecto y su ambiente** (ver `psets/pset-01/`), que se asigna al cierre de esta sesión.

Pregunta: si tu proyecto es viable y ya conoces sus riesgos principales, ¿por qué un notebook que funciona perfecto en mi laptop podría fallar por completo en la tuya?

Porque el entorno es distinto: otra versión de Python o de las librerías, otro sistema operativo, rutas de archivos que solo existen en mi máquina o variables de entorno que no están en la tuya. Un contenedor resuelve eso.
