"""CLI do ARA 610 — demo, grafico, serve, transformar, inspecionar."""
import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import (aplicar_pipeline, demo, grafico_svg, inspecionar, ler_csv,
                   ler_json, para_csv)
from .server import PORTA, servir


def _ler_registros(caminho):
    texto = Path(caminho).read_text(encoding="utf-8")
    return ler_json(texto) if caminho.endswith(".json") else ler_csv(texto)


def _imprimir_demo(resultado):
    print("ARA 610 · Transformador de Dados — demo offline (refinaria local)")
    print(f"Tanque bruto: {resultado['entrada']} linhas de vendas")
    for etapa in resultado["etapas"]:
        print(f"  válvula {etapa['tipo']:<12} {etapa['entrada']:>2} → {etapa['saida']:>2}"
              f"  ({etapa['detalhe']})")
    print("Tanque refinado (total por região):")
    for linha in resultado["saida"]:
        print(f"  {linha['regiao']:<9} R$ {linha['total']:>8.2f}  em {linha['pedidos']} pedido(s)")
    print(f"Total geral: R$ {resultado['total_geral']:.2f} em {resultado['pedidos']} pedidos")
    print("Nada saiu da máquina: integração externa só com URL/credencial sua, fora da demo.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ara610",
        description="ARA 610 Transformador de Dados — ETL local (planilhas/APIs/bancos), "
                    "refinaria de dados em 127.0.0.1:6100.")
    parser.add_argument("--version", action="version", version=f"ara610 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística e offline")
    p_grafico = sub.add_parser("grafico", help="gera assets/grafico.svg (ou o arquivo dado)")
    p_grafico.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    p_serve = sub.add_parser("serve", help="sobe a refinaria web local")
    p_serve.add_argument("--porta", type=int, default=PORTA)
    p_trans = sub.add_parser("transformar", help="aplica um pipeline JSON a um CSV/JSON")
    p_trans.add_argument("entrada")
    p_trans.add_argument("--pipeline", required=True)
    p_trans.add_argument("--saida", help="arquivo .csv/.json de saída (padrão: stdout CSV)")
    p_insp = sub.add_parser("inspecionar", help="infere schema (tipo/nulos/distintos)")
    p_insp.add_argument("entrada")
    args = parser.parse_args(argv)

    if args.comando in (None, "demo"):
        _imprimir_demo(demo())
        return 0
    if args.comando == "grafico":
        Path(args.arquivo).parent.mkdir(parents=True, exist_ok=True)
        Path(args.arquivo).write_text(grafico_svg(), encoding="utf-8")
        print(f"gráfico gravado em {args.arquivo}")
        return 0
    if args.comando == "serve":
        return servir(args.porta)
    if args.comando == "inspecionar":
        print(json.dumps(inspecionar(_ler_registros(args.entrada)),
                         ensure_ascii=False, indent=2))
        return 0
    if args.comando == "transformar":
        registros = _ler_registros(args.entrada)
        pipeline = json.loads(Path(args.pipeline).read_text(encoding="utf-8"))
        saida, etapas = aplicar_pipeline(registros, pipeline)
        for etapa in etapas:
            print(f"etapa {etapa['tipo']}: {etapa['entrada']} → {etapa['saida']}",
                  file=sys.stderr)
        if args.saida and args.saida.endswith(".json"):
            Path(args.saida).write_text(
                json.dumps(saida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"{len(saida)} linha(s) gravadas em {args.saida}", file=sys.stderr)
        elif args.saida:
            Path(args.saida).write_text(para_csv(saida), encoding="utf-8")
            print(f"{len(saida)} linha(s) gravadas em {args.saida}", file=sys.stderr)
        else:
            sys.stdout.write(para_csv(saida))
        return 0
    parser.print_help()
    return 2
