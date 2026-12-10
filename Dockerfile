FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir .

# Mount the folder with input data at /vol and write results there too:
#   docker run --rm -v "$PWD/data:/vol" virus-growth-advantage:2.0 -i /vol/input.tsv -o /vol/results -v HK.3
WORKDIR /vol
ENTRYPOINT ["rga"]
CMD ["--help"]
