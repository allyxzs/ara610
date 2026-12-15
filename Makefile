# ARA 610 — Transformador de Dados
.PHONY: test demo grafico serve assets check clean
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara610 demo
grafico:
	./bin/ara610 grafico assets/grafico.svg
serve:
	./bin/ara610 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara610 demo
	./bin/ara610 grafico /tmp/grafico-610.svg
	diff assets/grafico.svg /tmp/grafico-610.svg
clean:
	rm -rf src/refinaria/__pycache__ tests/__pycache__
