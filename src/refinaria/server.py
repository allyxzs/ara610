"""Servidor local do ARA 610 — só 127.0.0.1:6100, sem rede externa."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import __version__
from .core import CSV_DEMO, PIPELINE_DEMO, aplicar_pipeline, demo, ler_csv, ler_json
from .web import PAGINA

PORTA = 6100


def _json(handler, dados, status=200):
    corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(corpo)))
    handler.end_headers()
    handler.wfile.write(corpo)


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio: nada de log com dados do usuário
        pass

    def do_GET(self):
        if self.path == "/":
            corpo = PAGINA.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            _json(self, {"status": "ok", "agente": "ara610", "versao": __version__,
                         "porta": PORTA})
        elif self.path == "/api/demo":
            _json(self, {"csv": CSV_DEMO, "pipeline": PIPELINE_DEMO, "resultado": demo()})
        else:
            _json(self, {"erro": "rota não encontrada"}, 404)

    def do_POST(self):
        if self.path != "/api/transformar":
            _json(self, {"erro": "rota não encontrada"}, 404)
            return
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            pedido = json.loads(self.rfile.read(tamanho) or b"{}")
            if "csv" in pedido:
                registros = ler_csv(pedido["csv"])
            else:
                registros = pedido.get("registros", [])
            saida, etapas = aplicar_pipeline(registros, pedido.get("pipeline", []))
            _json(self, {"entrada": len(registros), "saida": saida, "etapas": etapas})
        except (ValueError, KeyError, TypeError) as erro:
            _json(self, {"erro": str(erro)}, 400)


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 610 · Refinaria de Dados em http://127.0.0.1:{porta}/ (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0
