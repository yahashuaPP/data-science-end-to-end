# Semana 1, Sesión 2: Ciclo de vida de un proyecto de ciencia de datos

> Objetivo: describir las fases del ciclo de vida de un sistema de ciencia de datos y ubicar, en un caso real, en qué fase se originó una falla del proyecto.

**Lectura previa de esta sesión:** ["Machine Learning vs Traditional Software Development"](https://billcrichmond.medium.com/machine-learning-vs-traditional-software-development-96923dc5ffbc), Bill Richmond.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 1: Overview of Machine Learning Systems (Chip Huyen).

## Antes de empezar

Lectura:

**Según el artículo, ¿en qué se diferencia construir un sistema de machine learning de construir software tradicional?**

En el software tradicional el programador escribe las reglas; en machine learning las reglas se aprenden de los datos. Por eso el comportamiento del sistema depende de los datos, es probabilístico, y hay que evaluarlo y vigilarlo con datos y métricas, no solo con pruebas de código.

**¿Qué fase necesita un proyecto de machine learning que no existiría si el mismo sistema se construyera con reglas escritas a mano?**

La de conseguir y preparar datos etiquetados para entrenar, y la de monitorear el modelo en producción: con reglas escritas a mano no hay entrenamiento ni deriva de datos que vigilar.

## Las siete fases del ciclo de vida

Anota, en una frase, qué implica cada fase mientras se explica:

1. Formular el problema: _(tu respuesta)_
2. Conseguir y preparar los datos: _(tu respuesta)_
3. Construir features: _(tu respuesta)_
4. Desarrollar y evaluar el modelo: _(tu respuesta)_
5. Desplegar: _(tu respuesta)_
6. Monitorear: _(tu respuesta)_
7. Comunicar: _(tu respuesta)_

**¿Qué significa que el ciclo sea iterativo? Da un ejemplo de una fase que regresa a otra.**

Que las fases no se recorren una sola vez: lo que se aprende en una fase obliga a volver a otra. Por ejemplo, en el monitoreo se detecta deriva y se vuelve a conseguir datos recientes y reentrenar.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere construir un filtro de spam.

**Respuesta 1, antes de ver la solución:** ¿qué datos necesita este proyecto, y de dónde sale la etiqueta "spam" o "no spam" de cada correo?

Correos con su contenido, remitente y metadatos. La etiqueta sale de los usuarios: cuando marcan un correo como spam, o lo sacan de la carpeta de spam.

**Respuesta 2:** de las siete fases, ¿cuál crees que es la más fácil de subestimar en este proyecto? ¿Por qué?

El monitoreo: los spammers cambian sus mensajes justamente para evadir el filtro, así que el modelo envejece rápido aunque haya funcionado bien al principio.

**Las siete fases, tal como las resuelvo yo:**

1. Formular: mover a spam los correos no deseados sin perder correos legítimos. 2. Datos: correos marcados por los usuarios. 3. Features: texto, remitente, enlaces, metadatos. 4. Modelo: clasificador evaluado con precisión (un falso positivo esconde un correo importante). 5. Desplegar: puntuar cada correo al llegar. 6. Monitorear: tasa de marcado manual y deriva del texto. 7. Comunicar: explicar al usuario por qué un correo fue a spam.

## Ejercicio 2: Zillow Offers

Enunciado: Zillow, la plataforma inmobiliaria más grande de Estados Unidos, operó Zillow Offers, un negocio en el que un algoritmo compraba casas directamente a sus dueños, a un precio calculado por el propio modelo, para revenderlas después con margen. El 2 de noviembre de 2021, Zillow anunció el cierre total del negocio: una pérdida de 304 millones de dólares en un solo trimestre, 9,680 casas compradas en ese trimestre que ya no podía revender al precio esperado, y el despido de 2,000 empleados.

**Respuesta 1, antes de ver la solución:** el modelo funcionó lo suficientemente bien como para escalar el negocio a miles de compras antes de fallar. ¿Qué te dice eso sobre si la falla estuvo en la fase de desarrollo del modelo?

Que el modelo en sí no era el problema principal: si funcionó bien en desarrollo y a escala por un tiempo, la falla estuvo en cómo se usó y se vigiló en un mercado que cambió.

**Respuesta 2:** ¿en qué fase ubicas el origen de la falla? Nombra el hecho del caso que sostiene tu respuesta.

En el monitoreo, junto con la formulación del problema de negocio. Hecho: en un solo trimestre Zillow compró 9,680 casas que no pudo revender al precio esperado. Siguió comprando a escala mientras el mercado cambiaba, sin un control que frenara las compras.

**El recorrido completo, tal como lo resuelvo yo:**

Formular: comprar casas a un precio del modelo y revenderlas con margen. Datos y features: datos de mercado inmobiliario. Modelo: estimación de precios que funcionó bien en desarrollo. Desplegar: el modelo fijaba ofertas de compra a escala. Monitorear: no hubo un control que comparara el precio esperado de reventa con el real a tiempo. Comunicar: el cierre se anunció el 2 de noviembre de 2021, con pérdida de 304 millones. La falla se originó en no definir cómo vigilar el negocio, no en desarrollar el modelo.

## Durante el ConcepTest

**Tu voto** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 3: mapear un caso al ciclo de vida

En pareja. Cada pareja recibe uno de estos tres casos:

- [Caso A: la herramienta de reclutamiento de Amazon](./casos/caso-a-amazon-reclutamiento.md)
- [Caso B: Google Flu Trends](./casos/caso-b-google-flu-trends.md)
- [Caso C: el modelo de sepsis de Epic](./casos/caso-c-epic-sepsis.md)

Copia [`mapa-ciclo-de-vida.md`](./mapa-ciclo-de-vida.md) en esta misma carpeta con el nombre `mapa-<tu-nombre>.md` y llénalo con tu pareja a partir de los hechos del caso. Cada uno sube su propio archivo a su fork.

El criterio es el mismo de la diapositiva 12: ubicar un evento en una fase exige señalar el hecho del caso que lo sostiene (una fecha, una cifra, una decisión documentada). Si no hay un hecho que lo sostenga, escríbelo como hipótesis, no como mapeo.

## Antes de la próxima sesión

Pregunta: si la falla de Zillow estuvo en cómo se vigiló el problema de negocio y no en el modelo en sí, ¿qué tendría que haber estado definido desde el principio del proyecto para detectar el problema antes de que costara 304 millones de dólares?

Una métrica de negocio y un umbral desde el inicio: el margen real de reventa por casa (precio de venta contra precio de compra) y el inventario sin vender, con un umbral que detuviera las compras automáticas si se cumplía unas semanas seguidas.
