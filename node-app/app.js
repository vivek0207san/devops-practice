const express = require('express');
const os = require('os');
const app = express();
app.use(express.urlencoded({ extended: false }));

let tasks = [];
let nextId = 1;

const safe = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const button = (url, label, color) =>
  `<form method="post" action="${url}"><button class="${color}">${label}</button></form>`;

const style = `
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', Arial, sans-serif; min-height: 100vh; padding: 40px 16px;
         background: linear-gradient(135deg, #667eea, #764ba2); color: #333; }
  .card { max-width: 600px; margin: auto; background: white; padding: 30px;
          border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
  h1 { text-align: center; color: #5a4bd1; }
  .info { text-align: center; color: #888; font-size: 13px; margin: 8px 0 20px; }
  .add { display: flex; gap: 8px; }
  input { flex: 1; min-width: 0; padding: 12px; border: 2px solid #ddd; border-radius: 8px; font-size: 16px; }
  button { padding: 10px 14px; border: 0; border-radius: 8px; color: white; cursor: pointer; }
  button:hover { opacity: 0.85; }
  .blue { background: #5a4bd1; }
  .green { background: #22a565; }
  .red { background: #e5484d; }
  .bar { height: 10px; background: #eee; border-radius: 5px; margin: 8px 0 20px; overflow: hidden; }
  .fill { height: 100%; background: #22a565; }
  .stats { margin-top: 20px; font-weight: bold; }
  li { list-style: none; display: flex; align-items: center; gap: 8px;
       background: #f5f5fb; padding: 10px 12px; border-radius: 8px; margin-bottom: 8px; }
  li span { flex: 1; overflow-wrap: anywhere; }
  .done { text-decoration: line-through; color: #999; }
`;

app.get('/', (req, res) => {
  const completed = tasks.filter(t => t.done).length;
  const percent = tasks.length ? Math.round(completed / tasks.length * 100) : 0;
  const time = new Date().toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' });

  const list = tasks.map(t =>
    `<li><span class="${t.done ? 'done' : ''}">${safe(t.title)}</span>
     ${button('/done/' + t.id, t.done ? 'Undo' : 'Done', 'green')}
     ${button('/delete/' + t.id, 'Delete', 'red')}</li>`
  ).join('') || '<p class="info">No tasks yet. Add your first one!</p>';

  res.send(`<!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Task Manager</title>
      <style>${style}</style>
    </head>
    <body>
      <div class="card">
        <h1>🚀 Node.js Task Manager</h1>
        <p class="info">Server: ${os.hostname()}<br>${time}</p>
        <form class="add" method="post" action="/add">
          <input name="title" placeholder="What do you want to do?" required>
          <button class="blue">Add</button>
        </form>
        <p class="stats">Completed ${completed} of ${tasks.length} (${percent}%)</p>
        <div class="bar"><div class="fill" style="width:${percent}%"></div></div>
        <ul>${list}</ul>
      </div>
    </body>
    </html>`);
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
