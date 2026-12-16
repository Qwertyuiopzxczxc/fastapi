import redis

client = redis.Redis(
    host="127.0.0.1",
    port=6379,
    db=0,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1
)


def check_connection():
    try:
        return client.ping()
    except redis.RedisError:
        return False


def increment_visits():
    try:
        return client.incr("visits")
    except redis.RedisError:
        return None


def get_visits():
    try:
        return int(client.get("visits") or 0)
    except redis.RedisError:
        return None
