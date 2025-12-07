# ---------------- Лабораторна робота 8, ч.1 ----------------
# І рівень складності, варіант 1
#
# 1) Динаміка прибутку за рік + прогноз на 6 місяців
# 2) Динаміка кількості продажів за рік + прогноз на 6 місяців
# 3) Динаміка продажів (обороту) по місяцях (таблиця + діаграма)
# 4) Динаміка прибутку по місяцях (таблиця + діаграма)
# 5) Динаміка продажів та прибутку за регіонами (таблиця + діаграма)

import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ------------ Шляхи та папки ---------------
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "Pr_1.xls"      # тут лежить твій вхідний файл
PLOTS_DIR = BASE_DIR / "plots"
PLOTS_DIR.mkdir(exist_ok=True)

RESULTS_XLSX = BASE_DIR / "results_lab8_var1.xlsx"


def save_plot(filename: str):
    """Зберегти поточний графік у папку plots і закрити його."""
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / filename, dpi=200)
    plt.close()


def main():
    # ---------- 0. Зчитування даних ----------
    dateparse = lambda x: pd.to_datetime(x, dayfirst=True)
    df = pd.read_excel(
        DATA_FILE,
        parse_dates=["Дата"],
        date_parser=dateparse
    )

    # на всяк випадок відсортуємо за датою
    df = df.sort_values("Дата").reset_index(drop=True)

    # ---------- 1. Розрахунок базових показників ----------
    # Оборот (продаж) = кількість * ціна реалізації
    df["Sale"] = df["КільКість реалізацій"] * df["Ціна реализації"]
    # Прибуток = кількість * (ціна - собівартість)
    df["Profit"] = df["КільКість реалізацій"] * (
        df["Ціна реализації"] - df["Собівартість одиниці"]
    )

    # список місяців у правильному порядку
    months_order = [
        "Січень", "Лютий", "Березень", "Квітень",
        "Травень", "Червень", "Липень", "Серпень",
        "Вересень", "Жовтень", "Листопад", "Грудень"
    ]

    # агрегування по місяцях
    grouped_month = (
        df.groupby("Місяц")[["КільКість реалізацій", "Sale", "Profit"]]
        .sum()
        .reindex(months_order)
    )

    # агрегування по регіонах
    grouped_region = (
        df.groupby("Регіон")[["Sale", "Profit"]]
        .sum()
        .sort_values("Sale", ascending=False)
    )

    # ------------------------------------------------------------------
    # 1. Динаміка прибутку за рік + прогноз на 6 місяців
    # ------------------------------------------------------------------
    # беремо сумарний прибуток по місяцях
    profit_by_month = grouped_month["Profit"].values
    t = np.arange(1, len(profit_by_month) + 1)

    # лінійний тренд МНК: Profit ~ a + b * t
    coeffs_profit = np.polyfit(t, profit_by_month, deg=1)
    trend_profit = np.polyval(coeffs_profit, t)

    # прогноз на 6 місяців
    t_future = np.arange(len(profit_by_month) + 1,
                         len(profit_by_month) + 6 + 1)
    profit_future = np.polyval(coeffs_profit, t_future)

    # графік: факт + тренд + прогноз
    plt.figure(figsize=(10, 5))
    plt.plot(t, profit_by_month, "o-", label="Фактичний прибуток")
    plt.plot(t, trend_profit, "--", label="Тренд (МНК)")
    plt.plot(t_future, profit_future, "o--", label="Прогноз (6 міс.)")
    plt.xticks(t, months_order, rotation=45)
    plt.xlabel("Місяць")
    plt.ylabel("Прибуток")
    plt.title("Динаміка прибутку за рік та прогноз на 6 місяців")
    plt.legend()
    save_plot("profit_year_and_forecast.png")

    # ------------------------------------------------------------------
    # 2. Динаміка кількості продажів за рік + прогноз на 6 місяців
    # ------------------------------------------------------------------
    qty_by_month = grouped_month["КільКість реалізацій"].values
    t = np.arange(1, len(qty_by_month) + 1)

    coeffs_qty = np.polyfit(t, qty_by_month, deg=1)
    trend_qty = np.polyval(coeffs_qty, t)

    t_future_qty = np.arange(len(qty_by_month) + 1,
                             len(qty_by_month) + 6 + 1)
    qty_future = np.polyval(coeffs_qty, t_future_qty)

    plt.figure(figsize=(10, 5))
    plt.plot(t, qty_by_month, "o-", label="Кількість продажів (факт)")
    plt.plot(t, trend_qty, "--", label="Тренд (МНК)")
    plt.plot(t_future_qty, qty_future, "o--", label="Прогноз (6 міс.)")
    plt.xticks(t, months_order, rotation=45)
    plt.xlabel("Місяць")
    plt.ylabel("Кількість продажів")
    plt.title("Динаміка кількості продажів та прогноз на 6 місяців")
    plt.legend()
    save_plot("qty_year_and_forecast.png")

    # ------------------------------------------------------------------
    # 3. Динаміка продажів (обороту) по місяцях (таблиця + діаграма)
    # ------------------------------------------------------------------
    sales_by_month = grouped_month["Sale"]

    plt.figure(figsize=(10, 5))
    sales_by_month.plot(kind="bar")
    plt.xlabel("Місяць")
    plt.ylabel("Оборот (Sale)")
    plt.title("Продаж (оборот) по місяцях")
    save_plot("sales_by_month.png")

    # ------------------------------------------------------------------
    # 4. Динаміка прибутку по місяцях (таблиця + діаграма)
    # ------------------------------------------------------------------
    plt.figure(figsize=(10, 5))
    grouped_month["Profit"].plot(kind="bar", color="green")
    plt.xlabel("Місяць")
    plt.ylabel("Прибуток")
    plt.title("Прибуток по місяцях")
    save_plot("profit_by_month.png")

    # ------------------------------------------------------------------
    # 5. Динаміка продажів та прибутку за регіонами
    # ------------------------------------------------------------------
    plt.figure(figsize=(10, 5))
    grouped_region["Sale"].plot(kind="bar")
    plt.xlabel("Регіон")
    plt.ylabel("Продаж (оборот)")
    plt.title("Продаж за регіонами")
    save_plot("sales_by_region.png")

    plt.figure(figsize=(10, 5))
    grouped_region["Profit"].plot(kind="bar", color="orange")
    plt.xlabel("Регіон")
    plt.ylabel("Прибуток")
    plt.title("Прибуток за регіонами")
    save_plot("profit_by_region.png")

    # ------------------------------------------------------------------
    # Збереження таблиць у Excel (для вставки в звіт)
    # ------------------------------------------------------------------
    with pd.ExcelWriter(RESULTS_XLSX, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Raw_with_indicators", index=False)
        grouped_month.to_excel(writer, sheet_name="By_month")
        grouped_region.to_excel(writer, sheet_name="By_region")

        # окремо таблиця прогнозів
        forecast_table = pd.DataFrame({
            "Місяць": list(months_order) + [f"М{m}" for m in range(13, 19)],
            "Прибуток_факт": list(profit_by_month) + [np.nan]*6,
            "Прибуток_прогноз": list(trend_profit) + list(profit_future),
            "Кількість_факт": list(qty_by_month) + [np.nan]*6,
            "Кількість_прогноз": list(trend_qty) + list(qty_future),
        })
        forecast_table.to_excel(writer, sheet_name="Forecast_6_months", index=False)

    print(" ЛР8 (1 рівень, варіант 1) виконано.")
    print(f"Таблиці збережено у файлі: {RESULTS_XLSX}")
    print(f"Графіки збережено у папці: {PLOTS_DIR}")


if __name__ == "__main__":
    main()
