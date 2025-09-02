from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
import os
import pymysql
import pika
import csv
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

def get_data(size):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(script_dir, DATA_PATH, FILE_MAP[size])
    data = []
    with open(data_path, newline='') as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            row['id'] = int(row['id'])
            row['value'] = float(row['value'])
            data.append(row)
    return data

@app.post("/send/file_transfer/{size}")
def send_file_transfer(size: str):
    try:
        len = generate_csv(size)
        return {"status": "ok", "inserted": len}
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Exception: {str(e)}")

@app.post("/send/shared_db/{size}")
def send_shared_db(size: str):
  try:
      data = get_data(size)
      table_map = {
          "small": "data_small",
          "medium": "data_medium",
          "large": "data_large"
      }
      conn = pymysql.connect(**MYSQL_CONFIG)
      cursor = conn.cursor()
      cursor.execute(f"DELETE FROM {table_map[size]}")
      for item in data:
          cursor.execute(
              f"INSERT INTO {table_map[size]} (id, name, value) VALUES (%s, %s, %s)",
              (item["id"], item["name"], item["value"])
          )
      conn.commit()
      cursor.close()
      conn.close()
      return {"status": "ok", "inserted": len(data)}
  except Exception as e:
      raise HTTPException(status_code=500, detail=f"Exception: {str(e)}")

@app.post("/send/rpc/{size}")
def send_rpc(size: str):
    try:
        import requests
        data = get_data(size)
        for item in data:
            requests.post(f"http://consumer:8000/receive/rpc/{size}", json=item)

        return {"status": "ok", "inserted": len(data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Exception: {str(e)}")

@app.post("/send/messaging/{size}")
def send_messaging(size: str):
    try:
        data = get_data(size)
        connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
        channel = connection.channel()
        channel.queue_declare(queue='integration_queue')
        for item in data:
            channel.basic_publish(
                exchange='',
                routing_key='integration_queue',
                body=json.dumps(item)
            )
        connection.close()
        return {"status": "ok", "sent": len(data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Exception: {str(e)}")
