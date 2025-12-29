import sqlite3
import time

def test_sqlite_insertion(n=1000):
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE test (id INTEGER, value TEXT)')
    start = time.time()
    for i in range(n):
        cursor.execute(
            'INSERT INTO test VALUES (?, ?)', (i, f'value{i}')
        )
    conn.commit()
    return time.time() - start


def test_sqlite_read(n=1000):
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE test (id INTEGER, value TEXT)')
    for i in range(n):
        cursor.execute(
            'INSERT INTO test VALUES (?, ?)', (i, f'value{i}')
        )
    conn.commit()
    start = time.time()
    for i in range(n):
        cursor.execute('SELECT value FROM test WHERE id=?', (i,))
        cursor.fetchone()
    return time.time() - start

if __name__ == '__main__':
    print(f'Вставка (n=1000): {test_sqlite_insertion()}')
    print(f'Чтение (n=1000): {test_sqlite_read()}')
