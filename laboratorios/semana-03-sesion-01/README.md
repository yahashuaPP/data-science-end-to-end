# Semana 3, Sesión 1: Contenedores para pipelines de proyectos

> Objetivo de la sesión: empaquetar el entorno de trabajo de tu proyecto propio en una imagen de Docker reproducible, y explicar qué problema de "funciona en mi máquina" resuelve un contenedor.

**Lectura previa de esta sesión:** ["How Docker Can Help You Become a More Effective Data Scientist"](https://medium.com/data-science/how-docker-can-help-you-become-a-more-effective-data-scientist-7fc048ef91d5), Towards Data Science / Medium.

**Referencia de esta sesión:** [Data Engineering Zoomcamp, Módulo 1 (DataTalksClub)](https://github.com/DataTalksClub/data-engineering-zoomcamp/tree/main/01-docker-terraform).

## Requisitos antes de esta sesión

Abre el Codespace de tu fork (ver [Tu ambiente de desarrollo](../../README.md#tu-ambiente-de-desarrollo) en el README del repositorio): Docker ya viene instalado. Confirma que funciona corriendo `docker run hello-world` en la terminal. Si prefieres trabajar en tu laptop, instala [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows, Mac o Linux) y corre la misma verificación. Si tu proyecto necesita GPU o un ambiente que no corre bien en ninguna de las dos opciones, avísame antes de esta sesión.

El Codespace también es un contenedor, pero no reemplaza el Dockerfile que construyes hoy. El Codespace trae las herramientas del curso, iguales para todos. La imagen de tu proyecto trae solo lo que tu proyecto necesita para correr en cualquier máquina, incluida una que nunca abrió este repositorio.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué diferencia hay entre una imagen de Docker y un contenedor?**

La imagen es la plantilla de solo lectura (sistema, librerías y código empaquetados en capas); el contenedor es una instancia de esa imagen corriendo, con su propia capa de escritura.

**¿Qué captura Docker, además de las librerías de Python, que un `requirements.txt` por sí solo no captura?**

El sistema operativo y sus librerías del sistema, la versión exacta de Python, las variables de entorno y el comando con que se corre el programa.

## Pregunta de apertura

¿Por qué un notebook que corre perfecto en mi laptop podría fallar por completo en la tuya, aunque ambos tengan el mismo código?

Por diferencias de ambiente: otra versión de Python o de pandas, otro sistema operativo, librerías del sistema que faltan, o rutas y archivos que solo existen en mi laptop.

## Ejercicio 1: la imagen de un script con pandas y datos

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). `procesar.py` lee `datos/ventas.csv` con pandas, imprime el total por producto y guarda `datos/resumen_ventas.csv`. El [`Dockerfile`](./starter/ejercicio1/Dockerfile) ya construye, pero tiene dos `TODO`. Constrúyelo y córrelo antes de tocar nada:

```
cd laboratorios/semana-03-sesion-01/starter/ejercicio1
docker build -t procesar-ventas .
docker run procesar-ventas
```

**Respuesta 1, antes de ver la solución:** el Dockerfile fija `python:3.11-slim` y no solo `python`. ¿Qué cambiaría en un año si dijera solo `python`?

`python` apunta a la última versión: en un año podría ser Python 3.13 o 3.14, con otra imagen base, y algunas librerías o versiones fijadas podrían dejar de instalarse o comportarse distinto.

**Respuesta 2 (TODO 1):** si cambias una línea de `procesar.py` y vuelves a construir, ¿qué pasos se repiten? ¿Cómo reordenarías las líneas para que `pip install` no se repita?

Con `COPY . .` antes de `pip install`, cualquier cambio en el código invalida la caché desde esa línea y se repite la instalación. Reordenado: `COPY requirements.txt .`, después `RUN pip install`, y al final `COPY procesar.py .`.

**Respuesta 3 (TODO 2):** `docker run procesar-ventas` termina sin imprimir nada y sin error. ¿Qué le falta a la imagen?

Un comando por defecto: le falta `CMD ["python", "procesar.py"]`. Sin él, la imagen hereda el `CMD` de `python:3.11-slim`, que abre el intérprete y termina enseguida porque no hay terminal interactiva.

**Respuesta 4 (TODO 3, el comando de `docker run`):** con los TODO 1 y 2 resueltos, la imagen solo copia `procesar.py`. ¿Encuentra `datos/ventas.csv` al correr? Y si lo encontrara, ¿dónde quedaría `resumen_ventas.csv` cuando el contenedor termina?

No: la imagen ya no trae `datos/`, así que falla al no encontrar `datos/ventas.csv`. Y si lo encontrara, `resumen_ventas.csv` quedaría dentro del sistema de archivos del contenedor y no en mi carpeta. Por eso se monta la carpeta con un volumen: `docker run -v "$(pwd)/datos:/app/datos" procesar-ventas`.

**Lo que confirmó la salida, TODO por TODO:**

Dockerfile final en `starter/ejercicio1/Dockerfile` (dependencias antes que código y `CMD`). Comando: `docker run -v "$(pwd)/datos:/app/datos" procesar-ventas`. Resultado del script: monitor 409.99, teclado 117.50, mouse 33.50, guardado en `datos/resumen_ventas.csv`. Nota: esta entrega la corrí con Python directamente (no tenía Docker en esa máquina); el `docker build` queda por comprobar en el Codespace.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Sin registro: esta sesión fue antes de que el curso usara este repositorio, y no guardé mi voto.

**Tu razonamiento:**

Sin registro (ver arriba).

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Sin registro (ver arriba).

## Ejercicio 2: la imagen de un resumen de clientes

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). `resumir_clientes.py` cuenta los clientes por ciudad y guarda `datos/clientes_por_ciudad.csv`; `contar_filas.py` guarda el total de clientes en `datos/conteo.txt`. Escribe el `Dockerfile` con el mismo patrón del Ejercicio 1 (TODO 1 a 3), y después:

- **TODO 4:** corre la imagen con un volumen para que `clientes_por_ciudad.csv` aparezca en tu carpeta `datos/`.
- **TODO 5:** corre `contar_filas.py` con la misma imagen, sin cambiar el Dockerfile ni volver a construir. Pista: lo que escribes después del nombre de la imagen en `docker run` reemplaza el `CMD`.

Revisa tu avance con:

```
bash comprobar.sh
```

**Respuesta 1:** ¿qué comando usaste en el TODO 5? ¿Qué significa, entonces, que `CMD` sea el comando "por defecto"?

`docker run -v "$(pwd)/datos:/app/datos" resumir-clientes python contar_filas.py`. `CMD` es solo lo que corre si no le paso otro comando: lo que escribo después del nombre de la imagen lo reemplaza.

**Respuesta 2:** si borras `datos/clientes_por_ciudad.csv` de tu carpeta y corres la imagen otra vez sin `-v`, ¿qué pasa?

El script corre dentro del contenedor y escribe `clientes_por_ciudad.csv` en su propio sistema de archivos, pero el archivo no vuelve a aparecer en mi carpeta: sin `-v` no hay conexión con ella, y el archivo se pierde con el contenedor.

**Si terminas antes:** `contar_filas.py` no usa pandas. ¿Valdría la pena una imagen aparte para él, sin `pip install`? ¿Qué ganarías y qué perderías?

Ganaría una imagen más liviana y rápida de construir, sin pandas. Perdería simplicidad: dos imágenes que mantener y versionar para un script que ya cabe en la otra. Para algo tan pequeño no vale la pena.

## Ejercicio 3: el Dockerfile de tu propio proyecto

Usa el mismo patrón de los Ejercicios 1 y 2, aplicado al ambiente de tu proyecto. Parte de la plantilla [`plantilla-dockerfile/Dockerfile`](./plantilla-dockerfile/Dockerfile), que trae los `TODO` marcados en vez del Dockerfile en blanco. Tu proyecto vive en [`psets/proyecto/`](../../psets/README.md) durante todo el semestre: copia la plantilla a la raíz de `psets/proyecto/` y trabaja ahí, con tu script de ingesta en `psets/proyecto/ingesta/`.

### Paso 1: identifica tus dependencias reales (5 minutos)

Lista las librerías externas que tu proyecto necesita (lo que normalmente instalarías con `pip install`). Si todavía no tienes un `requirements.txt`, créalo ahora con esa lista, en `psets/proyecto/`, al lado del Dockerfile. Fija la versión de cada librería (`pandas==2.2.2`, no solo `pandas`), como el `requirements.txt` de la raíz del repositorio: sin versión, la imagen que construyas en un mes puede traer una librería distinta de la que probaste hoy.

Las dependencias del servicio del proyecto, con versión fija, están en `psets/proyecto/servicio/requirements.txt`: fastapi==0.115.4, uvicorn==0.32.0, pydantic==2.9.2, numpy==1.26.4, pandas==2.2.2, scikit-learn==1.5.2, joblib==1.4.2. El Dockerfile del proyecto quedó en `psets/proyecto/servicio/Dockerfile` (PSet 4), con dependencias antes que código.

### Paso 2: completa el Dockerfile (10 minutos)

Edita `psets/proyecto/Dockerfile`: resuelve cada `TODO`, decidiendo el orden de las instrucciones pensando en la cache (dependencias antes que código), y agrega un volumen en tus notas si tu proyecto lee o escribe datos.

### Paso 3: construye y verifica (5 minutos)

```
docker build -t <nombre-de-tu-proyecto> .
docker run <con -v si tu proyecto usa datos> <nombre-de-tu-proyecto>
```

Confirma que el resultado dentro del contenedor coincide con correr tu código directamente en tu máquina.

No lo verifiqué en esta sesión: el contenedor del proyecto se construyó y probó después, en la Semana 12 (`docker build -f servicio/Dockerfile -t grantmatch-servicio .`), y `/salud` responde la versión del modelo igual que corriendo el servicio directamente.

## Antes de la próxima sesión

Ya tienes tu proyecto empaquetado en una imagen reproducible.

Pregunta: ¿qué pasa si necesitas provisionar el almacenamiento de datos donde ese contenedor va a leer y escribir, sin hacerlo a mano cada vez?

Lo describiría también como código, con infraestructura como código (Docker Compose o Terraform): la base de datos y sus volúmenes se crean con un comando y quedan versionados junto al proyecto.
