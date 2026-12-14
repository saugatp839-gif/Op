FROM python:3.11

WORKDIR /app

# Install the complete dependency list, including firebase-admin.
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=8080

CMD ["python", "app.py"]
