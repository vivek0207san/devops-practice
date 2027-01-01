import socket
from datetime import datetime
from flask import Flask, render_template_string

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Snake Game — Python Flask</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center;
      background: linear-gradient(135deg, #0f172a, #1e1b4b, #020617);
      color: #f8fafc; padding: 16px;
    }
    .card {
      background: rgba(15, 23, 42, 0.92);
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 20px; padding: 22px; width: 100%; max-width: 460px;
      box-shadow: 0 24px 60px rgba(0,0,0,0.45); text-align: center;
    }
    h1 { margin: 0 0 4px; font-size: 1.6rem; color: #38bdf8; }
    .meta { font-size: 0.75rem; color: #94a3b8; margin-bottom: 14px; }
    .stats { display: flex; justify-content: center; gap: 10px; margin-bottom: 14px; }
    .badge {
      background: #1e293b; border: 1px solid #334155;
      padding: 6px 12px; border-radius: 999px; font-size: 0.85rem; font-weight: 600;
    }
    .badge span { color: #4ade80; }
    canvas {
      background: #020617; border: 2px solid #334155; border-radius: 12px;
      display: block; margin: 0 auto; max-width: 100%; height: auto;
    }
    .controls { display: flex; justify-content: center; gap: 10px; margin-top: 14px; }
    button {
      background: #2563eb; color: #fff; border: none; border-radius: 10px;
      padding: 9px 16px; font-weight: 600; cursor: pointer; font-size: 0.9rem;
    }
    button:hover { background: #1d4ed8; }
    button.secondary { background: #334155; }
    button.secondary:hover { background: #475569; }
    .dpad {
      display: grid; grid-template-columns: repeat(3, 52px); gap: 6px;
      justify-content: center; margin-top: 14px;
    }
    .dpad button { padding: 10px 0; font-size: 1rem; background: #1e293b; }
    .dpad button:hover { background: #334155; }
    .hint { font-size: 0.78rem; color: #94a3b8; margin-top: 10px; }
    #status { color: #facc15; font-weight: 600; min-height: 22px; margin-top: 8px; font-size: 0.9rem; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Snake Game</h1>
    <div class="meta">Server: {{ host }} | {{ time }}</div>

    <div class="stats">
      <div class="badge">Score: <span id="score">0</span></div>
      <div class="badge">Best: <span id="best">0</span></div>
    </div>

    <canvas id="game" width="400" height="400"></canvas>
    <div id="status">Press Arrow Keys or WASD to start</div>

    <div class="controls">
      <button onclick="restartGame()">Restart</button>
      <button class="secondary" onclick="togglePause()">Pause / Resume</button>
    </div>

    <div class="dpad">
      <div></div>
      <button onclick="setDir(0, -1)">▲</button>
      <div></div>
      <button onclick="setDir(-1, 0)">◄</button>
      <button onclick="setDir(0, 1)">▼</button>
      <button onclick="setDir(1, 0)">►</button>
    </div>

    <div class="hint">Keys: Arrow / WASD to move • Space to pause • R to restart</div>
  </div>

  <script>
    const canvas = document.getElementById("game");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const bestEl = document.getElementById("best");
    const statusEl = document.getElementById("status");

    const grid = 20;
    const tile = canvas.width / grid;
    let best = Number(localStorage.getItem("snake_best") || 0);
    bestEl.textContent = best;

    let snake, dir, nextDir, food, score, running, paused, gameOver, timer;

    function randomFood() {
      let pos;
      do {
        pos = { x: Math.floor(Math.random() * grid), y: Math.floor(Math.random() * grid) };
      } while (snake.some(s => s.x === pos.x && s.y === pos.y));
      return pos;
    }

    function restartGame() {
      snake = [{ x: 10, y: 10 }, { x: 9, y: 10 }, { x: 8, y: 10 }];
      dir = { x: 1, y: 0 };
      nextDir = { x: 1, y: 0 };
      score = 0;
      running = false;
      paused = false;
      gameOver = false;
      scoreEl.textContent = score;
      statusEl.textContent = "Press Arrow Keys or WASD to start";
      food = randomFood();
      clearInterval(timer);
      timer = setInterval(tick, 250);
      draw();
    }

    function setDir(x, y) {
      if (gameOver) return;
      if (x === -dir.x && y === -dir.y) return;
      nextDir = { x, y };
      if (!running) {
        running = true;
        statusEl.textContent = "";
      }
    }

    function togglePause() {
      if (!running || gameOver) return;
      paused = !paused;
      statusEl.textContent = paused ? "Paused" : "";
    }

    function tick() {
      if (!running || paused || gameOver) return;
      dir = nextDir;
      const head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };

      if (head.x < 0 || head.x >= grid || head.y < 0 || head.y >= grid ||
          snake.some(s => s.x === head.x && s.y === head.y)) {
        gameOver = true;
        statusEl.textContent = "Game Over! Press R or Restart";
        return;
      }

      snake.unshift(head);
      if (head.x === food.x && head.y === food.y) {
        score++;
        scoreEl.textContent = score;
        if (score > best) {
          best = score;
          localStorage.setItem("snake_best", best);
          bestEl.textContent = best;
        }
        food = randomFood();
      } else {
        snake.pop();
      }
      draw();
    }

    function draw() {
      ctx.fillStyle = "#020617";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.strokeStyle = "rgba(51, 65, 85, 0.25)";
      for (let i = 0; i <= grid; i++) {
        ctx.beginPath(); ctx.moveTo(i * tile, 0); ctx.lineTo(i * tile, canvas.height); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, i * tile); ctx.lineTo(canvas.width, i * tile); ctx.stroke();
      }

      ctx.fillStyle = "#f43f5e";
      ctx.beginPath();
      ctx.arc(food.x * tile + tile / 2, food.y * tile + tile / 2, tile / 2 - 2, 0, Math.PI * 2);
      ctx.fill();

      snake.forEach((part, idx) => {
        ctx.fillStyle = idx === 0 ? "#4ade80" : "#22c55e";
        ctx.fillRect(part.x * tile + 1, part.y * tile + 1, tile - 2, tile - 2);
      });
    }

    window.addEventListener("keydown", (e) => {
      const k = e.key.toLowerCase();
      if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(k)) {
        e.preventDefault();
      }
      if (k === "arrowup" || k === "w") setDir(0, -1);
      else if (k === "arrowdown" || k === "s") setDir(0, 1);
      else if (k === "arrowleft" || k === "a") setDir(-1, 0);
      else if (k === "arrowright" || k === "d") setDir(1, 0);
      else if (k === " ") togglePause();
      else if (k === "r") restartGame();
    });

    restartGame();
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    return render_template_string(PAGE, host=socket.gethostname(), time=now)

@app.route("/health")
def health():
    return {"status": "OK"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
