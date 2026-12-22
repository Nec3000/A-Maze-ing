PYTHON = python3
CONFIG = config.txt
MLX_WHL = mlx-2.2/mlx-2.2-py3-none-any.whl

install:
	$(PYTHON) -m pip install -r requirements.txt
	$(PYTHON) -m pip install $(MLX_WHL)

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache build dist *.egg-info

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs

build:
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .

lint-strict:
	flake8 .
	mypy . --strict

.PHONY: install run debug clean lint lint-strict build