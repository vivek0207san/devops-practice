import socket
from datetime import datetime
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
tasks = []
next_id = 1

PAGE = """
<h1>Python Task Manager</h1>
<p>Server: {{ host }} | Time: {{ time }}</p>
<form method="post" action="/add">
  <input name="title" placeholder="New task" required> <button>Add</button>
</form>
<p>Total: {{ tasks|length }} | Completed: {{ tasks|selectattr('done')|list|length }}</p>
<ul>
{% for t in tasks %}
  <li>
    {% if t.done %}<s>{{ t.title }}</s>{% else %}{{ t.title }}{% endif %}
    <form method="post" action="/done/{{ t.id }}" style="display:inline"><button>Done / Undo</button></form>
    <form method="post" action="/delete/{{ t.id }}" style="display:inline"><button>Delete</button></form>
  </li>
{% endfor %}
</ul>
"""

@app.route("/")
def home():
    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    return render_template_string(PAGE, tasks=tasks, host=socket.gethostname(), time=now)

@app.post("/add")
def add():
    global next_id
    title = request.form.get("title", "").strip()
    if title:
        tasks.append({"id": next_id, "title": title, "done": False})
        next_id += 1
    return redirect("/")

@app.post("/done/<int:task_id>")
def done(task_id):
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = not t["done"]
    return redirect("/")

@app.post("/delete/<int:task_id>")
def delete(task_id):
    tasks[:] = [t for t in tasks if t["id"] != task_id]
    return redirect("/")

@app.route("/health")
def health():
    return {"status": "OK"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
