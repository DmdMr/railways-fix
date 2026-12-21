<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import type { DepartmentOption, WorkFrontOption } from '#lib/journalRules';

  export let open = false;
  export let departments: DepartmentOption[] = [];
  export let workFronts: WorkFrontOption[] = [];

  const dispatch = createEventDispatcher<{
    close: void;
    updateRefs: { departments: DepartmentOption[]; workFronts: WorkFrontOption[] };
  }>();

  let isAuthenticated = false;
  let login = '';
  let password = '';
  let authError = '';

  let newDeptName = '';

  let selectedDeptForFront = 0;
  let newFrontName = '';

  let selectedDeptForWin = 0;
  let selectedFrontForWin = 0;
  let winStart = '08:00';
  let winEnd = '10:00';
  let adminMsg = '';

  $: if (open) {
    if (!selectedDeptForFront && departments.length) selectedDeptForFront = departments[0].id;
    if (!selectedDeptForWin && departments.length) selectedDeptForWin = departments[0].id;
  }

  $: frontsForWinDept = workFronts.filter((f) => f.departmentId === Number(selectedDeptForWin));

  $: if (
    frontsForWinDept.length &&
    !frontsForWinDept.some((f) => f.id === Number(selectedFrontForWin))
  ) {
    selectedFrontForWin = frontsForWinDept[0].id;
  } else if (!frontsForWinDept.length) {
    selectedFrontForWin = 0;
  }

  function handleLogin() {
    if (login.trim() === 'admin' && password === 'admin') {
      isAuthenticated = true;
      authError = '';
    } else {
      authError = 'Неверный логин или пароль (используйте admin / admin).';
    }
  }

  function emitUpdate(nextDepts: DepartmentOption[], nextFronts: WorkFrontOption[], msg: string) {
    adminMsg = msg;
    dispatch('updateRefs', { departments: nextDepts, workFronts: nextFronts });
  }

  function addDepartment() {
    const name = newDeptName.trim();
    if (!name) return;
    if (departments.some((d) => d.name.toLowerCase() === name.toLowerCase())) {
      adminMsg = 'Такой цех уже существует.';
      return;
    }
    const nextId = departments.length ? Math.max(...departments.map((d) => d.id)) + 1 : 1;
    const nextDepts = [...departments, { id: nextId, name }];
    newDeptName = '';
    selectedDeptForFront = nextId;
    selectedDeptForWin = nextId;
    emitUpdate(nextDepts, workFronts, `Цех «${name}» добавлен.`);
  }

  function removeDepartment(id: number) {
    const nextDepts = departments.filter((d) => d.id !== id);
    const nextFronts = workFronts.filter((f) => f.departmentId !== id);
    emitUpdate(nextDepts, nextFronts, 'Цех и связанные фронты удалены.');
  }

  function addFront() {
    const name = newFrontName.trim();
    const deptId = Number(selectedDeptForFront);
    if (!name || !deptId) return;
    const nextId = workFronts.length ? Math.max(...workFronts.map((f) => f.id)) + 1 : 10;
    const nextFronts = [
      ...workFronts,
      { id: nextId, departmentId: deptId, name, scheduleWindows: [] }
    ];
    newFrontName = '';
    selectedDeptForWin = deptId;
    selectedFrontForWin = nextId;
    emitUpdate(departments, nextFronts, `Фронт «${name}» добавлен.`);
  }

  function removeFront(id: number) {
    const nextFronts = workFronts.filter((f) => f.id !== id);
    emitUpdate(departments, nextFronts, 'Фронт удалён.');
  }

  function addWindow() {
    const frontId = Number(selectedFrontForWin);
    if (!frontId || !winStart || !winEnd) return;
    const formatted = `${winStart}-${winEnd}`;
    const nextFronts = workFronts.map((f) => {
      if (f.id !== frontId) return f;
      if (f.scheduleWindows.includes(formatted)) return f;
      return { ...f, scheduleWindows: [...f.scheduleWindows, formatted] };
    });
    emitUpdate(departments, nextFronts, `Окно ${formatted} добавлено к фронту.`);
  }

  function removeWindow(frontId: number, win: string) {
    const nextFronts = workFronts.map((f) =>
      f.id === frontId ? { ...f, scheduleWindows: f.scheduleWindows.filter((w) => w !== win) } : f
    );
    emitUpdate(departments, nextFronts, `Окно ${win} удалено.`);
  }
</script>

