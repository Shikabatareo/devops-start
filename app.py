from flask import Flask
import os
import time
import psycopg2

app = Flask(__name__)


DB_HOST = os.environ.get('DB_HOST', 'db')
DB_NAME = os.environ.get('DB_NAME', 'postgres')
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASS = os.environ.get('DB_PASS', 'secret')


def get_db_connection():
	retries = 5
	while True:
		try:
			conn = psycopg2.connect(host=DB_HOST, database = DB_NAME, user = DB_USER, password = DB_PASS)
			return conn
		except psycopg2.OperationalError:
			if retries == 0:
				raise
			retries-=1
			time.sleep(1)
			print('База данных грузится')

@app.route('/')
def hello():
	conn = get_db_connection()
	cur = conn.cursor()
	cur.execute('CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY, ts TIMESTAMP DEFAULT NOW());')
	cur.execute('INSERT INTO visits DEFAULT VALUES;')
	conn.commit()
	cur.execute('SELECT COUNT(*) FROM visits;')
	count = cur.fetchone()[0]
	cur.close()
	conn.close()

	return f"Hello! I have been seen {count} times. (Hostname: {os.uname()[1]})"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

