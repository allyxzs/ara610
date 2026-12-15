import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from refinaria.core import (CSV_DEMO, PIPELINE_DEMO, aplicar_pipeline,
                            converter_valor, demo, grafico_svg, inferir_tipo,
                            inspecionar, ler_csv, ler_json, mascarar, para_csv)
from refinaria.server import Manipulador


class TestConversao(unittest.TestCase):
    def test_moeda_brasileira(self):
        self.assertEqual(converter_valor("1.250,00", "moeda"), 1250.0)
        self.assertEqual(converter_valor("R$ 890,50", "moeda"), 890.5)

    def test_inteiro_e_vazio(self):
        self.assertEqual(converter_valor("42", "inteiro"), 42)
        self.assertIsNone(converter_valor("", "moeda"))
        self.assertIsNone(converter_valor(None, "inteiro"))

    def test_data_brasileira_para_iso(self):
        self.assertEqual(converter_valor("07/12/2026", "data"), "2026-12-07")
        self.assertEqual(converter_valor("2026-12-07", "data"), "2026-12-07")

    def test_booleano(self):
        self.assertTrue(converter_valor("sim", "booleano"))
        self.assertFalse(converter_valor("não", "booleano"))

    def test_tipo_desconhecido(self):
        with self.assertRaises(ValueError):
            converter_valor("x", "magia")


class TestMascararEInferir(unittest.TestCase):
    def test_mascara_email(self):
        self.assertEqual(mascarar("ana@exemplo.com"), "a•••@exemplo.com")

    def test_mascara_segredo(self):
        self.assertEqual(mascarar("token-secreto-1234"), "••••1234")
        self.assertEqual(mascarar("abc"), "••••")

    def test_inferir_tipos(self):
        self.assertEqual(inferir_tipo(["1", "2"]), "inteiro")
        self.assertEqual(inferir_tipo(["1.250,00", "20,00"]), "moeda")
        self.assertEqual(inferir_tipo(["2026-12-01"]), "data")
        self.assertEqual(inferir_tipo(["a@b.com"]), "email")
        self.assertEqual(inferir_tipo(["", None]), "vazio")
        self.assertEqual(inferir_tipo(["Sul", "Norte"]), "texto")

    def test_inspecionar_demo(self):
        schema = inspecionar(ler_csv(CSV_DEMO))
        self.assertEqual(schema["linhas"], 11)
        por_campo = {c["campo"]: c for c in schema["colunas"]}
        self.assertEqual(por_campo["valor"]["tipo"], "moeda")
        self.assertEqual(por_campo["valor"]["nulos"], 1)
        self.assertEqual(por_campo["regiao"]["distintos"], 4)


class TestPipeline(unittest.TestCase):
    def test_demo_valores_fixos(self):
        r = demo()
        self.assertEqual(r["entrada"], 11)
        self.assertEqual([e["saida"] for e in r["etapas"]], [9, 9, 8, 8, 8, 4, 4])
        self.assertEqual(r["saida"][0], {"regiao": "Sul", "total": 2010.0, "pedidos": 2})
        self.assertEqual(r["total_geral"], 7011.0)
        self.assertEqual(r["pedidos"], 8)

    def test_filtrar_numerico_e_contem(self):
        regs = [{"n": "10", "s": "Pago"}, {"n": "3", "s": "pendente"}]
        saida, _ = aplicar_pipeline(regs, [
            {"tipo": "filtrar", "campo": "n", "op": ">", "valor": 5}])
        self.assertEqual(len(saida), 1)
        saida, _ = aplicar_pipeline(regs, [
            {"tipo": "filtrar", "campo": "s", "op": "contem", "valor": "pag"}])
        self.assertEqual(saida[0]["n"], "10")

    def test_renomear_selecionar_validar_limitar(self):
        regs = [{"a": "1", "b": ""}, {"a": "2", "b": "x"}, {"a": "3", "b": "y"}]
        saida, _ = aplicar_pipeline(regs, [
            {"tipo": "validar", "obrigatorios": ["b"]},
            {"tipo": "renomear", "mapa": {"a": "id"}},
            {"tipo": "selecionar", "campos": ["id"]},
            {"tipo": "limitar", "n": 1}])
        self.assertEqual(saida, [{"id": "2"}])

    def test_etapa_desconhecida(self):
        with self.assertRaises(ValueError):
            aplicar_pipeline([], [{"tipo": "teletransportar"}])

    def test_json_e_csv_roundtrip(self):
        regs = ler_json('[{"a": 1}, {"a": 2}]')
        self.assertEqual(para_csv(regs), "a\n1\n2\n")
        with self.assertRaises(ValueError):
            ler_json('[1, 2]')

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("11 → 9", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_e_ui(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["agente"], "ara610")
        _, pagina = self._get("/")
        self.assertIn("Refinaria de Dados", pagina)

    def test_demo_e_transformar(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["resultado"]["total_geral"], 7011.0)
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/transformar",
            data=json.dumps({"csv": CSV_DEMO, "pipeline": PIPELINE_DEMO}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(pedido) as r:
            dados = json.loads(r.read())
        self.assertEqual(len(dados["saida"]), 4)


if __name__ == "__main__":
    unittest.main()
