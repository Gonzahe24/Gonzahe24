import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date

from reporte import generar_reporte, main


class ReporteTest(unittest.TestCase):
    def test_semana_completa(self):
        informe = generar_reporte(date(2026, 1, 1), date(2026, 1, 7))
        self.assertEqual(informe["totales"], {"ingresados": 10, "resueltos": 5, "pendientes": 5})
        self.assertEqual(
            [fila["categoria"] for fila in informe["por_categoria"]],
            ["Acceso", "Aplicación", "Conectividad", "Equipo"],
        )
        categorias = {fila["categoria"]: fila for fila in informe["por_categoria"]}
        self.assertEqual(categorias["Aplicación"]["promedio_dias_resolucion"], 3.0)
        self.assertIsNone(categorias["Conectividad"]["promedio_dias_resolucion"])

    def test_cierre_futuro_no_cuenta_y_cierre_del_dia_si(self):
        informe = generar_reporte(date(2026, 1, 1), date(2026, 1, 10))
        categorias = {fila["categoria"]: fila for fila in informe["por_categoria"]}
        self.assertEqual(categorias["Equipo"]["resueltos"], 2)
        self.assertEqual(categorias["Equipo"]["pendientes"], 1)
        self.assertEqual(categorias["Equipo"]["promedio_dias_resolucion"], 3.5)

    def test_no_mezcla_tickets_anteriores_al_inicio(self):
        informe = generar_reporte(date(2026, 1, 7), date(2026, 1, 7))
        self.assertEqual(informe["totales"], {"ingresados": 2, "resueltos": 0, "pendientes": 2})

    def test_periodo_vacio(self):
        informe = generar_reporte(date(2026, 2, 1), date(2026, 2, 8))
        self.assertEqual(informe["por_categoria"], [])
        self.assertEqual(informe["totales"], {"ingresados": 0, "resueltos": 0, "pendientes": 0})

    def test_cli_json(self):
        salida = io.StringIO()
        with redirect_stdout(salida):
            self.assertEqual(main(["--formato", "json"]), 0)
        self.assertEqual(json.loads(salida.getvalue())["datos"], "ficticios")

    def test_cli_texto(self):
        salida = io.StringIO()
        with redirect_stdout(salida):
            self.assertEqual(main([]), 0)
        self.assertIn("Total: 10 ingresados, 5 resueltos, 5 pendientes.", salida.getvalue())

    def test_cli_rechaza_fechas_invalidas_y_rango_invertido(self):
        for argumentos in (
            ["--desde", "2026-02-30"],
            ["--desde", "20260101"],
            ["--desde", "2026-01-08", "--hasta", "2026-01-02"],
        ):
            with self.subTest(argumentos=argumentos), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main(argumentos)
                self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
