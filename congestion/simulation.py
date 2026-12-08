"""은행 창구 대기열 시뮬레이션 (SimPy).

영업시간(9:00~16:00) 동안 고객 도착 간격은 와이블 분포, 창구 응대 시간은 감마 분포로 뽑는다.
시뮬레이션 시간 단위는 분이고, 0분이 9:00이다.
"""
import random
from datetime import datetime, timedelta

import pandas as pd
import simpy

OPEN_MINUTES = 7 * 60  # 9:00 ~ 16:00
NUM_TELLERS = 5

# 시간대(분) -> 도착 간격 와이블 분포 (shape, scale). 최소 간격 2분
ARRIVAL_PARAMS = {
    (0, 120): (4.0, 5.158),    # 9:00 ~ 11:00
    (120, 300): (5.0, 5.062),  # 11:00 ~ 14:00
    (300, 420): (5.0, 5.062),  # 14:00 ~ 16:00
}
MIN_ARRIVAL_GAP = 2

# 시간대(분) -> 응대 시간 감마 분포 (shape, scale). 최소 7분, 평균 약 27분
SERVICE_PARAMS = {
    (0, 120): (6.0, 4.5),
    (120, 300): (6.0, 4.5),
    (300, 420): (6.0, 4.5),
}
MIN_SERVICE_TIME = 7


def _params_at(table, minute):
    return next(p for (start, end), p in table.items() if start <= minute < end)


def simulate_day(day_start, rng, first_id=1):
    """하루 시뮬레이션. 고객별 도착 시점 대기열 상태와 응대 기록을 돌려준다(마감까지 응대 못 받은 고객은 응대 기록 없음)."""
    env = simpy.Environment()
    tellers = simpy.Resource(env, capacity=NUM_TELLERS)
    queue_rows, service_rows = [], []

    def customer(cid):
        arrival = env.now
        arrival_date = day_start + timedelta(minutes=arrival)
        queue_rows.append({
            "ID": cid, "Arrival Date": arrival_date, "Arrival Time": arrival,
            "Queue Length": len(tellers.queue), "In Service": tellers.count,
        })
        with tellers.request() as request:
            yield request
            start = env.now
            shape, scale = _params_at(SERVICE_PARAMS, start)
            duration = max(rng.gammavariate(shape, scale), MIN_SERVICE_TIME)
            yield env.timeout(duration)
            service_rows.append({
                "ID": cid, "Arrival Date": arrival_date, "Arrival Time": arrival,
                "Start Date": day_start + timedelta(minutes=start),
                "Finish Date": day_start + timedelta(minutes=start + duration),
                "Waiting Duration": start - arrival, "Service Duration": duration,
            })

    def arrivals():
        cid = first_id
        while True:
            shape, scale = _params_at(ARRIVAL_PARAMS, env.now)
            gap = max(rng.weibullvariate(scale, shape), MIN_ARRIVAL_GAP)
            if env.now + gap >= OPEN_MINUTES:
                break
            yield env.timeout(gap)
            env.process(customer(cid))
            cid += 1

    env.process(arrivals())
    env.run(until=OPEN_MINUTES)
    return queue_rows, service_rows


def simulate(start_date, days, rng):
    """start_date(YYYY-MM-DD)부터 days일 동안 시뮬레이션. 고객 ID는 기간 안에서 1부터 이어진다."""
    day = datetime.strptime(start_date, "%Y-%m-%d").replace(hour=9)
    queue_rows, service_rows = [], []
    for _ in range(days):
        q, s = simulate_day(day, rng, first_id=len(queue_rows) + 1)
        queue_rows += q
        service_rows += s
        day += timedelta(days=1)
    return pd.DataFrame(queue_rows), pd.DataFrame(service_rows)


def make_train_test(seed=0):
    """학습용 2024년 11월(30일), 시험용 12월(31일) 데이터를 차례로 만든다."""
    rng = random.Random(seed)
    train = simulate("2024-11-01", 30, rng)
    test = simulate("2024-12-01", 31, rng)
    return train, test
