"""Warehouse local de GrantMatch en DuckDB (Semana 5, Sesion 1, Ejercicio 3).

Carga los pares (award, publicacion) que exporta el pipeline y responde
una pregunta del proyecto: en que paises de financiador hay mas pares
pertinentes, y que tan seguido el financiador es del mismo pais que un
autor de la publicacion. Correr desde psets/proyecto/warehouse/:

    python construir_warehouse.py
"""

import duckdb

con = duckdb.connect("grantmatch.duckdb")

con.execute("""
    CREATE OR REPLACE TABLE pares AS
    SELECT * FROM read_csv_auto('../data/processed/pares_proyecto.csv')
""")

total_filas = con.execute("SELECT COUNT(*) FROM pares").fetchone()[0]
print(f"Filas cargadas: {total_filas}")

# Pregunta: por pais del financiador, cuantos pares pertinentes hay y en
# que fraccion de ellos un autor es del mismo pais que el financiador.
resumen = con.execute("""
    SELECT funder_country_code,
           COUNT(*) FILTER (WHERE label = 1) AS pares_pertinentes,
           ROUND(AVG(CASE WHEN contains(upper(coalesce(author_country_codes, '')),
                                        upper(funder_country_code))
                          THEN 1 ELSE 0 END) FILTER (WHERE label = 1), 3) AS frac_mismo_pais
    FROM pares
    WHERE funder_country_code IS NOT NULL
    GROUP BY funder_country_code
    ORDER BY pares_pertinentes DESC
    LIMIT 10
""").df()
print(resumen.to_string(index=False))

con.close()
