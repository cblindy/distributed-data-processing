import redis
import time


r = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)

def test_redis_insertion(n=1000):
    start = time.time()
    for i in range(n):
        r.set(f'test:{i}', f'value{i}')
    return time.time() - start


def test_redis_read(n=1000):
    start = time.time()
    for i in range(n):
        r.get(f'test:{i}')
    return time.time() - start


if __name__ == '__main__':
    print(f'Вставка (n=1000): {test_redis_insertion()}')
    print(f'Чтение (n=1000): {test_redis_read()}')
