#!/usr/bin/env python3
"""Анализ замера из редактора Unity (Profiler + per-frame CSV).

Запуск:
    python analyze_editor_capture.py <каталог_captures> <каталог_графиков>

На входе frames_clean.csv, записанный снимателем, который запускался через
Unity MCP: t, frame, phase, dt_ms, память, GC, счётчики ProfilerRecorder
(в наносекундах/байтах).
"""

import json
import os
import sys

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PHASE_ORDER = ["wait", "steady", "traversal", "editing"]
PHASE_TITLES = {
    "wait": "Ожидание мира",
    "steady": "Спокойный обзор",
    "traversal": "Телепорт 256 блоков",
    "editing": "Правка блоков",
}
PHASE_COLORS = {
    "wait": "#d9d9d9",
    "steady": "#9dc3e6",
    "traversal": "#ffd966",
    "editing": "#c5e0b4",
}
COUNTERS_NS = ["CPU Main Thread Frame Time", "CPU Render Thread Frame Time", "GPU Frame Time",
               "PlayerLoop", "BehaviourUpdate", "Camera.Render", "Physics.Simulate"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 11,
    "axes.labelsize": 9,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.dpi": 140,
    "savefig.bbox": "tight",
    "legend.frameon": False,
})


def align_counters(frames):
    """ProfilerRecorder отдаёт значение предыдущего кадра: сдвигаем счётчики по корреляции с dt."""
    reference = np.log1p(frames["dt_ms"].to_numpy(dtype=float))
    columns = [name for name in COUNTERS_NS if name in frames.columns]
    columns += [name for name in ("GC Allocated In Frame", "Triangles Count", "SetPass Calls Count",
                                  "Total Used Memory") if name in frames.columns]
    lags = {}
    for name in columns:
        values = frames[name].to_numpy(dtype=float)
        best_lag, best_score = 0, -2.0
        for lag in range(0, 6):
            candidate = np.roll(values, -lag)
            candidate[-lag:] = np.nan if lag else candidate[-lag:]
            mask = np.isfinite(candidate) & np.isfinite(reference)
            if mask.sum() < 10:
                continue
            a = reference[mask]
            b = candidate[mask]
            denominator = float(np.linalg.norm(a) * np.linalg.norm(b))
            if denominator <= 0:
                continue
            score = float(np.dot(a, b) / denominator)
            if score > best_score:
                best_lag, best_score = lag, score
        if best_lag:
            shifted = np.roll(values, -best_lag)
            shifted[-best_lag:] = np.nan
            frames[name] = shifted
        lags[name] = best_lag
    return lags


def load(capture_dir):
    frames = pd.read_csv(os.path.join(capture_dir, "frames_clean.csv"))
    frames = frames[frames["phase"].isin(PHASE_ORDER)].copy()
    frames["t_rel"] = frames["t"] - frames["t"].min()
    lags = align_counters(frames)

    for name in COUNTERS_NS:
        if name in frames.columns:
            frames[name + "_ms"] = frames[name].astype(float) / 1e6
    if "GC Allocated In Frame" in frames.columns:
        frames["gc_mb_frame"] = frames["GC Allocated In Frame"].astype(float) / 1e6
    if "Total Used Memory" in frames.columns:
        frames["total_mb_counter"] = frames["Total Used Memory"].astype(float) / 1e6
    frames.attrs["counter_lags"] = lags
    return frames


def percentile(series, q):
    values = series.dropna().to_numpy()
    return float(np.percentile(values, q)) if len(values) else float("nan")


def phase_stats(frames):
    stats = []
    for phase in PHASE_ORDER:
        part = frames[frames["phase"] == phase]
        if len(part) == 0:
            continue
        dt = part["dt_ms"].astype(float)
        item = {
            "phase": phase,
            "title": PHASE_TITLES[phase],
            "frames": int(len(part)),
            "wall_s": float(dt.sum() / 1000.0),
            "fps": float(len(part) / (dt.sum() / 1000.0)),
            "dt_avg": float(dt.mean()),
            "dt_p50": percentile(dt, 50),
            "dt_p95": percentile(dt, 95),
            "dt_p99": percentile(dt, 99),
            "dt_max": float(dt.max()),
            "over_16_7_pct": float(100.0 * (dt > 16.7).mean()),
            "gc_mb": float(part["gc_mb_frame"].sum()) if "gc_mb_frame" in part else 0.0,
            "columns": int(part["columns"].diff().clip(lower=0).sum()) if len(part) > 1 else 0,
            "triangles_median": float(part["Triangles Count"].median()) if "Triangles Count" in part else 0,
            "triangles_max": float(part["Triangles Count"].max()) if "Triangles Count" in part else 0,
            "setpass_median": float(part["SetPass Calls Count"].median()) if "SetPass Calls Count" in part else 0,
        }
        for key, column in (("cpu_main", "CPU Main Thread Frame Time_ms"),
                            ("cpu_render", "CPU Render Thread Frame Time_ms"),
                            ("gpu", "GPU Frame Time_ms"),
                            ("player", "PlayerLoop_ms"),
                            ("behaviour", "BehaviourUpdate_ms"),
                            ("physics", "Physics.Simulate_ms")):
            if column in part.columns:
                item[key + "_avg"] = float(part[column].mean())
                item[key + "_p95"] = percentile(part[column], 95)
        if item["columns"] > 0:
            item["gc_per_column"] = item["gc_mb"] / item["columns"]
        stats.append(item)
    return stats


