-- TODO 1 (resuelto): columnas de raw_ventas que el resto del proyecto usa.
-- TODO 5 (resuelto): la venta 4 viene repetida en ventas.csv (misma fila
-- dos veces). Se quita aqui con distinct, sin tocar raw_ventas ni el CSV.
select distinct
    id_venta,
    id_producto,
    fecha,
    unidades
from raw_ventas
