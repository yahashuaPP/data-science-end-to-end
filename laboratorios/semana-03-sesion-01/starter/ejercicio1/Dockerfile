# Ejercicio 1: imagen de procesar.py.
# Este Dockerfile ya construye. Construyelo y correlo antes de tocar nada
# (los comandos estan en el README).

FROM python:3.11-slim
WORKDIR /app

# TODO 1 (resuelto): primero las dependencias y despues el codigo. Asi un
# cambio en procesar.py no invalida la capa de pip install.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY procesar.py .

# TODO 2 (resuelto): comando por defecto.
CMD ["python", "procesar.py"]

# TODO 3 (resuelto, en el comando de docker run): los datos se montan con un volumen
#   docker run -v "$(pwd)/datos:/app/datos" procesar-ventas
