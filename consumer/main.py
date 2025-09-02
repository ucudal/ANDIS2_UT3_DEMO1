from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
import os
import pymysql
import pika
import csv
import io
import cryptography
import random
from pathlib import Path

# TODO: Añadir manejo de errores

MYSQL_CONFIG = {
    'host': 'mysql', # localhost si se ejecuta localmente, mysql en el contenedor
    'user': 'root',
    'password': 'rootpass',
    'database': 'integration',
    'port': 3306
}

DATA_PATH = "data"
FILE_MAP = {
        "small": "small.csv",
        "medium": "medium.csv",
        "large": "large.csv"
    }
SIZE_MAP = {
        "small": 10,
        "medium": 1000,
        "large": 100000
    }

def generate_csv(size):
    app_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(app_dir, DATA_PATH, FILE_MAP[size])
    with open(file_path, 'w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(['id', 'name', 'value'])
        for i in range(1, SIZE_MAP[size] + 1):
            writer.writerow([i, f'Item {i}', round(random.uniform(1, SIZE_MAP[size] * 10), 2)])
    return SIZE_MAP[size] # TODO: devolver el tamaño real del archivo

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_directories_and_files()
    yield
    cleanup_resources()

def setup_directories_and_files():
    app_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(app_dir, DATA_PATH)
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    print(f"Data directory ensured at {data_path}")

    generate_csv('small')
    generate_csv('medium')
    generate_csv('large')
    print("Sample CSV files generated")

def cleanup_resources():
    print("App shutting down")

app = FastAPI(lifespan=lifespan)

@app.post("/receive/file_transfer/{size}")
async def receive_file_transfer(size: str, request: Request):
    app_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(app_dir, DATA_PATH, FILE_MAP[size])
    # data = await request.body()
    # csv_text = data.decode('utf-8')
    # reader = csv.DictReader(io.StringIO(csv_text))
    with open(file_path, 'r', newline='') as csv_file:
        # writer = csv.writer(csv_file)
        reader = csv.reader(csv_file)
        items = [row for row in reader]
        for item in items:
          print(item) # Simula procesamiento
        return {"received": len(items)}

@app.post("/receive/shared_db/{size}")
def receive_shared_db(size: str):
    try:
      table_map = {
          "small": "data_small",
          "medium": "data_medium",
          "large": "data_large"
      }
      conn = pymysql.connect(**MYSQL_CONFIG)
      cursor = conn.cursor()
      cursor.execute(f"SELECT * FROM {table_map[size]}")
      rows = cursor.fetchall()
      for row in rows:
        print(row) # Simula procesamiento
      cursor.close()
      conn.close()
      return {"received": len(rows)}
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Exception: {str(e)}")

@app.post("/receive/rpc/{size}")
async def receive_rpc(size: str, request: Request):
    data = await request.json()
    # for item in data:
    #   print(item)
    print(data)
    return {"received": len(data)}

@app.post("/receive/messaging/{size}")
def receive_messaging(size: str):
    # Consume los mensajes de RabbitMQ
    connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
    channel = connection.channel()
    channel.queue_declare(queue='integration_queue')
    method_frame, header_frame, body = channel.basic_get('integration_queue')
    count = 0
    while method_frame:
        count += 1
        method_frame, header_frame, body = channel.basic_get('integration_queue')
    connection.close()
    return {"received": count}
