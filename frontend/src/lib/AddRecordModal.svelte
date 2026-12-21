<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import {
    computeJournalMetrics,
    formatMinutes,
    getAllowedDates,
    PROCESSING_DELAY_REASONS,
    REQUEST_DELAY_REASONS,
    SCHEDULE_DELAY_REASONS,
    WAGON_TYPES,
    type DepartmentOption,
    type JournalRecord,
    type WorkFrontOption
  } from '#lib/journalRules';

  export let open = false;
  export let nextId = 1;
  export let departments: DepartmentOption[] = [];
  export let workFronts: WorkFrontOption[] = [];
  export let editingRecord: JournalRecord | null = null;

  const dispatch = createEventDispatcher<{ close: void; save: JournalRecord }>();
  const { today, yesterday } = getAllowedDates();

  let taskDate = today;
  let departmentId = 0;
  let workFrontId: number | null = null;
  let scheduleWindow = '';
  let scheduleDelayReason = '';
  let factStart = '';
  let factEnd = '';
  let processingDelayReason = '';
  let planWagons = '';
  let factWagons = '';
  let wagonType = WAGON_TYPES[0];
  let requestDelayReason = '';
  let formError = '';
  let initializedForKey = '';

  $: availableFronts = workFronts.filter((f) => f.departmentId === Number(departmentId));
  $: selectedFront = availableFronts.find((f) => f.id === Number(workFrontId)) ?? null;
  $: availableWindows = (() => {
    const base = selectedFront?.scheduleWindows ?? [];
    if (scheduleWindow && !base.includes(scheduleWindow)) {
      return [scheduleWindow, ...base];
    }
    return base;
  })();

  $: parsedPlan = planWagons === '' ? null : Math.max(0, Math.trunc(Number(planWagons)));
  $: parsedFact = factWagons === '' ? null : Math.max(0, Math.trunc(Number(factWagons)));

  $: metrics = computeJournalMetrics({
    scheduleWindow,
    factStart,
    factEnd,
    planWagons: parsedPlan,
    factWagons: parsedFact
  });

  $: if (metrics.onSchedule !== 'Нет') {
    scheduleDelayReason = '';
  }

  function handleDeptChange() {
    const firstFront = workFronts.find((f) => f.departmentId === Number(departmentId));
    workFrontId = firstFront ? firstFront.id : null;
    scheduleWindow = firstFront?.scheduleWindows[0] ?? '';
  }

  function handleFrontChange() {
    const front = workFronts.find((f) => f.id === Number(workFrontId));
    scheduleWindow = front?.scheduleWindows[0] ?? '';
  }

  function initFromState() {
    formError = '';
    if (editingRecord) {
      taskDate = editingRecord.taskDate;
      departmentId = editingRecord.departmentId;
      workFrontId = editingRecord.workFrontId;
      scheduleWindow = editingRecord.scheduleWindow;
      scheduleDelayReason = editingRecord.scheduleDelayReason;
      factStart = editingRecord.factStart;
      factEnd = editingRecord.factEnd;
      processingDelayReason = editingRecord.processingDelayReason;
      planWagons = editingRecord.planWagons !== null ? String(editingRecord.planWagons) : '';
      factWagons = editingRecord.factWagons !== null ? String(editingRecord.factWagons) : '';
      wagonType = editingRecord.wagonType || WAGON_TYPES[0];
      requestDelayReason = editingRecord.requestDelayReason;
    } else {
      taskDate = today;
      departmentId = departments[0]?.id ?? 0;
      handleDeptChange();
      scheduleDelayReason = '';
      factStart = '';
      factEnd = '';
      processingDelayReason = '';
      planWagons = '';
      factWagons = '';
      wagonType = WAGON_TYPES[0];
      requestDelayReason = '';
    }
  }

  $: {
    const key = open ? `open-${editingRecord ? editingRecord.id : 'new'}` : 'closed';
    if (open && key !== initializedForKey) {
      initializedForKey = key;
      initFromState();
    } else if (!open) {
      initializedForKey = '';
    }
  }

  function handleSubmit() {
    formError = '';
    const isAllowedDate =
      taskDate === today ||
      taskDate === yesterday ||
      (editingRecord !== null && taskDate === editingRecord.taskDate);

    if (!isAllowedDate) {
      formError = 'Дата должна быть сегодня или вчера.';
      return;
    }
    if (!departmentId) {
      formError = 'Выберите цех.';
      return;
    }
    if (!workFrontId) {
      formError = 'Выберите фронт работ.';
      return;
    }
    if (!scheduleWindow) {
      formError = 'Выберите время по графику.';
      return;
    }
    if (metrics.timeError) {
      formError = metrics.timeError;
      return;
    }
    if (metrics.onSchedule === 'Нет' && !scheduleDelayReason) {
      formError = 'При «Нет» в обработке по графику выберите причину невыполнения графика.';
      return;
    }

    const record: JournalRecord = {
      id: editingRecord ? editingRecord.id : nextId,
      taskDate,
      departmentId: Number(departmentId),
      workFrontId: workFrontId ? Number(workFrontId) : null,
      scheduleWindow,
      onSchedule: metrics.onSchedule,
      scheduleDelayReason: metrics.onSchedule === 'Нет' ? scheduleDelayReason : '',
      factStart,
      factEnd,
      plannedDurationMinutes: metrics.plannedDurationMinutes,
      factDurationMinutes: metrics.factDurationMinutes,
      timeSummary: metrics.timeSummary,
      processingDelayReason,
      planWagons: parsedPlan,
      factWagons: parsedFact,
      executionPercent: metrics.executionPercent,
      wagonSummary: metrics.wagonSummary,
      wagonType,
      requestDelayReason
    };

    dispatch('save', record);
  }
