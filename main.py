from fastapi import FastAPI, HTTPException
import redis
import os

app = FastAPI()

# подключаемся к Redis
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

@app.post("/login/{username}")
def login(username: str):
    """
    Логин пользователя кэшируется на 60 секунд
    """
    # Проверяем, есть ли пользователь в кэше
    cached = redis_client.get(username)
    if cached:
        return {"message": f"Добро пожаловать снова, {username} (из кэша)"}

    # Если нет — кладём в Redis с TTL 60 секунд
    redis_client.setex(username, 60, "logged_in")
    return {"message": f"Добро пожаловать, {username} (новый вход)"}

@app.get("/check/{username}")
def check(username: str):
    """
    Проверка, в кэше ли пользователь
    """
    status = redis_client.get(username)
    if status:
        return {"status": f"{username} в системе (TTL не истёк)"}
    else:
        return {"status": f"{username} не найден или TTL истёк"}

