"""Semana 6, Sesion 2, Ejercicio 3: productor de GrantMatch.

Publica awards nuevos en el topico awards_nuevos, el evento que GrantMatch
procesaria si recomendara en tiempo real. Con Redpanda levantado:

    python productor.py
"""

import json
import time

from kafka import KafkaProducer


def serializar_evento(evento):
    return json.dumps(evento).encode("utf-8")


productor = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=serializar_evento,
)

topico = "awards_nuevos"

# Awards de ejemplo, con las columnas de award que usa el modelo.
eventos_a_publicar = [
    {"award_key": "A-0001", "funder_country_code": "US", "award_field_name": "Medicine", "amount_usd": 562058.0, "award_start_year": 2026},
    {"award_key": "A-0002", "funder_country_code": "CN", "award_field_name": "Engineering", "amount_usd": 120000.0, "award_start_year": 2026},
    {"award_key": "A-0003", "funder_country_code": "GB", "award_field_name": "Social Sciences", "amount_usd": 85000.0, "award_start_year": 2026},
    {"award_key": "A-0004", "funder_country_code": "EC", "award_field_name": "Environmental Science", "amount_usd": 40000.0, "award_start_year": 2026},
    {"award_key": "A-0005", "funder_country_code": "US", "award_field_name": "Computer Science", "amount_usd": 300000.0, "award_start_year": 2026},
]

for evento in eventos_a_publicar:
    productor.send(topico, value=evento)
    print(f"Publicado: {evento}")
    time.sleep(0.5)

productor.flush()
productor.close()
print("Productor terminado")
