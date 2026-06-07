.PHONY: install run test
install:; pip install -r requirements.txt
run:; python -m newsflow.main
test:; pytest -q
