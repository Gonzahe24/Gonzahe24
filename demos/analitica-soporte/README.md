# Analítica de soporte con SQLite

Muestra nueva de portfolio, independiente de los sistemas de producción y desarrollada con asistencia de IA. A partir de 12 tickets ficticios, genera un informe por categoría con ingresos, resoluciones, pendientes y tiempo promedio de resolución.

## Cómo probarla

Requiere Python 3.9 o superior con el módulo estándar `sqlite3`. No hay que instalar paquetes, dar permisos, configurar credenciales ni conectarse a ningún servicio.

```sh
python reporte.py
python reporte.py --desde 2026-01-01 --hasta 2026-01-07 --formato json
python -m unittest -v
```

El ejemplo predeterminado devuelve **10 ingresados, 5 resueltos y 5 pendientes**. El rango incluye ambos extremos. Solo cuenta tickets ingresados en ese período; no mide toda la cola histórica de pendientes. Un ticket cerrado después del corte cuenta como pendiente a esa fecha. El promedio considera únicamente los tickets resueltos, en días calendario.

El script carga los ejemplos en una base SQLite en memoria, ejecuta una consulta SQL parametrizada y muestra texto o JSON. Las pruebas verifican el cálculo base, cierres fuera de rango, bordes de fechas, períodos vacíos, formatos y fechas inválidas. No incluye datos, esquemas ni código del proyecto de analítica original.
