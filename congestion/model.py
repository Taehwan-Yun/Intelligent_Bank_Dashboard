"""혼잡도 예측 모델: 방문 시각의 대기 인원과 대기 시간을 랜덤 포레스트로 예측한다.

입력은 그 시각 이전에 알 수 있는 정보만 쓴다: 도착 시각(분), 직전 도착 고객이 본 대기 인원·응대 중 창구 수,
직전 도착 뒤 지난 시간. (원래 노트북은 예측 대상인 대기 인원을 입력에도 넣어 성능이 부풀려졌다.)
"""
from datetime import datetime, timedelta

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import root_mean_squared_error

FEATURES = ["Minute", "Prev Queue", "Prev In Service", "Gap"]
TARGETS = {"customers": "Queue Length", "time": "Waiting Duration"}


def make_features(queue_df, service_df):
    """고객 한 명당 한 행. 대기 시간이 있어야 하므로 응대받은 고객만 남긴다."""
    df = queue_df.sort_values("Arrival Date").copy()
    by_day = df.groupby(df["Arrival Date"].dt.date)
    df["Minute"] = df["Arrival Time"]
    df["Prev Queue"] = by_day["Queue Length"].shift(fill_value=0)
    df["Prev In Service"] = by_day["In Service"].shift(fill_value=0)
    df["Gap"] = df["Minute"] - by_day["Arrival Time"].shift(fill_value=0)
    return df.merge(service_df[["ID", "Waiting Duration"]], on="ID")


def train(data, seed=42):
    models = {}
    for key, target in TARGETS.items():
        models[key] = RandomForestRegressor(n_estimators=100, random_state=seed, n_jobs=-1)
        models[key].fit(data[FEATURES], data[target])
    return models


def rmse(models, data):
    return {key: root_mean_squared_error(data[target], models[key].predict(data[FEATURES]))
            for key, target in TARGETS.items()}


def rolling_rmse(data, window_days=7):
    """window_days일로 학습하고 다음 하루를 예측하는 것을 하루씩 밀며 반복한 RMSE."""
    dates = data["Arrival Date"].dt.date
    days = sorted(dates.unique())
    preds = {key: [] for key in TARGETS}
    actual = {key: [] for key in TARGETS}
    for i in range(window_days, len(days)):
        train_part = data[(dates >= days[i - window_days]) & (dates < days[i])]
        test_part = data[dates == days[i]]
        models = train(train_part)
        for key, target in TARGETS.items():
            preds[key].extend(models[key].predict(test_part[FEATURES]))
            actual[key].extend(test_part[target])
    return {key: root_mean_squared_error(actual[key], preds[key]) for key in TARGETS}


def predict_at(models, queue_df, target):
    """target 시각(datetime) 직전까지 그날 도착한 고객 기록으로 그 시각의 대기 인원·대기 시간을 예측한다."""
    day_start = target.replace(hour=9, minute=0, second=0, microsecond=0)
    minute = (target - day_start) / timedelta(minutes=1)
    if not 0 <= minute < 7 * 60:
        raise ValueError("영업시간(9:00~16:00) 안의 시각을 입력하세요.")
    before = queue_df[(queue_df["Arrival Date"] >= day_start) & (queue_df["Arrival Date"] < target)]
    if before.empty:
        prev_queue, prev_in_service, prev_minute = 0, 0, 0
    else:
        last = before.loc[before["Arrival Date"].idxmax()]
        prev_queue, prev_in_service, prev_minute = last["Queue Length"], last["In Service"], last["Arrival Time"]
    x = pd.DataFrame([[minute, prev_queue, prev_in_service, minute - prev_minute]], columns=FEATURES)
    return {key: float(models[key].predict(x)[0]) for key in TARGETS}


def parse_time(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M")
