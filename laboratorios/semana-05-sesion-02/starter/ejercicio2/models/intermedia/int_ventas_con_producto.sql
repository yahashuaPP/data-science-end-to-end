-- TODO 3 (resuelto): cada venta con su producto y su monto.
select
    v.id_venta,
    v.fecha,
    v.id_producto,
    p.nombre,
    p.categoria,
    v.unidades,
    v.unidades * p.precio as monto
from {{ ref('stg_ventas') }} as v
join {{ ref('stg_productos') }} as p on v.id_producto = p.id_producto
