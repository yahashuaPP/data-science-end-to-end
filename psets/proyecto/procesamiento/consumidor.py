"""Semana 6, Sesion 2, Ejercicio 3: consumidor de GrantMatch.

Lee el topico awards_nuevos y cuenta los awards por pais del financiador,
que es lo que despues se cruzaria con los paises de los investigadores.

    python consumidor.py
"""

import json

from kafka import KafkaConsumer


def deserializar_evento(datos):
    return json.loads(datos.decode("utf-8"))


topico = "awards_nuevos"

consumidor = KafkaConsumer(
    topico,
    bootstrap_servers="localhost:9092",
    value_deserializer=deserializar_evento,
    auto_offset_reset="earliest",
    consumer_timeout_ms=10000,
)

awards_por_pais = {}
for mensaje in consumidor:
    evento = mensaje.value
    pais = evento.get("funder_country_code")
    awards_por_pais[pais] = awards_por_pais.get(pais, 0) + 1
    print(f"Consumido: {evento['award_key']} ({pais}, {evento['award_field_name']})")

consumidor.close()
print("Awards por pais del financiador:", awards_por_pais)
