FROM python:3.11-slim
WORKDIR /app

# Install system dependencies and Java for SonarQube
RUN apt-get update && \
    apt-get install -y git curl wget unzip default-jre && \
    rm -rf /var/lib/apt/lists/*

# Optional: SonarQube CLI
RUN wget https://binaries.sonarsource.com/Distribution/sonar-scanner-cli/sonar-scanner-cli-4.8.0.2856-linux.zip && \
    unzip sonar-scanner-cli-4.8.0.2856-linux.zip && \
    mv sonar-scanner-4.8.0.2856-linux /opt/sonar-scanner && \
    ln -s /opt/sonar-scanner/bin/sonar-scanner /usr/local/bin/sonar-scanner && \
    rm sonar-scanner-cli-4.8.0.2856-linux.zip

# Copy requirements and install Python dependencies
COPY ../requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy app code (copy as 'app', NOT into '/app/app')
COPY ../app /app/app

# Entrypoint for FastAPI API
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
