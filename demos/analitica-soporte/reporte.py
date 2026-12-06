"""Reporte reproducible de tickets ficticios; no crea archivos ni usa la red."""

import argparse
import json
import sqlite3
from contextlib import closing
from datetime import date

INICIO_DEMO = date(2026, 1, 1)
FIN_DEMO = date(2026, 1, 7)
TICKETS = (
    (1, "Acceso", "2026-01-01", "2026-01-01"),
    (2, "Acceso", "2026-01-02", "2026-01-04"),
    (3, "Acceso", "2026-01-04", None),
    (4, "Equipo", "2026-01-01", "2026-01-04"),
    (5, "Equipo", "2026-01-06", "2026-01-10"),
    (6, "Aplicación", "2026-01-02", "2026-01-07"),
    (7, "Aplicación", "2026-01-03", "2026-01-04"),
    (8, "Aplicación", "2026-01-07", None),
    (9, "Acceso", "2025-12-30", "2026-01-03"),
    (10, "Equipo", "2026-01-08", "2026-01-12"),
    (11, "Conectividad", "2026-01-05", None),
    (12, "Conectividad", "2026-01-07", "2026-01-08"),
)

ESQUEMA = """
CREATE TABLE tickets (
    id INTEGER PRIMARY KEY,
    categoria TEXT NOT NULL,
    alta TEXT NOT NULL,
    cierre TEXT,
    CHECK (cierre IS NULL OR cierre >= alta)
)
"""

CONSULTA = """
WITH cohorte AS (
    SELECT categoria, alta,
           CASE WHEN cierre <= :hasta THEN cierre END AS cierre_al_corte
    FROM tickets
    WHERE alta BETWEEN :desde AND :hasta
)
SELECT categoria,
       COUNT(*) AS ingresados,
       COUNT(cierre_al_corte) AS resueltos,
       COUNT(*) - COUNT(cierre_al_corte) AS pendientes,
       ROUND(AVG(JULIANDAY(cierre_al_corte) - JULIANDAY(alta)), 2)
           AS promedio_dias_resolucion
FROM cohorte
GROUP BY categoria
ORDER BY ingresados DESC, categoria COLLATE BINARY
"""


def generar_reporte(desde: date, hasta: date) -> dict:
    """Agrupa tickets ingresados en el rango; cuenta cierres hasta el corte."""
    if desde > hasta:
        raise ValueError("--desde no puede ser posterior a --hasta")

    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.execute(ESQUEMA)
        db.executemany("INSERT INTO tickets VALUES (?, ?, ?, ?)", TICKETS)
        filas = [
            dict(fila)
            for fila in db.execute(CONSULTA, {"desde": desde.isoformat(), "hasta": hasta.isoformat()})
        ]

    return {
        "datos": "ficticios",
        "desde": desde.isoformat(),
        "hasta": hasta.isoformat(),
        "totales": {
            campo: sum(fila[campo] for fila in filas)
            for campo in ("ingresados", "resueltos", "pendientes")
        },
        "por_categoria": filas,
    }


def fecha_iso(valor: str) -> date:
    try:
        resultado = date.fromisoformat(valor)
        if resultado.isoformat() != valor:
            raise ValueError
        return resultado
    except ValueError:
        raise argparse.ArgumentTypeError("usá una fecha válida AAAA-MM-DD") from None


def formato_texto(reporte: dict) -> str:
    lineas = [
        f"Tickets ficticios | {reporte['desde']} a {reporte['hasta']}",
        f"{'Categoría':<16}{'Ingresados':>10}{'Resueltos':>11}{'Pendientes':>12}{'Prom. días':>12}",
    ]
    for fila in reporte["por_categoria"]:
        promedio = fila["promedio_dias_resolucion"]
        dias = "-" if promedio is None else f"{promedio:.2f}"
        lineas.append(
            f"{fila['categoria']:<16}{fila['ingresados']:>10}{fila['resueltos']:>11}"
            f"{fila['pendientes']:>12}{dias:>12}"
        )
    if not reporte["por_categoria"]:
        lineas.append("Sin tickets ingresados en este período.")
    totales = reporte["totales"]
    lineas.append(
        f"Total: {totales['ingresados']} ingresados, {totales['resueltos']} resueltos, "
        f"{totales['pendientes']} pendientes."
    )
    return "\n".join(lineas)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desde", type=fecha_iso, default=INICIO_DEMO, help="inicio inclusive")
    parser.add_argument("--hasta", type=fecha_iso, default=FIN_DEMO, help="fin y corte inclusive")
    parser.add_argument("--formato", choices=("texto", "json"), default="texto")
    args = parser.parse_args(argv)

    try:
        reporte = generar_reporte(args.desde, args.hasta)
    except ValueError as error:
        parser.error(str(error))

    if args.formato == "json":
        print(json.dumps(reporte, ensure_ascii=True, indent=2))
    else:
        print(formato_texto(reporte))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
