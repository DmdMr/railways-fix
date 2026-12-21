const API_BASE = 'http://127.0.0.1:8000';

export interface ShipmentTask {
  id: number;
  task_date: string;
  department_id: number;
  work_front_id: number | null;
  scheduled_time_start: string | null;
  scheduled_time_end: string | null;
  plan_wagons: number;
  fact_wagons: number;
  execution_percentage: number | null;
  wagon_status: string | null;
  task_status: string;
  is_rzd_checked: boolean | null;
  is_wagon_ready: boolean | null;
}

export interface Department {
  id: number;
  name: string;
  code: string | null;
  is_active: boolean;
}

export async function fetchTasks(params?: { status?: string; department_id?: number }): Promise<ShipmentTask[]> {
  const url = new URL(`${API_BASE}/api/tasks`);
  if (params?.status) url.searchParams.set('status', params.status);
  if (params?.department_id) url.searchParams.set('department_id', String(params.department_id));
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to load tasks: ${res.status}`);
  return res.json();
}

export async function fetchDepartments(): Promise<Department[]> {
  const res = await fetch(`${API_BASE}/api/references/departments`);
  if (!res.ok) throw new Error(`Failed to load departments: ${res.status}`);
  return res.json();
}

export async function createTask(payload: {
  task_date: string;
  department_id: number;
  plan_wagons: number;
  fact_wagons?: number;
  task_status?: string;
}): Promise<ShipmentTask> {
  const res = await fetch(`${API_BASE}/api/tasks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error(`Failed to create task: ${res.status}`);
  return res.json();
}

export async function updateTaskFact(id: number, fact_wagons: number, task_status: string): Promise<ShipmentTask> {
  const res = await fetch(`${API_BASE}/api/tasks/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ fact_wagons, task_status })
  });
  if (!res.ok) throw new Error(`Failed to update task: ${res.status}`);
  return res.json();
}