{#if open}
  <div class="backdrop" role="dialog" aria-modal="true" aria-label="Админ-панель справочников">
    <div class="modal">
      <div class="modal-head">
        <h2>Админ-панель справочников</h2>
        <button type="button" class="icon-btn" on:click={() => dispatch('close')}>✕</button>
      </div>

      {#if !isAuthenticated}
        <form class="login-box" on:submit|preventDefault={handleLogin}>
          <p class="hint">Введите учётные данные администратора для настройки цехов, фронтов и графиков.</p>
          {#if authError}
            <div class="alert">{authError}</div>
          {/if}
          <label>
            Логин
            <input type="text" bind:value={login} placeholder="admin" required />
          </label>
          <label>
            Пароль
            <input type="password" bind:value={password} placeholder="admin" required />
          </label>
          <div class="actions">
            <button type="button" on:click={() => dispatch('close')}>Закрыть</button>
            <button type="submit" class="primary">Войти</button>
          </div>
        </form>
      {:else}
        {#if adminMsg}
          <div class="info">{adminMsg}</div>
        {/if}

        <div class="sections">
          <!-- 1. Цеха -->
          <section class="card">
            <h3>1. Цеха</h3>
            <div class="row">
              <input type="text" bind:value={newDeptName} placeholder="Название цеха (напр. ЭСПЦ)" />
              <button type="button" class="primary" on:click={addDepartment}>Добавить</button>
            </div>
            <div class="chips">
              {#each departments as dept}
                <span class="chip">
                  {dept.name}
                  <button type="button" title="Удалить цех" on:click={() => removeDepartment(dept.id)}>×</button>
                </span>
              {/each}
            </div>
          </section>

          <!-- 2. Фронты (зависят от цеха) -->
          <section class="card">
            <h3>2. Фронты работ (привязка к цеху)</h3>
            <div class="row">
              <select bind:value={selectedDeptForFront}>
                {#each departments as dept}
                  <option value={dept.id}>{dept.name}</option>
                {/each}
              </select>
              <input type="text" bind:value={newFrontName} placeholder="Название фронта (пути...)" />
              <button type="button" class="primary" on:click={addFront}>Добавить</button>
            </div>
            <div class="chips">
              {#each workFronts.filter((f) => f.departmentId === Number(selectedDeptForFront)) as front}
                <span class="chip">
                  {front.name}
                  <button type="button" title="Удалить фронт" on:click={() => removeFront(front.id)}>×</button>
                </span>
              {/each}
            </div>
          </section>

          <!-- 3. Время по графику (зависит от фронта) -->
          <section class="card">
            <h3>3. Время по графику (привязка к фронту)</h3>
            <div class="row">
              <select bind:value={selectedDeptForWin}>
                {#each departments as dept}
                  <option value={dept.id}>{dept.name}</option>
                {/each}
              </select>
              <select bind:value={selectedFrontForWin}>
                {#if frontsForWinDept.length === 0}
                  <option value={0}>Сначала добавьте фронт</option>
                {:else}
                  {#each frontsForWinDept as front}
                    <option value={front.id}>{front.name}</option>
                  {/each}
                {/if}
              </select>
              <input type="time" bind:value={winStart} />
              <span>—</span>
              <input type="time" bind:value={winEnd} />
              <button type="button" class="primary" on:click={addWindow} disabled={!selectedFrontForWin}>
                Добавить окно
              </button>
            </div>

            {#if selectedFrontForWin}
              {@const currentFront = workFronts.find((f) => f.id === Number(selectedFrontForWin))}
              <div class="chips">
                {#each currentFront?.scheduleWindows ?? [] as win}
                  <span class="chip">
                    {win}
                    <button
                      type="button"
                      title="Удалить окно"
                      on:click={() => removeWindow(Number(selectedFrontForWin), win)}
                    >
                      ×
                    </button>
                  </span>
                {/each}
              </div>
            {/if}
          </section>
        </div>

        <div class="actions">
          <button type="button" on:click={() => (isAuthenticated = false)}>Выйти из админки</button>
          <button type="button" class="primary" on:click={() => dispatch('close')}>Готово</button>
        </div>
      {/if}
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
    z-index: 60;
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
  .login-box {
    display: flex;
    flex-direction: column;
    gap: 0.85rem;
    max-width: 380px;
  }
  .hint { margin: 0; color: #475569; font-size: 0.9rem; }
  .sections { display: flex; flex-direction: column; gap: 1rem; }
  .card {
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 0.85rem;
    background: #f8fafc;
  }
  .card h3 { margin: 0 0 0.65rem; font-size: 0.95rem; }
  .row { display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; }
  label { display: flex; flex-direction: column; gap: 0.3rem; font-size: 0.875rem; font-weight: 500; }
  input, select {
    padding: 0.45rem 0.6rem;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    font-size: 0.875rem;
    background: #fff;
  }
  .chips { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.65rem; }
  .chip {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 999px;
    padding: 0.2rem 0.6rem;
    font-size: 0.82rem;
  }
  .chip button {
    border: none;
    background: none;
    padding: 0;
    cursor: pointer;
    font-weight: 700;
    color: #64748b;
  }
  .alert {
    background: #fef2f2;
    color: #991b1b;
    border: 1px solid #fecaca;
    padding: 0.55rem 0.75rem;
    border-radius: 6px;
    font-size: 0.85rem;
  }
  .info {
    background: #eff6ff;
    color: #1e40af;
    border: 1px solid #bfdbfe;
    padding: 0.55rem 0.75rem;
    border-radius: 6px;
    font-size: 0.85rem;
    margin-bottom: 0.85rem;
  }
  .actions { display: flex; justify-content: flex-end; gap: 0.6rem; margin-top: 1rem; }
  button {
    padding: 0.5rem 0.85rem;
    border-radius: 6px;
    border: 1px solid #cbd5e1;
    background: #fff;
    cursor: pointer;
  }
  button.primary { background: #0f172a; color: #fff; border-color: #0f172a; }
  .icon-btn { border: none; font-size: 1.1rem; }
</style>