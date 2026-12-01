"""Configuración leída del entorno de producción (Render u otro servidor).

ALLOWED_ORIGINS solo aceptaba JSON: con «a,b», como decía el ejemplo, la API no arrancaba. Y un
origen con barra final nunca coincidía con el que envía el navegador.
"""
import os
import unittest
from unittest import mock

from core.config import Settings


def _con(valor):
    with mock.patch.dict(os.environ, {"ALLOWED_ORIGINS": valor}):
        return Settings(_env_file=None).ALLOWED_ORIGINS


class OrigenesPermitidosTests(unittest.TestCase):
    def test_separados_por_comas(self):
        self.assertEqual(_con("https://capacita.onrender.com, http://localhost:5173"),
                         ["https://capacita.onrender.com", "http://localhost:5173"])

    def test_lista_json(self):
        self.assertEqual(_con('["https://capacita.onrender.com"]'), ["https://capacita.onrender.com"])

    def test_quita_barra_final_y_vacios(self):
        self.assertEqual(_con("https://capacita.onrender.com/,,"), ["https://capacita.onrender.com"])

    def test_sin_variable_usa_los_locales(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ALLOWED_ORIGINS", None)
            self.assertIn("http://localhost:5173", Settings(_env_file=None).ALLOWED_ORIGINS)


if __name__ == "__main__":
    unittest.main()
