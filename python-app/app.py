import random
import socket
from datetime import datetime
from flask import Flask, request, redirect, render_template_string, session

app = Flask(__name__)
app.secret_key = "change-this-secret-key-in-prod"

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Number Quest — Python Flask Game</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center;
      background: linear-gradient(135deg, #1e1b4b, #4c1d95, #0f172a);
      color: #1f2937; padding: 16px;
    }
    .card {
      background: #f8fafc; width: 100%; max-width: 440px; border-radius: 18px;
      padding: 28px; box-shadow: 0 20px 50px rgba(0,0,0,0.35); text-align: center;
    }
    h1 { margin: 0 0 6px; font-size: 1.7rem; color: #312e81; }
    .meta { font-size: 0.78rem; color: #64748b; margin-bottom: 18px; }
    .badge-row { display: flex; justify-content: center; gap: 10px; margin-bottom: 18px; }
    .badge {
      background: #e0e7ff; color: #3730a3; padding: 6px 12px;
      border-radius: 999px; font-size: 0.85rem; font-weight: 600;
    }
    .msg {
      min-height: 46px; display: flex; align-items: center; justify-content: center;
      background: #eef2ff; border-radius: 12px; padding: 10px 14px;
      font-weight: 600; color: #1e293b; margin-bottom: 18px;
    }
    .msg.win { background: #dcfce7; color: #166534; }
    form { display: flex; gap: 8px; justify-content: center; }
    input[type=number] {
      width: 140px; padding: 10px 12px; border: 2px solid #cbd5e1;
      border-radius: 10px; font-size: 1rem; text-align: center; outline: none;
    }
    input[type=number]:focus { border-color: #6366f1; }
    button {
      padding: 10px 18px; border: none; border-radius: 10px; cursor: pointer;
      background: #4f46e5; color: #fff; font-weight: 600; font-size: 0.95rem;
      transition: transform 0.1s, background 0.15s;
    }
    button:hover { background: #4338ca; }
    button:active { transform: scale(0.97); }
    .btn-reset { background: #0f766e; margin-top: 10px; }
    .btn-reset:hover { background: #115e59; }
    .history { margin-top: 16px; font-size: 0.85rem; color: #475569; }
    .chip {
      display: inline-block; background: #e2e8f0; padding: 3px 8px;
      border-radius: 8px; margin: 3px; font-weight: 600;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>Number Quest</h1>
    <div class="meta">Server: {{ host }} | {{ time }}</div>

    <div class="badge-row">
      <span class="badge">Range: 1–100</span>
      <span class="badge">Tries: {{ attempts }}</span>
      <span class="badge">Wins: {{ wins }}</span>
    </div>

    <div class="msg {% if won %}win{% endif %}">{{ message }}</div>

    {% if not won %}
      <form method="post" action="/guess">
        <input type="number" name="number" min="1" max="100" placeholder="1 - 100" required autofocus>
        <button type="submit">Guess</button>
      </form>
    {% else %}
      <form method="post" action="/reset">
        <button class="btn-reset" type="submit">Play Again</button>
      </form>
    {% endif %}

    {% if history %}
      <div class="history">
        Previous guesses:
        {% for g in history %}
          <span class="chip">{{ g }}</span>
        {% endfor %}
      </div>
    {% endif %}
  </div>
</body>
</html>
"""

def init_game():
    session["target"] = random.randint(1, 100)
    session["attempts"] = 0
    session["history"] = []
    session["won"] = False
    session["message"] = "I picked a secret number between 1 and 100. Can you guess it?"
    session.setdefault("wins", 0)

@app.route("/")
def home():
    if "target" not in session:
        init_game()
    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    return render_template_string(
        PAGE,
        host=socket.gethostname(),
        time=now,
        attempts=session.get("attempts", 0),
        wins=session.get("wins", 0),
        history=session.get("history", []),
        won=session.get("won", False),
        message=session.get("message", ""),
    )

@app.post("/guess")
def guess():
    if "target" not in session or session.get("won"):
        return redirect("/")

    raw = request.form.get("number", "").strip()
    if not raw.isdigit():
        session["message"] = "Please enter a valid number between 1 and 100."
        return redirect("/")

    num = int(raw)
    target = session["target"]
    session["attempts"] = session.get("attempts", 0) + 1
    history = session.get("history", [])
    history.append(num)
    session["history"] = history

    diff = abs(num - target)
    if num == target:
        session["won"] = True
        session["wins"] = session.get("wins", 0) + 1
        session["message"] = f"Correct! It was {target}. You got it in {session['attempts']} tries!"
    elif num < target:
        hint = "Very close!" if diff <= 5 else ("Close!" if diff <= 15 else "Too low.")
        session["message"] = f"{num} is low — {hint} Try higher."
    else:
        hint = "Very close!" if diff <= 5 else ("Close!" if diff <= 15 else "Too high.")
        session["message"] = f"{num} is high — {hint} Try lower."

    return redirect("/")

@app.post("/reset")
def reset():
    wins = session.get("wins", 0)
    init_game()
    session["wins"] = wins
    return redirect("/")

@app.route("/health")
def health():
    return {"status": "OK"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
