FROM python:3.14-slim

WORKDIR /transflow_api

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5050

CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5050"]