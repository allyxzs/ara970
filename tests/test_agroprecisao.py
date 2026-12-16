import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from agroprecisao.core import (
    PARAMETROS_PADRAO,
    dose_celula,
    grafico_svg,
    irrigacao_mm,
    planejar,
    resultado_demo,
    talhao_demo,
    zona,
)
from agroprecisao.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_demo_valores_fixos(self):
        r = resultado_demo()
        self.assertEqual(r["totalCelulas"], 48)
        self.assertEqual(r["areaTotalHa"], 120.0)
        self.assertEqual(r["umidadeMediaPct"], 27.76)
        self.assertEqual(r["doseMinKgHa"], 125.93)
        self.assertEqual(r["doseMaxKgHa"], 229.75)
        self.assertEqual(r["totalUniformeKg"], 21600.0)
        self.assertEqual(r["totalVariavelKg"], 20066.58)
        self.assertEqual(r["economiaKg"], 1533.42)
        self.assertEqual(r["economiaPct"], 7.1)
        self.assertEqual(r["economiaRsFaixa"], [5865.35, 7935.47])
        self.assertEqual(r["zonas"]["alta"]["celulas"], 3)
        self.assertIn("Simulação rotulada", r["aviso"])

    def test_demo_deterministica(self):
        self.assertEqual(resultado_demo(), resultado_demo())
        self.assertEqual(talhao_demo(), talhao_demo())

    def test_dose_na_meta_e_extremos(self):
        p = dict(PARAMETROS_PADRAO)
        na_meta = {"umidadePct": 32.0, "nutrientePpm": 40.0}
        self.assertAlmostEqual(dose_celula(na_meta, p), 180 * 0.95)
        pobre = {"umidadePct": 32.0, "nutrientePpm": 0.0}
        rico = {"umidadePct": 32.0, "nutrientePpm": 200.0}
        self.assertGreater(dose_celula(pobre, p), dose_celula(na_meta, p))
        self.assertLess(dose_celula(rico, p), dose_celula(na_meta, p))
        seco = {"umidadePct": 2.0, "nutrientePpm": 40.0}
        self.assertLess(dose_celula(seco, p), dose_celula(na_meta, p))

    def test_irrigacao_deficit_e_teto(self):
        p = dict(PARAMETROS_PADRAO)
        self.assertEqual(irrigacao_mm({"umidadePct": 32.0}, p), 0.0)
        self.assertEqual(irrigacao_mm({"umidadePct": 40.0}, p), 0.0)
        self.assertAlmostEqual(irrigacao_mm({"umidadePct": 22.0}, p), 8.0)
        self.assertEqual(irrigacao_mm({"umidadePct": 0.0}, p), 25.0)

    def test_zonas(self):
        self.assertEqual(zona(100, 180), "baixa")
        self.assertEqual(zona(180, 180), "media")
        self.assertEqual(zona(250, 180), "alta")

    def test_economia_pode_ser_negativa_e_faixa_envolve(self):
        # Talhão pobre em nutriente: taxa variável gasta MAIS que o uniforme.
        talhao = {
            "largura": 2, "altura": 1, "celulaHa": 10,
            "celulas": [
                {"linha": 0, "coluna": 0, "umidadePct": 32, "nutrientePpm": 2},
                {"linha": 0, "coluna": 1, "umidadePct": 32, "nutrientePpm": 4},
            ],
        }
        r = planejar(talhao)
        self.assertLess(r["economiaKg"], 0)
        self.assertLess(r["economiaRsFaixa"][0], r["economiaRs"])
        self.assertGreater(r["economiaRsFaixa"][1], r["economiaRs"])

    def test_validacao(self):
        with self.assertRaises(ValueError):
            planejar({"largura": 1, "altura": 1, "celulaHa": 1, "celulas": []})
        with self.assertRaises(ValueError):
            planejar({
                "largura": 1, "altura": 1, "celulaHa": 1,
                "celulas": [{"linha": 3, "coluna": 0, "umidadePct": 30, "nutrientePpm": 10}],
            })
        cel = {"linha": 0, "coluna": 0, "umidadePct": 30, "nutrientePpm": 10}
        with self.assertRaises(ValueError):
            planejar({"largura": 1, "altura": 1, "celulaHa": 1, "celulas": [cel, cel]})
        with self.assertRaises(ValueError):
            planejar({"largura": 1, "altura": 1, "celulaHa": -1, "celulas": [cel]})

    def test_grafico_deterministico(self):
        a, b = grafico_svg(), grafico_svg()
        self.assertEqual(a, b)
        self.assertIn("<svg", a)
        self.assertIn("não é recomendação", a)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["agente"], "ara970")
        self.assertEqual(dados["porta"], 9700)
        self.assertTrue(dados["simulacao"])

    def test_pagina_pivo_rotulada(self):
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Pivô Central", html)
        self.assertIn("SIMULAÇÃO ROTULADA", html)
        self.assertIn("animation:gira", html)

    def test_demo_e_planejar(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertEqual(dados["resultado"]["economiaKg"], 1533.42)
        self.assertEqual(len(dados["talhao"]["celulas"]), 48)

        talhao = dict(talhao_demo(), dose_base_kg_ha=90)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/planejar",
            data=json.dumps({"talhao": talhao}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as r:
            dados = json.loads(r.read().decode("utf-8"))
        self.assertEqual(dados["totalUniformeKg"], 10800.0)
        self.assertIn("Não é recomendação", dados["aviso"])


if __name__ == "__main__":
    unittest.main()
