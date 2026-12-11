-- TODO 4 (resuelto): cuanto se vendio por ciudad.
select
    ciudad,
    count(*) as pedidos,
    sum(monto_total) as monto_total
from {{ ref('int_pedidos_con_cliente') }}
group by ciudad
order by monto_total desc
