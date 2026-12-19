.PHONY: all en zh clean verify figures
all: en zh
en zh:
	latexmk -g -xelatex -halt-on-error -interaction=nonstopmode -file-line-error main-$@.tex
clean:
	latexmk -c main-en.tex main-zh.tex
verify:
	python3 ../../assets/factors/factor_examples.py
	python3 scripts/check.py
	python3 scripts/check_decisions.py
	python3 scripts/check_implementation.py
	python3 scripts/check_frontiers.py
	python3 scripts/check_mandates.py
figures:
	python3 scripts/plots.py
	python3 scripts/decisions.py
