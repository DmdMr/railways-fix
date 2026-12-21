<script lang="ts">
  import { onMount } from 'svelte';
  import AddRecordModal from '#lib/AddRecordModal.svelte';
  import AdminModal from '#lib/AdminModal.svelte';
  import {
    formatMinutes,
    getAllowedDates,
    INITIAL_DEPARTMENTS,
    INITIAL_WORK_FRONTS,
    type DepartmentOption,
    type JournalRecord,
    type WorkFrontOption
  } from '#lib/journalRules';

  const STORAGE_KEYS = {
    records: 'railflow_records_v1',
    departments: 'railflow_departments_v1',
    workFronts: 'railflow_work_fronts_v1'
  };

  const { today } = getAllowedDates();

  type ColumnKey =
    | 'taskDate'
    | 'department'
    | 'workFront'
    | 'scheduleWindow'
    | 'onSchedule'
    | 'scheduleDelayReason'
    | 'factStart'
    | 'factEnd'
    | 'plannedDurationMinutes'
    | 'factDurationMinutes'
    | 'timeSummary'
    | 'processingDelayReason'
    | 'planWagons'
    | 'factWagons'
    | 'executionPercent'
    | 'wagonSummary'
    | 'wagonType'
    | 'requestDelayReason';

  interface ColumnDef {
    key: ColumnKey;
    label: string;
    filterType: 'text' | 'select';
    align?: 'left' | 'center' | 'right';
    mono?: boolean;
  }

  const COLUMNS: ColumnDef[] = [
    { key: 'taskDate', label: 'Дата', filterType: 'text', align: 'center', mono: true },
    { key: 'department', label: 'Цех', filterType: 'select' },
    { key: 'workFront', label: 'Фронт', filterType: 'text' },
    { key: 'scheduleWindow', label: 'Время по графику', filterType: 'text', align: 'center', mono: true },
    { key: 'onSchedule', label: 'Обработка по графику', filterType: 'select', align: 'center' },
    { key: 'scheduleDelayReason', label: 'Причины невыполнения графика', filterType: 'text' },
    { key: 'factStart', label: 'Начало обработки', filterType: 'text', align: 'center', mono: true },
    { key: 'factEnd', label: 'Конец обработки', filterType: 'text', align: 'center', mono: true },
    { key: 'plannedDurationMinutes', label: 'Плановое время', filterType: 'text', align: 'right', mono: true },
    { key: 'factDurationMinutes', label: 'Итоговое время', filterType: 'text', align: 'right', mono: true },
    { key: 'timeSummary', label: 'Итог по времени', filterType: 'text', align: 'center' },
    { key: 'processingDelayReason', label: 'Причины невыполнения обработки', filterType: 'text' },
    { key: 'planWagons', label: 'План по вагонам', filterType: 'text', align: 'right', mono: true },
    { key: 'factWagons', label: 'Факт по вагонам', filterType: 'text', align: 'right', mono: true },
    { key: 'executionPercent', label: '% выполнения', filterType: 'text', align: 'right', mono: true },
    { key: 'wagonSummary', label: 'Итог по вагонам', filterType: 'select', align: 'center' },
    { key: 'wagonType', label: 'Род ПС', filterType: 'select', align: 'center' },
    { key: 'requestDelayReason', label: 'Причины невыполнения заявки', filterType: 'text' }
  ];

  let departments: DepartmentOption[] = [...INITIAL_DEPARTMENTS];
  let workFronts: WorkFrontOption[] = [...INITIAL_WORK_FRONTS];
  let records: JournalRecord[] = [
    {
      id: 1,
      taskDate: today,
      departmentId: 1,
      workFrontId: 10,
      scheduleWindow: '04:30-06:00',
      onSchedule: 'Нет',
      scheduleDelayReason: 'Отвлечение локомотива (по указанию начальника смены)',
      factStart: `${today}T04:10`,
      factEnd: `${today}T06:40`,
      plannedDurationMinutes: 90,
      factDurationMinutes: 150,
      timeSummary: 'Превышение (+01:00)',
      processingDelayReason: 'Отсутствие ответственного по транспорту',
      planWagons: 5,
      factWagons: 3,
      executionPercent: 60,
      wagonSummary: 'Не выполнено',
      wagonType: 'ЦС',
      requestDelayReason: 'Путь не соответствует требованиям безопасности движения (по вине ДТиЛ)'
    }
  ];

  let modalOpen = false;
  let editingRecord: JournalRecord | null = null;
  let adminOpen = false;

  let sortKey: ColumnKey | null = null;
  let sortDir: 'asc' | 'desc' = 'asc';

  let filters: Record<ColumnKey, string> = {
    taskDate: '',
    department: '',
    workFront: '',
    scheduleWindow: '',
    onSchedule: '',
    scheduleDelayReason: '',
    factStart: '',
    factEnd: '',
    plannedDurationMinutes: '',
    factDurationMinutes: '',
    timeSummary: '',
    processingDelayReason: '',
    planWagons: '',
    factWagons: '',
    executionPercent: '',
    wagonSummary: '',
    wagonType: '',
    requestDelayReason: ''
  };

  onMount(() => {
    try {
      const savedDepts = localStorage.getItem(STORAGE_KEYS.departments);
      const savedFronts = localStorage.getItem(STORAGE_KEYS.workFronts);
      const savedRecords = localStorage.getItem(STORAGE_KEYS.records);
      if (savedDepts) departments = JSON.parse(savedDepts);
      if (savedFronts) workFronts = JSON.parse(savedFronts);
      if (savedRecords) records = JSON.parse(savedRecords);
    } catch {
      // игнорируем повреждённый storage
    }
  });

  function persistAll() {
    try {
      localStorage.setItem(STORAGE_KEYS.departments, JSON.stringify(departments));
      localStorage.setItem(STORAGE_KEYS.workFronts, JSON.stringify(workFronts));
      localStorage.setItem(STORAGE_KEYS.records, JSON.stringify(records));
    } catch {
      // игнорируем ошибки квоты
    }
  }

  function deptName(id: number): string {
    return departments.find((d) => d.id === id)?.name ?? String(id);
  }

  function frontName(id: number | null): string {
    if (!id) return '—';
    return workFronts.find((f) => f.id === id)?.name ?? String(id);
  }

  function getCellDisplay(r: JournalRecord, key: ColumnKey): string {
    switch (key) {
      case 'taskDate':
        return r.taskDate;
      case 'department':
        return deptName(r.departmentId);
      case 'workFront':
        return frontName(r.workFrontId);
      case 'scheduleWindow':
        return r.scheduleWindow || '—';
      case 'onSchedule':
        return r.onSchedule || '—';
      case 'scheduleDelayReason':
        return r.scheduleDelayReason || '—';
      case 'factStart':
        return r.factStart ? r.factStart.replace('T', ' ') : '—';
      case 'factEnd':
        return r.factEnd ? r.factEnd.replace('T', ' ') : '—';
      case 'plannedDurationMinutes':
        return formatMinutes(r.plannedDurationMinutes);
      case 'factDurationMinutes':
        return formatMinutes(r.factDurationMinutes);
      case 'timeSummary':
        return r.timeSummary || '—';
      case 'processingDelayReason':
        return r.processingDelayReason || '—';
      case 'planWagons':
        return r.planWagons !== null ? String(r.planWagons) : '—';
      case 'factWagons':
        return r.factWagons !== null ? String(r.factWagons) : '—';
      case 'executionPercent':
        return r.executionPercent !== null ? `${r.executionPercent}%` : '—';
      case 'wagonSummary':
        return r.wagonSummary || '—';
      case 'wagonType':
        return r.wagonType || '—';
      case 'requestDelayReason':
        return r.requestDelayReason || '—';
    }
  }

  function getBadgeTone(key: ColumnKey, val: string): 'ok' | 'bad' | 'warn' | 'neutral' | null {
    if (val === '—') return null;
    if (key === 'onSchedule') {
      if (val === 'Да') return 'ok';
      if (val === 'Нет') return 'bad';
    }
    if (key === 'wagonSummary') {
      if (val === 'Выполнено') return 'ok';
      if (val === 'Не выполнено') return 'bad';
    }
    if (key === 'timeSummary') {
      if (val === 'В норме') return 'ok';
      if (val.startsWith('Превышение') || val === 'Ошибка') return 'warn';
      if (val.startsWith('Раньше')) return 'neutral';
    }
    if (key === 'wagonType') return 'neutral';
    return null;
  }

  function getSortValue(r: JournalRecord, key: ColumnKey): string | number {
    switch (key) {
      case 'plannedDurationMinutes':
        return r.plannedDurationMinutes ?? -1;
      case 'factDurationMinutes':
        return r.factDurationMinutes ?? -1;
      case 'planWagons':
        return r.planWagons ?? -1;
      case 'factWagons':
        return r.factWagons ?? -1;
      case 'executionPercent':
        return r.executionPercent ?? -1;
      default:
        return getCellDisplay(r, key);
    }
  }

  function toggleSort(key: ColumnKey) {
    if (sortKey !== key) {
      sortKey = key;
      sortDir = 'asc';
    } else if (sortDir === 'asc') {
      sortDir = 'desc';
    } else {
      sortKey = null;
      sortDir = 'asc';
    }
  }

  function resetFilters() {
    for (const k of Object.keys(filters) as ColumnKey[]) {
      filters[k] = '';
    }
    filters = { ...filters };
  }

  $: hasActiveFilters = Object.values(filters).some((v) => v.trim() !== '');

  $: selectOptionsByColumn = {
    department: Array.from(new Set(records.map((r) => deptName(r.departmentId)))),
    onSchedule: ['Да', 'Нет'],
    wagonSummary: ['Выполнено', 'Не выполнено'],
    wagonType: Array.from(new Set(records.map((r) => r.wagonType).filter(Boolean)))
  } as Partial<Record<ColumnKey, string[]>>;

  $: filteredAndSortedRecords = (() => {
    const filtered = records.filter((r) => {
      for (const col of COLUMNS) {
        const q = filters[col.key].trim().toLowerCase();
        if (!q) continue;
        const val = getCellDisplay(r, col.key).toLowerCase();
        if (col.filterType === 'select') {
          if (val !== q) return false;
        } else {
          if (!val.includes(q)) return false;
        }
      }
      return true;
    });

    if (!sortKey) return filtered;

    const key = sortKey;
    const dir = sortDir === 'asc' ? 1 : -1;
    return [...filtered].sort((a, b) => {
      const va = getSortValue(a, key);
      const vb = getSortValue(b, key);
      if (typeof va === 'number' && typeof vb === 'number') {
        return (va - vb) * dir;
      }
      return String(va).localeCompare(String(vb), 'ru') * dir;
    });
  })();

  $: noScheduleCount = records.filter((r) => r.onSchedule === 'Нет').length;
  $: completedWagonsCount = records.filter((r) => r.wagonSummary === 'Выполнено').length;

  function openCreateModal() {
    editingRecord = null;
    modalOpen = true;
  }

  function openEditModal(record: JournalRecord) {
    editingRecord = { ...record };
    modalOpen = true;
  }

  function handleSaveRecord(event: CustomEvent<JournalRecord>) {
    const saved = event.detail;
    const exists = records.some((r) => r.id === saved.id);
    if (exists) {
      records = records.map((r) => (r.id === saved.id ? saved : r));
    } else {
      records = [saved, ...records];
    }
    persistAll();
    modalOpen = false;
    editingRecord = null;
  }

  function handleUpdateRefs(
    event: CustomEvent<{ departments: DepartmentOption[]; workFronts: WorkFrontOption[] }>
  ) {
    departments = event.detail.departments;
    workFronts = event.detail.workFronts;
    persistAll();
  }