def shade(ax, frames):
    for phase in PHASE_ORDER:
        part = frames[frames["phase"] == phase]
        if len(part) == 0:
            continue
        ax.axvspan(part["t_rel"].min(), part["t_rel"].max(), color=PHASE_COLORS[phase], alpha=0.35, linewidth=0)


def plot_timeline(frames, out_dir):
    fig, (ax_top, ax_bottom) = plt.subplots(2, 1, figsize=(9.6, 5.2), sharex=True,
                                            gridspec_kw={"height_ratios": [1.5, 1.0]})
    ax_top.plot(frames["t_rel"], frames["dt_ms"], color="#1f4e79", linewidth=0.8, label="Время кадра, мс")
    ax_top.set_yscale("log")
    ax_top.axhline(16.7, color="#548235", linestyle="--", linewidth=0.9, label="16.7 мс (60 FPS)")
    ax_top.axhline(33.3, color="#bf9000", linestyle=":", linewidth=0.9, label="33.3 мс (30 FPS)")
    ax_top.set_ylabel("Время кадра, мс (log)")
    ax_top.set_title("Профиль кадров в редакторе Unity: покой → телепорт → правка блоков")
    ax_top.legend(loc="upper left", ncol=3)
    shade(ax_top, frames)

    if "PlayerLoop_ms" in frames.columns:
        ax_bottom.plot(frames["t_rel"], frames["PlayerLoop_ms"], color="#c00000", linewidth=0.8, label="PlayerLoop, мс")
    if "GPU Frame Time_ms" in frames.columns:
        ax_bottom.plot(frames["t_rel"], frames["GPU Frame Time_ms"], color="#7030a0", linewidth=0.8, label="GPU, мс")
    ax_bottom.set_ylabel("мс")
    ax_bottom.set_xlabel("Время замера, с")
    ax_bottom.legend(loc="upper left", ncol=3)
    shade(ax_bottom, frames)
    fig.savefig(os.path.join(out_dir, "01_timeline.png"))
    plt.close(fig)


