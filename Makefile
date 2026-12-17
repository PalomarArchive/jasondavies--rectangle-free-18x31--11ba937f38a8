.PHONY: check paper check-paper check-search

check:
	python3 verify18.py
	python3 test18.py
	lean Colouring18.lean

paper:
	python3 figure18.py
	pdflatex -halt-on-error -interaction=nonstopmode colouring18.tex
	pdflatex -halt-on-error -interaction=nonstopmode colouring18.tex

check-paper:
	python3 test18.py
	python3 check_pdf.py

search18: search18.cpp
	$(CXX) -std=c++17 -O3 -Wall -Wextra $< -o $@

check-search: search18
	@set -e; f=$$(mktemp); trap 'rm -f "$$f"' EXIT; \
	./search18 --all >"$$f"; cmp colouring18.txt "$$f"; python3 verify18.py "$$f"
