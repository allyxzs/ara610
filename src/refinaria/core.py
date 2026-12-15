"""Núcleo do ARA 610 — ETL local: extrair, transformar, carregar (em arquivo).

Pipeline declarativo (JSON) com etapas reais: filtrar, converter tipos
(inclusive moeda brasileira), deduplicar, preencher nulos, mascarar campos
sensíveis, renomear/selecionar, validar, agregar, ordenar e limitar.
Tudo offline, só biblioteca padrão. Integração externa (API/banco) só entra
se o usuário indicar URL/credencial explicitamente fora da demo — este
núcleo nunca abre rede.
"""
import csv
import io
import json
import re
from datetime import date

CSV_DEMO = """id,cliente,email,regiao,valor,status,data
1,Ana,ana@exemplo.com,Sul,"1.250,00",pago,2026-12-01
2,Bruno,bruno@exemplo.com,Sudeste,"890,50",pago,2026-12-02
3,Carla,carla@exemplo.com,Sul,"430,00",pendente,2026-12-02
4,Diego,diego@exemplo.com,Norte,"2.000,00",pago,2026-12-03
2,Bruno,bruno@exemplo.com,Sudeste,"890,50",pago,2026-12-02
5,Elisa,elisa@exemplo.com,Sudeste,"1.110,50",pago,2026-12-04
6,Fabio,fabio@exemplo.com,Sul,"760,00",pago,2026-12-05
7,Gabi,gabi@exemplo.com,Norte,"500,00",cancelado,2026-12-05
8,Heitor,heitor@exemplo.com,Nordeste,"980,00",pago,2026-12-06
9,Iris,iris@exemplo.com,Nordeste,"20,00",pago,2026-12-06
10,Joao,joao@exemplo.com,Sudeste,,pago,2026-12-07
"""

PIPELINE_DEMO = [
    {"tipo": "filtrar", "campo": "status", "op": "=", "valor": "pago"},
    {"tipo": "converter", "campos": {"id": "inteiro", "valor": "moeda", "data": "data"}},
    {"tipo": "deduplicar", "chave": ["id"]},
    {"tipo": "preencher", "campos": {"valor": 0}},
    {"tipo": "mascarar", "campos": ["email"]},
    {"tipo": "agregar", "grupo": "regiao", "somas": {"total": "valor"}, "contar": "pedidos"},
    {"tipo": "ordenar", "campo": "total", "ordem": "desc"},
]

_RE_MOEDA = re.compile(r"^-?R?\$?\s*[\d.]+,\d{2}$")
_RE_INTEIRO = re.compile(r"^-?\d+$")
_RE_DECIMAL = re.compile(r"^-?\d+[.,]\d+$")
_RE_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def mascarar(valor):
    """Mascara segredo/identificador: e-mail vira a•••@dominio; resto ••••1234."""
    texto = "" if valor is None else str(valor)
    if _RE_EMAIL.match(texto):
        local, dominio = texto.split("@", 1)
        return f"{local[:1]}•••@{dominio}"
    if len(texto) <= 4:
        return "••••"
    return "••••" + texto[-4:]


def converter_valor(valor, tipo):
    """Converte um valor para inteiro/decimal/moeda/booleano/data/texto."""
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        return None
    if tipo == "texto":
        return str(valor)
    if tipo == "inteiro":
        return int(float(str(valor).replace(".", "").replace(",", "."))) \
            if isinstance(valor, str) and ("," in valor or valor.count(".") > 1) else int(valor)
    if tipo in ("decimal", "moeda"):
        if isinstance(valor, (int, float)):
            return round(float(valor), 2)
        limpo = str(valor).strip().replace("R$", "").strip()
        if "," in limpo:  # formato brasileiro 1.250,00
            limpo = limpo.replace(".", "").replace(",", ".")
        return round(float(limpo), 2)
    if tipo == "booleano":
        if isinstance(valor, bool):
            return valor
        return str(valor).strip().lower() in ("sim", "true", "1", "verdadeiro", "s")
    if tipo == "data":
        texto = str(valor).strip()
        if "/" in texto:  # dd/mm/aaaa -> ISO
            d, m, a = texto.split("/")
            texto = f"{int(a):04d}-{int(m):02d}-{int(d):02d}"
        return date.fromisoformat(texto).isoformat()
    raise ValueError(f"tipo desconhecido: {tipo}")