def plot_phases(stats, out_dir):
    titles = [item["title"] for item in stats]
    x = np.arange(len(stats))
    width = 0.26
    fig, ax = plt.subplots(figsize=(8.6, 3.7))
    ax.bar(x - width, [item["dt_avg"] for item in stats], width, color="#8faadc", label="Среднее")
    ax.bar(x, [item["dt_p95"] for item in stats], width, color="#1f4e79", label="p95")
    ax.bar(x + width, [item["dt_max"] for item in stats], width, color="#c00000", label="Максимум")
    for index, item in enumerate(stats):
        ax.text(index - width, item["dt_avg"] + 2, "{0:.1f}".format(item["dt_avg"]), ha="center", fontsize=7)
        ax.text(index, item["dt_p95"] + 2, "{0:.0f}".format(item["dt_p95"]), ha="center", fontsize=7)
        ax.text(index + width, item["dt_max"] + 2, "{0:.0f}".format(item["dt_max"]), ha="center", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(titles)
    ax.set_ylabel("мс (log)")
    ax.set_yscale("log")
    ax.set_title("Время кадра по этапам сценария")
    ax.legend()
    fig.savefig(os.path.join(out_dir, "02_phases.png"))
    plt.close(fig)


def plot_gc(frames, out_dir):
    fig, (ax_gc, ax_mem) = plt.subplots(2, 1, figsize=(9.6, 4.8), sharex=True)
    ax_gc.plot(frames["t_rel"], frames["gc_mb_frame"], color="#7030a0", linewidth=0.8)
    ax_gc.set_ylabel("GC-аллокации, МБ/кадр")
    ax_gc.set_title("GC-аллокации и память")
    shade(ax_gc, frames)

    if "mono_mb" in frames.columns:
        ax_mem.plot(frames["t_rel"], frames["mono_mb"], color="#c00000", linewidth=0.9, label="Управляемая куча, МБ")
    # Полная память редактора (единицы ГБ) в график не берётся: это фон редактора, а не игры.
    ax_mem.set_ylabel("МБ")
    ax_mem.set_xlabel("Время замера, с")
    ax_mem.legend(loc="upper left")
    shade(ax_mem, frames)
    fig.savefig(os.path.join(out_dir, "03_memory.png"))
    plt.close(fig)


def plot_rendering(frames, out_dir):
    if "Triangles Count" not in frames.columns:
        return
    fig, (ax_tri, ax_pass) = plt.subplots(2, 1, figsize=(9.6, 4.4), sharex=True)
    tri = frames["Triangles Count"].astype(float).rolling(31, min_periods=1, center=True).median() / 1000.0
    passes = frames["SetPass Calls Count"].astype(float).rolling(31, min_periods=1, center=True).median()
    ax_tri.plot(frames["t_rel"], tri, color="#ed7d31", linewidth=1.0)
    ax_tri.set_ylabel("Треугольники, тыс.")
    ax_tri.set_title("Нагрузка на рендер (модуль Rendering, медиана по 31 кадру)")
    shade(ax_tri, frames)
    ax_pass.plot(frames["t_rel"], passes, color="#1f4e79", linewidth=1.0)
    ax_pass.set_ylabel("SetPass calls")
    ax_pass.set_xlabel("Время замера, с")
    shade(ax_pass, frames)
    fig.savefig(os.path.join(out_dir, "04_rendering.png"))
    plt.close(fig)


def plot_editing(frames, out_dir):
    part = frames[frames["phase"] == "editing"]
    if len(part) == 0:
        return
    fig, ax = plt.subplots(figsize=(9.6, 2.9))
    ax.plot(part["t_rel"], part["dt_ms"], color="#548235", linewidth=1.0, marker="o", markersize=2)
    ax.set_ylabel("Время кадра, мс")
    ax.set_xlabel("Время замера, с")
    ax.set_title("Правка блоков: кадры с пересборкой меша и коллайдера")
    ax.set_ylim(0, max(90, part["dt_ms"].max() * 1.1))
    fig.savefig(os.path.join(out_dir, "05_editing.png"))
    plt.close(fig)


def main():
    capture_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    frames = load(capture_dir)
    stats = phase_stats(frames)

    result = {"stages": stats, "spikes": []}
    spikes = frames.nlargest(10, "dt_ms")[["t_rel", "phase", "dt_ms", "PlayerLoop_ms", "GPU Frame Time_ms", "gc_mb_frame"]]
    for _, row in spikes.iterrows():
        result["spikes"].append({
            "t": round(float(row["t_rel"]), 2),
            "phase": row["phase"],
            "dt_ms": round(float(row["dt_ms"]), 1),
            "player_ms": round(float(row["PlayerLoop_ms"]), 1) if pd.notna(row["PlayerLoop_ms"]) else None,
            "gpu_ms": round(float(row["GPU Frame Time_ms"]), 1) if pd.notna(row["GPU Frame Time_ms"]) else None,
            "gc_mb": round(float(row["gc_mb_frame"]), 2),
        })

    with open(os.path.join(out_dir, "stats.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)

    rows = []
    for item in stats:
        rows.append({
            "Этап": item["title"],
            "Кадров": item["frames"],
            "Длительность, с": round(item["wall_s"], 2),
            "FPS": round(item["fps"], 1),
            "avg, мс": round(item["dt_avg"], 2),
            "p50, мс": round(item["dt_p50"], 2),
            "p95, мс": round(item["dt_p95"], 2),
            "max, мс": round(item["dt_max"], 1),
            "> 16.7 мс, %": round(item["over_16_7_pct"], 1),
            "Колонок": item["columns"],
            "GC, МБ": round(item["gc_mb"], 1),
            "GC/колонку, МБ": round(item.get("gc_per_column", 0), 2),
            "CPU main avg, мс": round(item.get("cpu_main_avg", 0), 2),
            "CPU main p95, мс": round(item.get("cpu_main_p95", 0), 2),
            "GPU avg, мс": round(item.get("gpu_avg", 0), 2),
            "PlayerLoop p95, мс": round(item.get("player_p95", 0), 2),
            "Треугольники (медиана)": int(item["triangles_median"]),
            "SetPass (медиана)": int(item["setpass_median"]),
        })
    pd.DataFrame(rows).to_csv(os.path.join(out_dir, "stages.csv"), index=False, encoding="utf-8-sig")

    plot_timeline(frames, out_dir)
    plot_phases(stats, out_dir)
    plot_gc(frames, out_dir)
    plot_rendering(frames, out_dir)
    plot_editing(frames, out_dir)

    for item in stats:
        print("{0:22s} frames={1:4d} wall={2:5.2f}s fps={3:6.1f} avg={4:7.2f} p95={5:7.2f} max={6:8.1f} GC={7:6.1f}MB cols={8}".format(
            item["title"], item["frames"], item["wall_s"], item["fps"], item["dt_avg"], item["dt_p95"], item["dt_max"], item["gc_mb"], item["columns"]))
    print("Готово:", out_dir)


if __name__ == "__main__":
    main()
