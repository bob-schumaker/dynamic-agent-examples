.PHONY: html builtdocs clean

html: builtdocs
	poetry run sphinx-build -W -b html source build/html

builtdocs:
	poetry run python ../scripts/build_docs.py

clean:
	rm -rf build