</script>

{#if open}
  <div class="backdrop" role="dialog" aria-modal="true" aria-label={editingRecord ? 'Редактировать запись' : 'Добавить запись'}>
    <div class="modal">
      <div class="modal-head">
        <h2>{editingRecord ? `Редактировать запись #${editingRecord.id}` : 'Добавить запись'}</h2>
        <button type="button" class="icon-btn" on:click={() => dispatch('close')}>✕</button>
      </div>

      {#if formError}
        <div class="alert">{formError}</div>
      {/if}

      <form on:submit|preventDefault={handleSubmit} class="grid">
        <label>
          Дата (сегодня / вчера)
          <select bind:value={taskDate} required>
            <option value={today}>Сегодня ({today})</option>
            <option value={yesterday}>Вчера ({yesterday})</option>
            {#if editingRecord && editingRecord.taskDate !== today && editingRecord.taskDate !== yesterday}
              <option value={editingRecord.taskDate}>{editingRecord.taskDate}</option>
            {/if}
          </select>
        </label>

        <label>
          Цех
          <select bind:value={departmentId} on:change={handleDeptChange} required>
            {#each departments as dept}
              <option value={dept.id}>{dept.name}</option>
            {/each}
          </select>
        </label>

        <label>
          Фронт (зависит от цеха)
          <select bind:value={workFrontId} on:change={handleFrontChange} required>
            {#if availableFronts.length === 0}
              <option value={null}>Нет фронтов для выбранного цеха</option>
            {:else}
              {#each availableFronts as front}
                <option value={front.id}>{front.name}</option>
              {/each}
            {/if}
          </select>
        </label>

        <label>
          Время по графику (зависит от фронта)
          <select bind:value={scheduleWindow} required>
            {#if availableWindows.length === 0}
              <option value="">Нет окон времени для фронта</option>
            {:else}
              {#each availableWindows as win}
                <option value={win}>{win}</option>
              {/each}
            {/if}
          </select>
        </label>

        <label>
          Начало обработки (дата + время)
          <input type="datetime-local" bind:value={factStart} />
        </label>

        <label>
          Конец обработки (дата + время)
          <input type="datetime-local" bind:value={factEnd} min={factStart || undefined} />
        </label>

        <div class="computed">
          <div>Плановое время: <strong>{formatMinutes(metrics.plannedDurationMinutes)}</strong></div>
          <div>Итоговое время: <strong>{formatMinutes(metrics.factDurationMinutes)}</strong></div>
          <div>Обработка по графику: <strong>{metrics.onSchedule || '—'}</strong></div>
          <div>Итог по времени: <strong>{metrics.timeSummary || '—'}</strong></div>
        </div>

        <label>
          Причины невыполнения графика
          <select bind:value={scheduleDelayReason} disabled={metrics.onSchedule !== 'Нет'}>
            <option value="">
              {metrics.onSchedule === 'Нет' ? 'Выберите причину...' : 'Доступно только при «Нет»'}
            </option>
            {#each SCHEDULE_DELAY_REASONS as reason}
              <option value={reason}>{reason}</option>
            {/each}
          </select>
        </label>

        <label>
          Причины невыполнения обработки
          <select bind:value={processingDelayReason}>
            <option value="">Не выбрано</option>
            {#each PROCESSING_DELAY_REASONS as reason}
              <option value={reason}>{reason}</option>
            {/each}
          </select>
        </label>

        <label>
          План по вагонам (целое)
          <input type="number" step="1" min="0" bind:value={planWagons} placeholder="0" />
        </label>

        <label>
          Факт по вагонам (целое)
          <input type="number" step="1" min="0" bind:value={factWagons} placeholder="0" />
        </label>

        <div class="computed">
          <div>% выполнения: <strong>{metrics.executionPercent !== null ? `${metrics.executionPercent}%` : '—'}</strong></div>
          <div>Итог по вагонам: <strong>{metrics.wagonSummary || '—'}</strong></div>
        </div>

        <label>
          Род подвижного состава
          <select bind:value={wagonType}>
            {#each WAGON_TYPES as wt}
              <option value={wt}>{wt}</option>
            {/each}
          </select>
        </label>

        <label class="span-2">
          Причины невыполнения заявки
          <select bind:value={requestDelayReason}>
            <option value="">Не выбрано</option>
            {#each REQUEST_DELAY_REASONS as reason}
              <option value={reason}>{reason}</option>
            {/each}
          </select>
        </label>

        <div class="actions span-2">
          <button type="button" on:click={() => dispatch('close')}>Отмена</button>
          <button type="submit" class="primary">
            {editingRecord ? 'Сохранить изменения' : 'Сохранить в таблицу'}
          </button>
        </div>
      </form>
    </div>
  </div>
{/if}

<style>
  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(15, 23, 42, 0.55);
    display: grid;
    place-items: center;
    padding: 1rem;
    z-index: 50;
  }
  .modal {
    background: #fff;
    color: #0f172a;
    width: min(860px, 100%);
    max-height: 90vh;
    overflow: auto;
    border-radius: 10px;
    padding: 1.25rem;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
  }
  .modal-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.85rem;
  }
  label {
    display: flex;
    flex-direction: column;
    gap: 0.35rem;
    font-size: 0.875rem;
    font-weight: 500;
  }
  input, select {
    padding: 0.5rem 0.6rem;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    font-size: 0.9rem;
  }
  .computed {
    grid-column: span 2;
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 0.65rem 0.85rem;
    font-size: 0.875rem;
  }
  .span-2 { grid-column: span 2; }
  .alert {
    background: #fef2f2;
    color: #991b1b;
    border: 1px solid #fecaca;
    padding: 0.6rem 0.8rem;
    border-radius: 6px;
    margin-bottom: 0.85rem;
    font-size: 0.875rem;
  }
  .actions {
    display: flex;
    justify-content: flex-end;
    gap: 0.6rem;
    margin-top: 0.5rem;
  }
  button {
    padding: 0.55rem 0.9rem;
    border-radius: 6px;
    border: 1px solid #cbd5e1;
    background: #fff;
    cursor: pointer;
  }
  button.primary {
    background: #0f172a;
    color: #fff;
    border-color: #0f172a;
  }
  .icon-btn { border: none; font-size: 1.1rem; }
</style>