def inferir_tipo(valores):
    """Infere o tipo dominante de uma coluna a partir dos valores não vazios."""
    uteis = [str(v).strip() for v in valores if v is not None and str(v).strip() != ""]
    if not uteis:
        return "vazio"
    testes = [
        ("inteiro", lambda v: bool(_RE_INTEIRO.match(v))),
        ("moeda", lambda v: bool(_RE_MOEDA.match(v))),
        ("decimal", lambda v: bool(_RE_DECIMAL.match(v))),
        ("data", lambda v: bool(_RE_DATA.match(v))),
        ("email", lambda v: bool(_RE_EMAIL.match(v))),
        ("booleano", lambda v: v.lower() in ("sim", "não", "nao", "true", "false")),
    ]
    for nome, teste in testes:
        if all(teste(v) for v in uteis):
            return nome
    return "texto"


def ler_csv(texto):
    leitor = csv.DictReader(io.StringIO(texto))
    if not leitor.fieldnames:
        raise ValueError("CSV sem cabeçalho")
    return [dict(linha) for linha in leitor]


def ler_json(texto):
    dados = json.loads(texto)
    if isinstance(dados, dict):
        dados = dados.get("registros", [dados])
    if not isinstance(dados, list) or not all(isinstance(d, dict) for d in dados):
        raise ValueError("JSON esperado: lista de objetos (registros)")
    return dados


def para_csv(registros):
    if not registros:
        return ""
    campos = list(registros[0].keys())
    saida = io.StringIO()
    escritor = csv.DictWriter(saida, fieldnames=campos, lineterminator="\n")
    escritor.writeheader()
    for r in registros:
        escritor.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in campos})
    return saida.getvalue()


def inspecionar(registros):
    """Schema inferido: tipo, nulos e distintos por coluna."""
    campos = []
    for r in registros:
        for c in r:
            if c not in campos:
                campos.append(c)
    colunas = []
    for campo in campos:
        valores = [r.get(campo) for r in registros]
        colunas.append({
            "campo": campo,
            "tipo": inferir_tipo(valores),
            "nulos": sum(1 for v in valores if v is None or str(v).strip() == ""),
            "distintos": len({str(v) for v in valores if v is not None and str(v) != ""}),
        })
    return {"linhas": len(registros), "colunas": colunas}


def _numero(valor):
    try:
        return converter_valor(valor, "moeda")
    except (ValueError, TypeError):
        return None


def _comparar(atual, op, esperado):
    if op == "vazio":
        return atual is None or str(atual).strip() == ""
    if op == "nao_vazio":
        return not (atual is None or str(atual).strip() == "")
    if op == "contem":
        return str(esperado).lower() in str(atual or "").lower()
    a_num, e_num = _numero(atual), _numero(esperado)
    if a_num is not None and e_num is not None and not isinstance(atual, bool):
        a, e = a_num, e_num
    else:
        a, e = str(atual if atual is not None else ""), str(esperado)
    return {"=": a == e, "!=": a != e, ">": a > e, ">=": a >= e,
            "<": a < e, "<=": a <= e}[op]


