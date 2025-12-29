import redis

# Подключение к Redis
r = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)

# CRUD-операции

# Create
r.set('product:1000', 'Laptop')
r.hset('product:details:1000', mapping={
    'name': 'Laptop',
    'price': '999.99',
    'category': 'electronics'
})

# Read
product = r.get('product:1000')
details = r.hgetall('product:details:1000')

# Update
r.hset('product:details:1000', 'price', '899.99')

# Delete
r.delete('product:1000')
r.delete('product:details:1000')
