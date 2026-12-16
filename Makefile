.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara970 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara970 demo

grafico:
	./bin/ara970 grafico assets/grafico.svg

serve:
	./bin/ara970 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara970 grafico /tmp/ara970-grafico-check.svg
	diff assets/grafico.svg /tmp/ara970-grafico-check.svg
	./bin/ara970 demo > /dev/null
	./bin/ara970 planejar exemplo/talhao.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
