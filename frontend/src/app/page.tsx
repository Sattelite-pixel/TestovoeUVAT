"use client";

import { useCallback, useEffect, useState } from "react";
import {
  CalculationSummary,
  DistributeResult,
  TreeNode,
  distribute,
  getCalculation,
  getDates,
  getExportUrl,
  getSseUrl,
  getTree,
  listCalculations,
  saveCalculation,
} from "@/lib/api";
import { collectSelectedIds, getSessionId } from "@/lib/utils";
import SppTree from "@/components/SppTree";
import CalculationsList from "@/components/CalculationsList";

export default function HomePage() {
  const [sessionId, setSessionId] = useState("");
  const [dates, setDates] = useState<string[]>([]);
  const [selectedDate, setSelectedDate] = useState("");
  const [tree, setTree] = useState<TreeNode[]>([]);
  const [checked, setChecked] = useState<Set<number>>(new Set());
  const [amount, setAmount] = useState("100000");
  const [redisId, setRedisId] = useState<string | null>(null);
  const [calculations, setCalculations] = useState<CalculationSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saveLabel, setSaveLabel] = useState("");
  const [distributionMode, setDistributionMode] = useState<"leaves" | "recursive">("leaves");

  const refreshCalculations = useCallback(async (sid: string) => {
    const list = await listCalculations(sid);
    setCalculations(list);
  }, []);

  const loadTree = useCallback(async (date: string) => {
    const nodes = await getTree(date);
    setTree(nodes);
    setChecked(new Set());
    setRedisId(null);
  }, []);

  useEffect(() => {
    const sid = getSessionId();
    setSessionId(sid);

    async function init() {
      try {
        const availableDates = await getDates();
        setDates(availableDates);
        const initial = availableDates[0] || "";
        setSelectedDate(initial);
        if (initial) await loadTree(initial);
        await refreshCalculations(sid);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Ошибка загрузки");
      } finally {
        setLoading(false);
      }
    }
    init();
  }, [loadTree, refreshCalculations]);

  useEffect(() => {
    if (!sessionId) return;

    const source = new EventSource(getSseUrl(sessionId));
    source.addEventListener("calculation_saved", () => {
      refreshCalculations(sessionId);
    });
    source.onerror = () => {
      /* reconnect handled by browser */
    };
    return () => source.close();
  }, [sessionId, refreshCalculations]);

  const handleDateChange = async (date: string) => {
    setSelectedDate(date);
    setError(null);
    try {
      await loadTree(date);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка загрузки дерева");
    }
  };

  const handleToggle = (id: number) => {
    setChecked((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const handleDistribute = async () => {
    const selectedIds = collectSelectedIds(tree, checked);
    if (selectedIds.length === 0) {
      setError("Выберите хотя бы один элемент СПП");
      return;
    }
    const total = parseFloat(amount);
    if (isNaN(total) || total <= 0) {
      setError("Введите корректную сумму");
      return;
    }

    setBusy(true);
    setError(null);
    try {
      const result: DistributeResult = await distribute(
        selectedIds,
        total,
        selectedDate,
        distributionMode
      );
      setTree(result.tree);
      setRedisId(result.redis_id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка распределения");
    } finally {
      setBusy(false);
    }
  };

  const handleSave = async () => {
    if (!redisId) {
      setError("Сначала выполните распределение");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await saveCalculation(redisId, sessionId, saveLabel || undefined);
      setSaveLabel("");
      setRedisId(null);
      await refreshCalculations(sessionId);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка сохранения");
    } finally {
      setBusy(false);
    }
  };

  const handleLoadCalc = async (id: string) => {
    setBusy(true);
    setError(null);
    try {
      const calc = await getCalculation(id);
      setSelectedDate(calc.spp_as_of_date);
      setTree(calc.snapshot);
      setChecked(new Set(calc.selected_spp_ids));
      setAmount(String(calc.total_amount));
      setDistributionMode(calc.distribution_mode || "leaves");
      setRedisId(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка загрузки расчёта");
    } finally {
      setBusy(false);
    }
  };

  const handleExport = (id: string) => {
    window.open(getExportUrl(id), "_blank");
  };

  if (loading) {
    return (
      <div className="container">
        <p className="loading">Загрузка приложения...</p>
      </div>
    );
  }

  return (
    <div className="container">
      <header className="header">
        <h1>Управление СПП</h1>
        <p className="subtitle">
          Иерархический справочник · каскадное распределение · real-time синхронизация
        </p>
      </header>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="layout">
        <section className="panel panel-main">
          <div className="toolbar">
            <label className="field">
              <span>Дата среза</span>
              <select
                value={selectedDate}
                onChange={(e) => handleDateChange(e.target.value)}
              >
                {dates.map((d) => (
                  <option key={d} value={d}>
                    {new Date(d).toLocaleDateString("ru-RU")}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="tree-container">
            <SppTree nodes={tree} checked={checked} onToggle={handleToggle} />
          </div>

          <div className="distribution-panel">
            <h2>Распределение суммы</h2>

            <div className="mode-switcher">
              <span className="mode-switcher-label">Метод распределения:</span>
              <div className="mode-switcher-buttons">
                <button
                  type="button"
                  className={`btn btn-mode ${distributionMode === "leaves" ? "active" : ""}`}
                  onClick={() => setDistributionMode("leaves")}
                  disabled={busy}
                >
                  По листьям
                </button>
                <button
                  type="button"
                  className={`btn btn-mode ${distributionMode === "recursive" ? "active" : ""}`}
                  onClick={() => setDistributionMode("recursive")}
                  disabled={busy}
                >
                  По уровням
                </button>
              </div>
              <p className="mode-hint muted">
                {distributionMode === "leaves"
                  ? "Доля ветки делится поровну между всеми активными листьями поддерева."
                  : "Доля ветки делится между прямыми потомками на каждом уровне рекурсивно до листьев."}
              </p>
            </div>

            <div className="distribution-form">
              <label className="field">
                <span>Сумма (₽)</span>
                <input
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                />
              </label>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleDistribute}
                disabled={busy}
              >
                {busy ? "..." : "Выполнить"}
              </button>
            </div>

            {redisId && (
              <div className="save-panel">
                <label className="field">
                  <span>Название варианта</span>
                  <input
                    type="text"
                    placeholder="Необязательно"
                    value={saveLabel}
                    onChange={(e) => setSaveLabel(e.target.value)}
                  />
                </label>
                <button
                  type="button"
                  className="btn btn-success"
                  onClick={handleSave}
                  disabled={busy}
                >
                  Сохранить в БД
                </button>
              </div>
            )}
          </div>
        </section>

        <aside className="panel panel-side">
          <h2>Сохранённые расчёты</h2>
          <p className="muted small">Сессия: {sessionId.slice(0, 8)}…</p>
          <CalculationsList
            calculations={calculations}
            onLoad={handleLoadCalc}
            onExport={handleExport}
            loading={loading}
          />
        </aside>
      </div>
    </div>
  );
}