</script>

<div class="app-shell">
  <main class="page">
    <header class="topbar">
      <div class="title-block">
        <h1>RailFlow — Журнал обработки</h1>
        <div class="stats">
          <span class="stat-pill">Показано: <strong>{filteredAndSortedRecords.length}</strong> из {records.length}</span>
          <span class="stat-pill stat-pill--warn">Не по графику: <strong>{noScheduleCount}</strong></span>
          <span class="stat-pill stat-pill--ok">Вагоны выполнены: <strong>{completedWagonsCount}</strong></span>
        </div>
      </div>

      <div class="toolbar-actions">
        {#if hasActiveFilters}
          <button type="button" class="btn btn--ghost" on:click={resetFilters}>Сбросить фильтры</button>
        {/if}
        <button type="button" class="btn btn--secondary" on:click={() => (adminOpen = true)}>⚙ Админка</button>
        <button type="button" class="btn btn--primary" on:click={openCreateModal}>+ Добавить запись</button>
      </div>
    </header>

    <section class="table-card">
      <div class="table-wrap">
        <table>
          <thead>
            <tr class="head-row">
              <th class="sticky-col" title="Редактировать">✎</th>
              {#each COLUMNS as col}
                <th class={`align-${col.align ?? 'left'}`}>
                  <button
                    type="button"
                    class="sort-btn"
                    class:is-sorted={sortKey === col.key}
                    on:click={() => toggleSort(col.key)}
                  >
                    <span>{col.label}</span>
                    <span class="sort-ind">
                      {#if sortKey === col.key}
                        {sortDir === 'asc' ? '↑' : '↓'}
                      {:else}
                        ⇅
                      {/if}
                    </span>
                  </button>
                </th>
              {/each}
            </tr>
            <tr class="filter-row">
              <th class="sticky-col"></th>
              {#each COLUMNS as col}
                <th>
                  {#if col.filterType === 'select'}
                    <select bind:value={filters[col.key]} aria-label={`Фильтр: ${col.label}`}>
                      <option value="">Все</option>
                      {#each selectOptionsByColumn[col.key] ?? [] as opt}
                        <option value={opt}>{opt}</option>
                      {/each}
                    </select>
                  {:else}
                    <input
                      type="text"
                      bind:value={filters[col.key]}
                      placeholder="Фильтр..."
                      aria-label={`Фильтр: ${col.label}`}
                    />
                  {/if}
                </th>
              {/each}
            </tr>
          </thead>
          <tbody>
            {#if filteredAndSortedRecords.length === 0}
              <tr>
                <td colspan={COLUMNS.length + 1} class="empty">
                  Нет записей, подходящих под выбранные фильтры.
                </td>
              </tr>
            {:else}
              {#each filteredAndSortedRecords as r (r.id)}
                <tr>
                  <td class="sticky-col">
                    <button
                      type="button"
                      class="edit-btn"
                      title="Редактировать запись"
                      on:click={() => openEditModal(r)}
                    >
                      ✎
                    </button>
                  </td>
                  {#each COLUMNS as col}
                    {@const val = getCellDisplay(r, col.key)}
                    {@const tone = getBadgeTone(col.key, val)}
                    <td class={`align-${col.align ?? 'left'}`} class:mono={col.mono} class:muted={val === '—'}>
                      {#if tone}
                        <span class={`badge badge--${tone}`}>{val}</span>
                      {:else}
                        {val}
                      {/if}
                    </td>
                  {/each}
                </tr>
              {/each}
            {/if}
          </tbody>
        </table>
      </div>
    </section>

    <AddRecordModal
      open={modalOpen}
      nextId={records.length ? Math.max(...records.map((r) => r.id)) + 1 : 1}
      {departments}
      {workFronts}
      {editingRecord}
      on:close={() => {
        modalOpen = false;
        editingRecord = null;
      }}
      on:save={handleSaveRecord}
    />

    <AdminModal
      open={adminOpen}
      {departments}
      {workFronts}
      on:close={() => (adminOpen = false)}
      on:updateRefs={handleUpdateRefs}
    />
  </main>
</div>

<style>
  :global(body) {
    margin: 0;
    background: #f3f5f8;
    color: #1e293b;
    font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Roboto, sans-serif;
    -webkit-font-smoothing: antialiased;
  }

  .app-shell {
    min-height: 100vh;
    padding: 1.5rem 1.25rem 2.5rem;
  }

  .page {
    max-width: 1560px;
    margin: 0 auto;
  }

  .topbar {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 1rem;
    flex-wrap: wrap;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1.15rem 1.4rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 4px 14px rgba(15, 23, 42, 0.03);
  }

  .title-block h1 {
    margin: 0;
    font-size: 1.45rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #0f172a;
  }

  .stats {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-top: 0.55rem;
  }

  .stat-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    color: #475569;
    font-size: 0.8rem;
  }

  .stat-pill strong {
    color: #0f172a;
    font-weight: 600;
  }

  .stat-pill--warn {
    background: #fdf6f6;
    border-color: #f3dada;
    color: #883939;
  }

  .stat-pill--warn strong {
    color: #7f1d1d;
  }

  .stat-pill--ok {
    background: #f3faf6;
    border-color: #d4ecde;
    color: #276246;
  }

  .stat-pill--ok strong {
    color: #14532d;
  }

  .toolbar-actions {
    display: flex;
    gap: 0.55rem;
    flex-wrap: wrap;
  }

  .btn {
    padding: 0.55rem 0.95rem;
    border-radius: 9px;
    font-size: 0.875rem;
    font-weight: 500;
    cursor: pointer;
    transition: background-color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
  }

  .btn--primary {
    background: #2b4c7e;
    color: #ffffff;
    border: 1px solid #2b4c7e;
    font-weight: 600;
    box-shadow: 0 1px 2px rgba(43, 76, 126, 0.2);
  }

  .btn--primary:hover {
    background: #223d66;
    border-color: #223d66;
  }

  .btn--secondary {
    background: #ffffff;
    color: #334155;
    border: 1px solid #cbd5e1;
  }

  .btn--secondary:hover {
    background: #f8fafc;
    border-color: #94a3b8;
  }

  .btn--ghost {
    background: #f1f5f9;
    color: #475569;
    border: 1px solid transparent;
  }

  .btn--ghost:hover {
    background: #e2e8f0;
    color: #0f172a;
  }

  .table-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 6px 20px rgba(15, 23, 42, 0.03);
  }

  .table-wrap {
    overflow-x: auto;
  }

  table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 0.84rem;
    white-space: nowrap;
  }

  th, td {
    border-bottom: 1px solid #edf2f7;
    border-right: 1px solid #f1f5f9;
    padding: 0.58rem 0.75rem;
    text-align: left;
  }

  th:last-child, td:last-child {
    border-right: none;
  }

  .align-center { text-align: center; }
  .align-right { text-align: right; }
  .mono { font-variant-numeric: tabular-nums; }
  .muted { color: #94a3b8; }

  .head-row th {
    background: #f8fafc;
    color: #334155;
    font-weight: 600;
    font-size: 0.81rem;
    padding-top: 0.7rem;
    padding-bottom: 0.65rem;
    border-bottom: 1px solid #e2e8f0;
  }

  .filter-row th {
    background: #f8fafc;
    padding: 0.4rem 0.5rem;
    border-bottom: 1px solid #e2e8f0;
  }

  .filter-row input,
  .filter-row select {
    box-sizing: border-box;
    width: 100%;
    min-width: 84px;
    padding: 0.34rem 0.5rem;
    border: 1px solid #dbe2ea;
    border-radius: 7px;
    font-size: 0.78rem;
    color: #1e293b;
    background: #ffffff;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }

  .filter-row input::placeholder {
    color: #94a3b8;
  }

  .filter-row input:focus,
  .filter-row select:focus {
    outline: none;
    border-color: #6488b8;
    box-shadow: 0 0 0 2px rgba(100, 136, 184, 0.16);
  }

  tbody tr {
    transition: background-color 0.12s ease;
  }

  tbody tr:nth-child(even) td {
    background: #fcfdfe;
  }

  tbody tr:hover td {
    background: #f4f7fb;
  }

  tbody tr:last-child td {
    border-bottom: none;
  }

  .sticky-col {
    position: sticky;
    left: 0;
    background: #ffffff;
    z-index: 3;
    text-align: center;
    width: 44px;
    min-width: 44px;
    box-shadow: 2px 0 6px -2px rgba(15, 23, 42, 0.06);
  }

  tbody tr:nth-child(even) .sticky-col {
    background: #fcfdfe;
  }

  tbody tr:hover .sticky-col {
    background: #f4f7fb;
  }

  .head-row .sticky-col,
  .filter-row .sticky-col {
    background: #f8fafc;
    z-index: 4;
  }

  .sort-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    border: none;
    background: transparent;
    padding: 0;
    font: inherit;
    color: inherit;
    cursor: pointer;
  }

  .sort-btn:hover {
    color: #2b4c7e;
  }

  .sort-btn.is-sorted {
    color: #2b4c7e;
  }

  .sort-ind {
    color: #94a3b8;
    font-size: 0.76rem;
  }

  .sort-btn.is-sorted .sort-ind {
    color: #2b4c7e;
  }

  .edit-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border: 1px solid #e2e8f0;
    background: #ffffff;
    color: #475569;
    border-radius: 7px;
    cursor: pointer;
    font-size: 0.85rem;
    transition: all 0.15s ease;
  }

  .edit-btn:hover {
    background: #eef3f9;
    border-color: #b8c9df;
    color: #2b4c7e;
  }

  .badge {
    display: inline-flex;
    align-items: center;
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
    font-size: 0.77rem;
    font-weight: 500;
    line-height: 1.25;
  }

  .badge--ok {
    background: #eaf7f0;
    color: #236b48;
  }

  .badge--bad {
    background: #fdf0f0;
    color: #9f3333;
  }

  .badge--warn {
    background: #fef6e7;
    color: #8f5818;
  }

  .badge--neutral {
    background: #eef2f7;
    color: #3e5066;
  }

  .empty {
    text-align: center;
    padding: 2rem 1rem;
    color: #64748b;
  }
</style>