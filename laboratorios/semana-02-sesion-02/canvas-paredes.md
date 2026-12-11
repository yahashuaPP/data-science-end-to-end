# Canvas de Viabilidad y Riesgos

**Proyecto:** GrantMatch
**Estudiante:** Paredes
**Fecha:** Semana 2, Sesión 2

## 1. Problema y usuario

Los investigadores no se enteran de convocatorias de financiamiento que encajan con su trabajo; GrantMatch les recomienda awards pertinentes a partir de sus publicaciones.

## 2. Viabilidad técnica, parte 1: predicción

La probabilidad de que un award sea pertinente para una publicación (y su investigador), evaluada como recall de awards pertinentes en el período de prueba.

## 3. Viabilidad técnica, parte 2: datos

- [x] Awards de financiamiento y publicaciones de OpenAlex: ya existen y son públicos (API de OpenAlex).
- [x] Etiqueta: publicaciones que reconocen un award, también en OpenAlex.
- [ ] Si el investigador postuló o no a un award recomendado: no existe todavía, habría que recolectarlo con el uso del sistema.

## 4. Viabilidad de negocio, parte 1: acción

Hoy el investigador busca convocatorias a mano o se entera por boletines. Con la predicción, recibe una lista corta de awards pertinentes para su perfil.

## 5. Viabilidad de negocio, parte 2: juicio

El sistema arma la lista solo, con un umbral bajo porque perder un award pertinente cuesta más que leer uno de más. El investigador decide si postula; el sistema no postula por él.

## 6. Viabilidad de negocio, parte 3: resultado

Cuántos investigadores abren las recomendaciones y cuántos postulan a un award recomendado, comparado con quienes no reciben recomendaciones.

## 7. Riesgos

**Riesgo 1**
- Supuesto que rompe: que un award pertinente sea uno al que el investigador puede postular. Muchos awards son de un país o ya cerraron.
- Qué evidencia confirmaría o descartaría este riesgo: la proporción de awards recomendados con convocatoria abierta y elegible para el país del investigador.
- Qué tan grave sería si ocurre: alta; nadie usaría las recomendaciones.

**Riesgo 2**
- Supuesto que rompe: que la etiqueta (publicación que reconoce un award) llegue a tiempo. OpenAlex enlaza la publicación meses o años después.
- Qué evidencia confirmaría o descartaría este riesgo: el tiempo entre el inicio del award y la primera publicación que lo reconoce.
- Qué tan grave sería si ocurre: media; el modelo se puede entrenar con datos viejos, pero no se puede medir su desempeño reciente.
