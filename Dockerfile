FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TF_CPP_MIN_LOG_LEVEL=2

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY .streamlit ./.streamlit
COPY app.py inference.py gradcam.py disease_info.json ./
COPY models/class_names.json models/model_info.json ./models/

RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"

# The trained model (best_model.keras) is not stored in Git. Mount it at runtime:
#   docker run -v /path/to/best_model.keras:/app/models/best_model.keras:ro -p 8501:8501 plant-disease
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