def aplicar_pipeline(registros, pipeline):
    """Aplica as etapas em ordem; devolve (saída, relatório por etapa)."""
    atuais = [dict(r) for r in registros]
    relatorio = []
    for etapa in pipeline:
        tipo = etapa.get("tipo")
        entrada = len(atuais)
        detalhe = ""
        if tipo == "filtrar":
            atuais = [r for r in atuais
                      if _comparar(r.get(etapa["campo"]), etapa.get("op", "="), etapa.get("valor"))]
            detalhe = f"{etapa['campo']} {etapa.get('op', '=')} {etapa.get('valor')}"
        elif tipo == "converter":
            for r in atuais:
                for campo, t in etapa["campos"].items():
                    if campo in r:
                        r[campo] = converter_valor(r[campo], t)
            detalhe = ", ".join(f"{c}:{t}" for c, t in etapa["campos"].items())
        elif tipo == "deduplicar":
            vistos, unicos = set(), []
            for r in atuais:
                chave = tuple(str(r.get(c)) for c in etapa["chave"])
                if chave not in vistos:
                    vistos.add(chave)
                    unicos.append(r)
            atuais = unicos
            detalhe = "chave " + "+".join(etapa["chave"])
        elif tipo == "preencher":
            preenchidos = 0
            for r in atuais:
                for campo, padrao in etapa["campos"].items():
                    if r.get(campo) is None or str(r.get(campo, "")).strip() == "":
                        r[campo] = padrao
                        preenchidos += 1
            detalhe = f"{preenchidos} nulo(s) preenchido(s)"
        elif tipo == "mascarar":
            for r in atuais:
                for campo in etapa["campos"]:
                    if r.get(campo) not in (None, ""):
                        r[campo] = mascarar(r[campo])
            detalhe = ", ".join(etapa["campos"])
        elif tipo == "renomear":
            atuais = [{etapa["mapa"].get(c, c): v for c, v in r.items()} for r in atuais]
            detalhe = ", ".join(f"{a}→{b}" for a, b in etapa["mapa"].items())
        elif tipo == "selecionar":
            atuais = [{c: r.get(c) for c in etapa["campos"]} for r in atuais]
            detalhe = ", ".join(etapa["campos"])
        elif tipo == "validar":
            atuais = [r for r in atuais if all(
                r.get(c) is not None and str(r.get(c)).strip() != ""
                for c in etapa["obrigatorios"])]
            detalhe = "obrigatórios: " + ", ".join(etapa["obrigatorios"])
        elif tipo == "agregar":
            grupos = {}
            for r in atuais:
                chave = r.get(etapa["grupo"])
                g = grupos.setdefault(chave, {etapa["grupo"]: chave})
                for destino, origem in etapa.get("somas", {}).items():
                    g[destino] = round(g.get(destino, 0) + (converter_valor(r.get(origem), "moeda") or 0), 2)
                if etapa.get("contar"):
                    g[etapa["contar"]] = g.get(etapa["contar"], 0) + 1
            atuais = list(grupos.values())
            detalhe = f"por {etapa['grupo']}"
        elif tipo == "ordenar":
            campo = etapa["campo"]
            atuais.sort(key=lambda r: (str(r.get(campo))))
            atuais.sort(key=lambda r: (_numero(r.get(campo))
                                       if _numero(r.get(campo)) is not None else 0),
                        reverse=etapa.get("ordem") == "desc")
            detalhe = f"{campo} {etapa.get('ordem', 'asc')}"
        elif tipo == "limitar":
            atuais = atuais[: int(etapa["n"])]
            detalhe = f"máx. {etapa['n']}"
        else:
            raise ValueError(f"etapa desconhecida: {tipo}")
        relatorio.append({"tipo": tipo, "entrada": entrada, "saida": len(atuais),
                          "descartadas": entrada - len(atuais), "detalhe": detalhe})
    return atuais, relatorio


def demo():
    registros = ler_csv(CSV_DEMO)
    saida, relatorio = aplicar_pipeline(registros, PIPELINE_DEMO)
    return {
        "entrada": len(registros),
        "schema": inspecionar(registros),
        "etapas": relatorio,
        "saida": saida,
        "total_geral": round(sum(r["total"] for r in saida), 2),
        "pedidos": sum(r["pedidos"] for r in saida),
    }


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def grafico_svg(resultado=None):
    """Gráfico determinístico: linhas que entram/saem de cada válvula."""
    resultado = resultado or demo()
    etapas = resultado["etapas"]
    largura, altura = 820, 460
    maximo = max(e["entrada"] for e in etapas) or 1
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="820" height="460" fill="#1d2126"/>',
        '<text x="40" y="44" font-family="monospace" font-size="24" fill="#f2b544">'
        'ARA 610 · Transformador de Dados</text>',
        '<text x="40" y="72" font-family="monospace" font-size="14" fill="#c9d1d9">'
        'linhas por etapa da refinaria (demo offline)</text>',
    ]
    x0, base, area = 190, 400, 560
    for i, e in enumerate(etapas):
        y = 104 + i * 42
        w_in = area * e["entrada"] / maximo
        w_out = area * e["saida"] / maximo
        partes.append(f'<text x="40" y="{y + 15}" font-family="monospace" font-size="14" '
                      f'fill="#e8e3d5">{_esc(e["tipo"])}</text>')
        partes.append(f'<rect x="{x0}" y="{y}" width="{w_in:.1f}" height="9" fill="#5b6672"/>')
        partes.append(f'<rect x="{x0}" y="{y + 11}" width="{w_out:.1f}" height="9" fill="#f2b544"/>')
        partes.append(f'<text x="{x0 + w_in + 10:.1f}" y="{y + 16}" font-family="monospace" '
                      f'font-size="13" fill="#c9d1d9">{e["entrada"]} → {e["saida"]}</text>')
    partes.append(f'<text x="40" y="438" font-family="monospace" font-size="13" fill="#8b949e">'
                  f'total refinado: R$ {resultado["total_geral"]:.2f} em '
                  f'{resultado["pedidos"]} pedidos</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
