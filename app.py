import os, socket
from flask import Flask
import redis

app = Flask(__name__)
r = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=6379,
    password=os.environ.get("REDIS_PASSWORD"),
    decode_responses=True,
)
WELCOME = os.environ.get("WELCOME_MESSAGE", "Bienvenue sur Cloud Counter")

@app.route("/")
def index():
    try:
        visits = r.incr("visits")
    except redis.RedisError as e:
        return f"<h1>{WELCOME}</h1><p>Redis indisponible : {e}</p>", 503
    return (f"<h1>{WELCOME}</h1>"
            f"<p>Visites : <strong>{visits}</strong></p>"
            f"<p>Servi par le Pod : {socket.gethostname()}</p>")

@app.route("/healthz")
def healthz():
    return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
