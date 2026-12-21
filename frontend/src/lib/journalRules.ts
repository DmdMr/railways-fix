export interface DepartmentOption {
  id: number;
  name: string;
}

export interface WorkFrontOption {
  id: number;
  departmentId: number;
  name: string;
  scheduleWindows: string[]; // зависимый список окон времени по графику
}

export interface JournalRecord {
  id: number;
  taskDate: string; // YYYY-MM-DD (сегодня или вчера)
  departmentId: number;
  workFrontId: number | null;
  scheduleWindow: string; // "HH:MM-HH:MM"
  onSchedule: 'Да' | 'Нет' | '';
  scheduleDelayReason: string;
  factStart: string; // YYYY-MM-DDTHH:mm
  factEnd: string; // YYYY-MM-DDTHH:mm
  plannedDurationMinutes: number | null;
  factDurationMinutes: number | null;
  timeSummary: string;
  processingDelayReason: string;
  planWagons: number | null;
  factWagons: number | null;
  executionPercent: number | null;
  wagonSummary: 'Выполнено' | 'Не выполнено' | '';
  wagonType: string;
  requestDelayReason: string;
}

export const INITIAL_DEPARTMENTS: DepartmentOption[] = [
  { id: 1, name: 'ЦПШБ' },
  { id: 2, name: 'ЦРМ' },
  { id: 3, name: 'ЛПЦ-1' }
];

export const INITIAL_WORK_FRONTS: WorkFrontOption[] = [
  {
    id: 10,
    departmentId: 1,
    name: 'Балкоотделка (пути №3,5)',
    scheduleWindows: ['04:30-06:00', '16:30-18:00']
  },
  {
    id: 11,
    departmentId: 1,
    name: 'Участок правки (путь №1)',
    scheduleWindows: ['07:00-08:30', '19:00-20:30']
  },
  {
    id: 20,
    departmentId: 2,
    name: 'Погрузочный фронт №2',
    scheduleWindows: ['09:00-11:00', '21:00-23:00']
  },
  {
    id: 30,
    departmentId: 3,
    name: 'Отгрузка рулонов (пути №6,7)',
    scheduleWindows: ['12:00-14:00', '00:00-02:00']
  }
];

export const WAGON_TYPES = ['ЦС', 'ПВ', 'КР', 'ФТ', 'ГВ'];

export const SCHEDULE_DELAY_REASONS = [
  'Отвлечение локомотива (по указанию начальника смены)',
  'Занятие путей маневровым составом',
  'Ожидание подачи вагонов'
];

export const PROCESSING_DELAY_REASONS = [
  'Отсутствие ответственного по транспорту',
  'Неисправность погрузочного оборудования',
  'Оформление перевозочных документов'
];

export const REQUEST_DELAY_REASONS = [
  'Путь не соответствует требованиям безопасности движения (по вине ДТиЛ)',
  'Отмена заявки инициатором',
  'Ограничение по приёму на станции назначения'
];

export function getAllowedDates(): { today: string; yesterday: string } {
  const now = new Date();
  const toIso = (d: Date) => {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
  };
  const yesterday = new Date(now);
  yesterday.setDate(now.getDate() - 1);
  return { today: toIso(now), yesterday: toIso(yesterday) };
}

export function parseWindowMinutes(windowStr: string): {
  startMinutes: number | null;
  endMinutes: number | null;
  durationMinutes: number | null;
} {
  const match = windowStr.trim().match(/^(\d{2}):(\d{2})\s*-\s*(\d{2}):(\d{2})$/);
  if (!match) return { startMinutes: null, endMinutes: null, durationMinutes: null };

  const startMinutes = Number(match[1]) * 60 + Number(match[2]);
  let endMinutes = Number(match[3]) * 60 + Number(match[4]);
  if (endMinutes < startMinutes) endMinutes += 24 * 60;

  return {
    startMinutes,
    endMinutes,
    durationMinutes: endMinutes - startMinutes
  };
}

export function formatMinutes(mins: number | null): string {
  if (mins === null || Number.isNaN(mins)) return '—';
  const sign = mins < 0 ? '-' : '';
  const abs = Math.abs(Math.round(mins));
  const h = String(Math.floor(abs / 60)).padStart(2, '0');
  const m = String(abs % 60).padStart(2, '0');
  return `${sign}${h}:${m}`;
}

function minutesOfDay(dtStr: string): number | null {
  if (!dtStr) return null;
  const d = new Date(dtStr);
  if (Number.isNaN(d.getTime())) return null;
  return d.getHours() * 60 + d.getMinutes();
}

export function computeJournalMetrics(input: {
  scheduleWindow: string;
  factStart: string;
  factEnd: string;
  planWagons: number | null;
  factWagons: number | null;
}) {
  const { startMinutes, durationMinutes: plannedDurationMinutes } = parseWindowMinutes(
    input.scheduleWindow
  );

  let factDurationMinutes: number | null = null;
  let timeError = '';

  const startMs = input.factStart ? new Date(input.factStart).getTime() : NaN;
  const endMs = input.factEnd ? new Date(input.factEnd).getTime() : NaN;

  if (input.factStart && input.factEnd && !Number.isNaN(startMs) && !Number.isNaN(endMs)) {
    if (endMs < startMs) {
      timeError = 'Конец обработки не может быть раньше начала обработки.';
    } else {
      factDurationMinutes = Math.round((endMs - startMs) / 60000);
    }
  }

  let onSchedule: 'Да' | 'Нет' | '' = '';
  const fStartMin = minutesOfDay(input.factStart);
  const fEndMin = minutesOfDay(input.factEnd);
  if (
    startMinutes !== null &&
    plannedDurationMinutes !== null &&
    fStartMin !== null &&
    fEndMin !== null &&
    !timeError
  ) {
    const tolerance = 30;
    const okStart = fStartMin >= startMinutes - tolerance;
    const okEnd = fEndMin <= startMinutes + plannedDurationMinutes + tolerance;
    onSchedule = okStart && okEnd ? 'Да' : 'Нет';
  }

  let timeSummary = '';
  if (timeError) {
    timeSummary = 'Ошибка';
  } else if (plannedDurationMinutes !== null && factDurationMinutes !== null) {
    const diff = factDurationMinutes - plannedDurationMinutes;
    if (Math.abs(diff) <= 30) timeSummary = 'В норме';
    else if (diff > 0) timeSummary = `Превышение (+${formatMinutes(diff)})`;
    else timeSummary = `Раньше (${formatMinutes(diff)})`;
  }

  let wagonSummary: 'Выполнено' | 'Не выполнено' | '' = '';
  let executionPercent: number | null = null;

  if (input.planWagons !== null && input.factWagons !== null) {
    wagonSummary = input.factWagons >= input.planWagons ? 'Выполнено' : 'Не выполнено';
    executionPercent =
      input.planWagons > 0
        ? Number(((input.factWagons / input.planWagons) * 100).toFixed(1))
        : null;
  }

  return {
    plannedDurationMinutes,
    factDurationMinutes,
    onSchedule,
    timeSummary,
    executionPercent,
    wagonSummary,
    timeError
  };
}