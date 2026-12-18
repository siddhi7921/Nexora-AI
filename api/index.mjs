import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const seedPath = path.join(process.cwd(), 'project_sensial_ai', 'data.json');
const tmpStorePath = '/tmp/nexora-data.json';

const initialData = {
  projects: [
    { id: 'p1', name: 'Nova Commerce', owner: 'Siddhinath', dueDate: '2026-09-18', progress: 62, budget: '$48,000', status: 'At risk' },
    { id: 'p2', name: 'Atlas Mobile', owner: 'Ravi Kumar', dueDate: '2026-10-06', progress: 78, budget: '$31,500', status: 'On track' },
    { id: 'p3', name: 'Core Platform', owner: 'Ava Wilson', dueDate: '2026-09-09', progress: 41, budget: '$64,000', status: 'At risk' }
  ],
  tasks: [
    { id: 't1', projectId: 'p1', title: 'Authentication API', assignee: 'Rahul S.', dueDate: '2026-08-29', status: 'Blocked', priority: 'High', dependency: 'Security review' },
    { id: 't2', projectId: 'p1', title: 'Checkout integration', assignee: 'Priya N.', dueDate: '2026-09-02', status: 'In progress', priority: 'High', dependency: 'Authentication API' },
    { id: 't3', projectId: 'p1', title: 'Analytics events', assignee: 'Leo M.', dueDate: '2026-09-06', status: 'Todo', priority: 'Medium', dependency: '' },
    { id: 't4', projectId: 'p2', title: 'Offline sync', assignee: 'Rahul S.', dueDate: '2026-09-13', status: 'In progress', priority: 'Medium', dependency: '' },
    { id: 't5', projectId: 'p3', title: 'Database migration', assignee: 'Ava W.', dueDate: '2026-08-26', status: 'Blocked', priority: 'High', dependency: 'Schema approval' },
    { id: 't6', projectId: 'p3', title: 'Load test', assignee: 'Leo M.', dueDate: '2026-09-01', status: 'Todo', priority: 'High', dependency: 'Database migration' }
  ]
};

function loadDb() {
  for (const candidate of [tmpStorePath, seedPath]) {
    try {
      if (fs.existsSync(candidate)) {
        return JSON.parse(fs.readFileSync(candidate, 'utf8'));
      }
    } catch {
      // Fall back to next source
    }
  }
  return structuredClone(initialData);
}

function saveDb(db) {
  try {
    fs.writeFileSync(tmpStorePath, JSON.stringify(db, null, 2));
  } catch {
    // Ephemeral fallback when filesystem is read-only
  }
}

function risk(db, project) {
  const tasks = db.tasks.filter((t) => t.projectId === project.id);
  const today = new Date('2026-08-28T00:00:00Z');
  const overdue = tasks.filter((t) => new Date(t.dueDate + 'T00:00:00Z') < today && t.status !== 'Done').length;
  const blocked = tasks.filter((t) => t.status === 'Blocked').length;
  const nearDeadline = (new Date(project.dueDate + 'T00:00:00Z') - today) / 86400000 < 14 ? 12 : 0;
  return Math.min(98, 18 + blocked * 19 + overdue * 16 + (100 - project.progress) * 0.35 + nearDeadline);
}

function metrics(db) {
  const total = db.tasks.length;
  const done = db.tasks.filter((t) => t.status === 'Done').length;
  const blocked = db.tasks.filter((t) => t.status === 'Blocked').length;
  const overdue = db.tasks.filter((t) => new Date(t.dueDate) < new Date('2026-08-28') && t.status !== 'Done').length;
  return {
    projects: db.projects.length,
    totalTasks: total,
    completedTasks: done,
    blockedTasks: blocked,
    overdueTasks: overdue,
    completion: total ? Math.round((done / total) * 100) : 0,
  };
}

