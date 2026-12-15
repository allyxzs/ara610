# ARA 610 · Transformador de Dados

![Demonstração da refinaria de dados](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 610 — tanques e válvula de refinaria">

**A refinaria local dos seus dados.** ETL visual de planilhas, APIs e bancos:
o dado bruto entra num tanque, passa pelas válvulas do pipeline e sai
refinado no outro — tudo na sua máquina, sem nuvem e sem dependências
(só a biblioteca padrão do Python).

## O que faz

Pipeline declarativo em JSON com etapas reais e relatório de pressão
(linhas que entram/saem) de cada válvula:

- **filtrar** (`=`, `!=`, `>`, `>=`, `<`, `<=`, `contem`, `vazio`, `nao_vazio`)
- **converter** tipos: `inteiro`, `decimal`, `moeda` (formato brasileiro
  `1.250,00` → `1250.0`), `booleano` (sim/não) e `data` (`07/12/2026` → ISO)
- **deduplicar** por chave, **preencher** nulos, **validar** obrigatórios
- **mascarar** campos sensíveis (`ana@exemplo.com` → `a•••@exemplo.com`,
  segredos → `••••1234`)
- **renomear**, **selecionar**, **agregar** (somas + contagem por grupo),
  **ordenar** e **limitar**
- **inspecionar**: infere o schema de um CSV/JSON (tipo, nulos, distintos)

## Demo (offline e determinística)

```console
$ ./bin/ara610 demo
ARA 610 · Transformador de Dados — demo offline (refinaria local)
Tanque bruto: 11 linhas de vendas
  válvula filtrar      11 →  9  (status = pago)
  válvula converter     9 →  9  (id:inteiro, valor:moeda, data:data)
  válvula deduplicar    9 →  8  (chave id)
  válvula preencher     8 →  8  (1 nulo(s) preenchido(s))
  válvula mascarar      8 →  8  (email)
  válvula agregar       8 →  4  (por regiao)
  válvula ordenar       4 →  4  (total desc)
Tanque refinado (total por região):
  Sul       R$  2010.00  em 2 pedido(s)
  Sudeste   R$  2001.00  em 3 pedido(s)
  Norte     R$  2000.00  em 1 pedido(s)
  Nordeste  R$  1000.00  em 2 pedido(s)
Total geral: R$ 7011.00 em 8 pedidos
```

![A refinaria: tanque bruto, válvulas e tanque refinado](assets/print.png)

![Linhas por etapa do pipeline](assets/grafico.svg)

## Como rodar (CLI)

```bash
./bin/ara610 demo
./bin/ara610 inspecionar exemplo/vendas.csv
./bin/ara610 transformar exemplo/vendas.csv --pipeline exemplo/pipeline.json
./bin/ara610 transformar entrada.json --pipeline pipeline.json --saida saida.csv
./bin/ara610 grafico            # regenera assets/grafico.svg
./bin/ara610 serve              # refinaria web local
./bin/ara610 --help
```

Entrada: CSV com cabeçalho ou JSON (lista de objetos). Saída: CSV no stdout
ou arquivo `.csv`/`.json` com `--saida`.

## Interface web

`./bin/ara610 serve` sobe a refinaria em **http://127.0.0.1:6100/** (só
localhost): tanque bruto com CSV e pipeline editáveis, válvula vermelha que
gira, tubulações com fluxo, manômetros e o tanque refinado em tabela.

## API JSON (local)

| Rota | Descrição |
|---|---|
| `GET /` | interface da refinaria |
| `GET /api/health` | `{"status":"ok","agente":"ara610","versao":"1.0.0","porta":6100}` |
| `GET /api/demo` | CSV + pipeline + resultado da demo |
| `POST /api/transformar` | `{"csv": "...", "pipeline": [...]}` ou `{"registros": [...], "pipeline": [...]}` |

## Testes

```bash
make test    # unittest: núcleo, pipeline, demo, servidor (health + rotas)
make check   # testes + demo + gráfico byte a byte
```

## Privacidade

Local e privado por desenho: nenhum dado sai da máquina, sem CDN, sem
fontes externas, sem rede na demo/testes/CI. Integração externa real
(API/banco) só entra se **você** indicar URL/credencial explicitamente fora
da demo — este agente nunca conecta sozinho, e segredos são mascarados na
saída. Simulação local é rotulada como tal; nada finge conexão viva.

## Licença

MIT © 2026 allyxzs — ver [LICENSE](LICENSE).
