const express = require('express');
const os = require('os');
const app = express();
app.use(express.urlencoded({ extended: false }));

let tasks = [];
let nextId = 1;

const safe = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const button = (url, label) =>
  `<form method="post" action="${url}" style="display:inline"><button>${label}</button></form>`;

app.get('/', (req, res) => {
  const list = tasks.map(t =>
    `<li>${t.done ? `<s>${safe(t.title)}</s>` : safe(t.title)}
     ${button('/done/' + t.id, 'Done / Undo')} ${button('/delete/' + t.id, 'Delete')}</li>`
  ).join('');

  res.send(`<h1>Node.js Task Manager</h1>
    <p>Server: ${os.hostname()} | Time: ${new Date().toLocaleString()}</p>
    <form method="post" action="/add">
      <input name="title" placeholder="New task" required> <button>Add</button>
    </form>
    <p>Total: ${tasks.length} | Completed: ${tasks.filter(t => t.done).length}</p>
    <ul>${list}</ul>`);
});

app.post('/add', (req, res) => {
  const title = (req.body.title || '').trim();
  if (title) tasks.push({ id: nextId++, title, done: false });
  res.redirect('/');
});

app.post('/done/:id', (req, res) => {
  const task = tasks.find(t => t.id === Number(req.params.id));
  if (task) task.done = !task.done;
  res.redirect('/');
});

app.post('/delete/:id', (req, res) => {
  tasks = tasks.filter(t => t.id !== Number(req.params.id));
  res.redirect('/');
});

app.get('/health', (req, res) => res.json({ status: 'OK', uptime: process.uptime() }));

app.listen(3000, '0.0.0.0', () => console.log('Running on port 3000'));
