#!/bin/bash

alembic upgrade head && \
TESTING=1 PYTHONPATH=. pytest -m data -p no:cacheprovider && \
exec gunicorn app:app -k uvicorn.workers.UvicornWorker --workers 9 -b 0.0.0.0:8000