function assistant(db, question) {
  const q = String(question || '').toLowerCase();
  const blocked = db.tasks.filter((t) => t.status === 'Blocked');
  const workload = Object.entries(
    db.tasks.reduce((acc, t) => {
      if (t.status !== 'Done') acc[t.assignee] = (acc[t.assignee] || 0) + 1;
      return acc;
    }, {})
  ).sort((a, b) => b[1] - a[1]);
  const riskiest = [...db.projects].sort((a, b) => risk(db, b) - risk(db, a))[0];
  if (q.includes('workload') || q.includes('developer') || q.includes('overload')) {
    return `${workload[0]?.[0] || 'No one'} has the highest active workload with ${workload[0]?.[1] || 0} tasks. Consider moving one lower-priority item before assigning more work.`;
  }
  if (q.includes('priority') || q.includes('prioritize') || q.includes('next')) {
    return `Prioritize ${blocked.map((t) => t.title).join(' and ') || 'the highest-risk work'} first. Clearing these blockers unlocks dependent tasks and reduces delivery risk fastest.`;
  }
  if (q.includes('summary') || q.includes('today') || q.includes('progress')) {
    const m = metrics(db);
    return `Today: ${m.totalTasks} tracked tasks, ${blocked.length} blocked, and ${m.overdueTasks} overdue. ${riskiest.name} needs attention: its current risk score is ${Math.round(risk(db, riskiest))}%.`;
  }
  return `${riskiest.name} is the highest-risk project at ${Math.round(risk(db, riskiest))}%. The main drivers are ${blocked.length} blocked task(s), ${metrics(db).overdueTasks} overdue task(s), and its ${riskiest.progress}% completion level. Start by resolving ${blocked[0]?.title || 'the next critical dependency'}.`;
}

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PATCH, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') return res.status(204).end();

  const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
  const db = loadDb();
  const payload = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});

  try {
    if (url.pathname === '/api/health') return res.status(200).json({ status: 'ok' });
    if (url.pathname === '/api/dashboard') {
      return res.status(200).json({
        metrics: metrics(db),
        projects: db.projects.map((p) => ({ ...p, risk: Math.round(risk(db, p)) })),
        tasks: db.tasks,
      });
    }
    if (url.pathname === '/api/projects' && req.method === 'GET') {
      return res.status(200).json(db.projects.map((p) => ({ ...p, risk: Math.round(risk(db, p)) })));
    }
    if (url.pathname === '/api/projects' && req.method === 'POST') {
      if (!payload.name || !payload.dueDate) return res.status(400).json({ error: 'name and dueDate are required' });
      const project = {
        id: crypto.randomUUID(),
        name: payload.name,
        owner: payload.owner || 'Unassigned',
        dueDate: payload.dueDate,
        progress: 0,
        budget: payload.budget || '—',
        status: 'On track',
      };
      db.projects.push(project);
      saveDb(db);
      return res.status(201).json(project);
    }
    if (url.pathname === '/api/tasks' && req.method === 'POST') {
      if (!payload.title || !payload.projectId || !payload.dueDate) {
        return res.status(400).json({ error: 'title, projectId and dueDate are required' });
      }
      const task = {
        id: crypto.randomUUID(),
        title: payload.title,
        projectId: payload.projectId,
        assignee: payload.assignee || 'Unassigned',
        dueDate: payload.dueDate,
        status: payload.status || 'Todo',
        priority: payload.priority || 'Medium',
        dependency: payload.dependency || '',
      };
      db.tasks.push(task);
      saveDb(db);
      return res.status(201).json(task);
    }
    if (url.pathname.startsWith('/api/tasks/') && req.method === 'PATCH') {
      const id = url.pathname.split('/').pop();
      const task = db.tasks.find((t) => t.id === id);
      if (!task) return res.status(404).json({ error: 'Task not found' });
      Object.assign(task, payload);
      saveDb(db);
      return res.status(200).json(task);
    }
    if (url.pathname === '/api/assistant' && req.method === 'POST') {
      return res.status(200).json({ answer: assistant(db, payload.question) });
    }
    return res.status(404).json({ error: 'Not found' });
  } catch (err) {
    return res.status(500).json({ error: err?.message || 'Internal server error' });
  }
}
