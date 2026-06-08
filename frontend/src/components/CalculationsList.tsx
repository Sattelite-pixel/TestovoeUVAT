"use client";

import { CalculationSummary } from "@/lib/api";
import { formatAmount, formatDateTime } from "@/lib/utils";

interface Props {
  calculations: CalculationSummary[];
  onLoad: (id: string) => void;
  onExport: (id: string) => void;
  loading?: boolean;
}

export default function CalculationsList({
  calculations,
  onLoad,
  onExport,
  loading,
}: Props) {
  if (loading) {
    return <p className="muted">Загрузка...</p>;
  }

  if (calculations.length === 0) {
    return <p className="muted">Нет сохранённых расчётов</p>;
  }

  return (
    <ul className="calc-list">
      {calculations.map((calc) => (
        <li key={calc.id} className="calc-item">
          <div className="calc-info">
            <strong>{calc.label || `Расчёт ${calc.id.slice(0, 8)}`}</strong>
            <span className="muted">
              {formatDateTime(calc.created_at)} · {formatAmount(calc.total_amount)} ₽
              {calc.distribution_mode === "recursive" ? " · по уровням" : " · по листьям"}
            </span>
          </div>
          <div className="calc-actions">
            <button type="button" className="btn btn-sm" onClick={() => onLoad(calc.id)}>
              Загрузить
            </button>
            <button
              type="button"
              className="btn btn-sm btn-outline"
              onClick={() => onExport(calc.id)}
            >
              Скачать Excel
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
}
