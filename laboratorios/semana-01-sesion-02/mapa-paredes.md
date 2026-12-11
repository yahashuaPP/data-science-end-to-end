# Mapa del ciclo de vida

**Caso:** A (la herramienta de reclutamiento de Amazon)
**Estudiante:** Paredes
**Pareja:** individual (sin pareja registrada)

## Fase 1: Formular el problema

Qué hizo el equipo en esta fase: definió el problema como calificar currículums de una a cinco estrellas para quedarse con los mejores, igual que con los productos de la tienda.

Hecho del caso que lo sostiene: 2014, "le das 100 currículums y te devuelve los cinco mejores".

## Fase 2: Conseguir y preparar los datos

Qué hizo el equipo en esta fase: usó como datos de entrenamiento los currículums recibidos por Amazon en los 10 años anteriores, sin corregir que la mayoría fueran de hombres.

Hecho del caso que lo sostiene: los modelos se entrenaron con currículums de un período de 10 años, la mayoría de hombres.

## Fase 3: Construir features

Qué hizo el equipo en esta fase: representó cada currículum con los términos que aparecían en currículums anteriores.

Hecho del caso que lo sostiene: cada modelo aprendía a reconocer alrededor de 50,000 términos.

## Fase 4: Desarrollar y evaluar el modelo

Qué hizo el equipo en esta fase: entrenó un modelo por función de trabajo y ubicación.

Hecho del caso que lo sostiene: 500 modelos. El caso no documenta que se haya evaluado el sesgo por género antes de usarlos.

## Fase 5: Desplegar

Qué hizo el equipo en esta fase: los reclutadores consultaban las calificaciones al buscar candidatos, sin usarlas como única base para decidir.

Hecho del caso que lo sostiene: "nunca se basaron solo en esas calificaciones para decidir".

## Fase 6: Monitorear

Qué hizo el equipo en esta fase: detectó que el sistema no calificaba de forma neutral en género e intentó corregir términos específicos.

Hecho del caso que lo sostiene: 2015, penalizaba "women's" y a graduadas de dos universidades de mujeres; se editaron esos términos.

## Fase 7: Comunicar

Qué hizo el equipo en esta fase: el caso no lo documenta hacia afuera; el proyecto se cerró internamente y se conoció por la prensa.

Hecho del caso que lo sostiene: inicio de 2017, el equipo se disuelve; 10 de octubre de 2018, Reuters publica la historia.

## Diagnóstico

**¿En qué fase se originó la falla?** En la de datos: el modelo aprendió de decisiones de contratación pasadas, sesgadas hacia hombres.

**¿Qué hecho del caso lo demuestra?** Los currículums de entrenamiento eran de 10 años y en su mayoría de hombres, y el modelo penalizaba la palabra "women's".

**¿En qué fase se detectó la falla?** En el monitoreo, en 2015, un año después de empezar.

**¿Qué otra fase contribuyó a que la falla creciera o tardara en notarse?** La evaluación del modelo: no medía el desempeño por género, así que el sesgo no se vio antes del uso.

**Si el equipo hubiera regresado a tiempo a una fase anterior, ¿a cuál, y qué habría cambiado ahí?** A la formulación: definir que el éxito incluye calificar de forma neutral por género, con una métrica por subgrupo, y a los datos, para no usar las contrataciones pasadas como verdad.
