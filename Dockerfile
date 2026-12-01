FROM python:3.12-slim
RUN useradd --create-home --uid 1000 poc
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --only-binary :all: -r requirements.txt
COPY sudoku_mas/ sudoku_mas/
COPY tests/ tests/
COPY instancias/ instancias/
COPY executar.py preparar_instancias.py ./
USER poc
CMD ["python", "-m", "unittest", "discover", "-v"]
