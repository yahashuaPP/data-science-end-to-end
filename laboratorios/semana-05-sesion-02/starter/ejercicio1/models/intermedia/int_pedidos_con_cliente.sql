-- TODO 3 (resuelto): lee los modelos de staging con ref(), asi dbt conoce
-- las dependencias y construye staging antes que este modelo.
select
    p.id_pedido,
    p.fecha,
    p.categoria,
    p.cantidad * p.precio_unitario as monto_total,
    c.ciudad,
    c.segmento
from {{ ref('stg_pedidos') }} as p
join {{ ref('stg_clientes') }} as c on p.id_cliente = c.id_cliente
