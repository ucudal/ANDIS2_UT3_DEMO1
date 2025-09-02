# ./mysql/create_csvs.py
import csv
import random
import os

def generate_csv(filename, size):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, filename)
    with open(file_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['id', 'name', 'value'])
        for i in range(1, size + 1):
            writer.writerow([i, f'Item {i}', round(random.uniform(1, size * 10), 2)])

generate_csv('small.csv', 10)
generate_csv('medium.csv', 1000)
generate_csv('large.csv', 100000)
