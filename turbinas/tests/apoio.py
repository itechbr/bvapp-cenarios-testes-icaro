"""Fixtures compartilhadas pelos testes unitários. Autor: Ícaro Pontes."""

import tempfile
from pathlib import Path

from django.test import SimpleTestCase, TestCase, override_settings

from turbinas.repository import TurbinaRepository


class BaseTesteRepositorio(SimpleTestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.path = Path(self.temp_dir.name) / "turbinas.json"
        self.repository = TurbinaRepository(self.path)


class BaseTesteRegraNegocio(BaseTesteRepositorio):
    def setUp(self):
        super().setUp()
        self.turbina_valida = {
            "numero_serie": "TUR-NOVA-100",
            "potencia_nominal": "2000000",
            "data_compra": "2026-01-10",
            "garantia_compra": "24",
            "data_instalacao": "2026-02-15",
            "garantia_instalacao": "12",
            "data_operacao": "2026-03-01",
            "status": "Ativo",
            "has_historico": False,
        }


class BaseTesteRotas(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.path = Path(self.temp_dir.name) / "turbinas.json"
        self.settings_override = override_settings(TURBINAS_DATA_FILE=self.path)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.repository = TurbinaRepository(self.path)
        self.repository.resetar()
