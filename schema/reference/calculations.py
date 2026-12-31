"""計算規則的參考實作。

Android 用 Kotlin 重寫時，要用 cases.json 的同一組案例核對結果。
依據：docs/sasd/contest_prep_data_spec.md 第 6 節。
"""
from math import ceil

HOURS_POINTS = [(3, 0), (4, 20), (5, 40), (6, 70), (7, 90), (7.5, 100),
                (8.5, 100), (9, 90), (10, 75), (11, 60), (12, 45)]


def hours_points(hours):
    if hours <= 3:
        return 0.0
    if hours >= 12:
        return 45.0
    for (x0, y0), (x1, y1) in zip(HOURS_POINTS, HOURS_POINTS[1:]):
        if x0 <= hours <= x1:
            return y0 + (y1 - y0) * (hours - x0) / (x1 - x0)


def efficiency_points(sleep_hours, in_bed_hours):
    if in_bed_hours <= 0:
        raise ValueError("起床時間必須晚於上床時間")
    pct = sleep_hours / in_bed_hours * 100
    if pct > 100:
        raise ValueError("睡眠時數大於在床時間，請修正")
    return pct if pct >= 70 else max(0.0, 70 - 2 * (70 - pct))


def sleep_score(watch=None, self_rating=None, hours=None, in_bed_hours=None):
    """回傳 (1–5 分, 來源)；資料不足時回傳 (None, None)。"""
    if watch is not None:
        return 1 + watch / 25, "watch"
    if self_rating is None or hours is None:
        return None, None
    h, s = hours_points(hours), (self_rating - 1) * 25
    if in_bed_hours is not None:
        points = (h * 25 + efficiency_points(hours, in_bed_hours) * 25 + s * 30) / 80
        return 1 + points / 25, "self_full"
    return 1 + (h * 25 + s * 30) / 55 / 25, "self_basic"


def recovery_score(sleep, stress, self_recovery):
    if None in (sleep, stress, self_recovery):
        return None
    return (sleep + (6 - stress) + self_recovery) / 3


def legacy_stress(old):
    """舊的 1–10 分轉成 1–5 分，原始值另存 legacy_stress_10。"""
    return ceil(old / 2)


def e1rm(weight_kg, reps, rir=0):
    return weight_kg * (1 + (reps + rir) / 30)


def weight_change_pct(this_week_avg, last_week_avg):
    return (this_week_avg - last_week_avg) / last_week_avg * 100
