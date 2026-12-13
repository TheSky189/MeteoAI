FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends default-jre-headless && rm -rf /var/lib/apt/lists/*
COPY pipeline/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
ARG ENABLE_SHADOW=0
COPY ml/requirements.txt /tmp/ml-requirements.txt
RUN if [ "$ENABLE_SHADOW" = "1" ]; then apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* && pip install --no-cache-dir -r /tmp/ml-requirements.txt; fi
COPY pipeline ./pipeline
COPY ml ./ml
CMD ["python","-m","pipeline.scheduler"]
