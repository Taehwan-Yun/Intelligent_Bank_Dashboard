"""혼잡도 예측 실행: 시뮬레이션 데이터 생성 -> 모델 평가 -> (선택) 특정 시각 예측.

    python congestion/run.py
    python congestion/run.py --time "2024-12-16 15:00"
"""
import argparse
from pathlib import Path

from model import make_features, parse_time, predict_at, rmse, rolling_rmse, train
from simulation import make_train_test


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=0, help="시뮬레이션 seed")
    parser.add_argument("--time", type=parse_time, help='예측할 시각 "YYYY-MM-DD HH:MM" (2024년 12월 영업시간)')
    parser.add_argument("--save_dir", type=Path, help="시뮬레이션 데이터를 CSV로 저장할 폴더")
    args = parser.parse_args()
    if args.time and not (args.time.year == 2024 and args.time.month == 12 and 9 <= args.time.hour < 16):
        parser.error("--time은 2024년 12월 9:00~16:00 사이 시각이어야 합니다.")

    (queue_train, service_train), (queue_test, service_test) = make_train_test(args.seed)
    if args.save_dir:
        args.save_dir.mkdir(parents=True, exist_ok=True)
        for name, df in [("queue_train", queue_train), ("service_train", service_train),
                         ("queue_test", queue_test), ("service_test", service_test)]:
            df.to_csv(args.save_dir / f"{name}.csv", index=False)

    train_data = make_features(queue_train, service_train)
    test_data = make_features(queue_test, service_test)
    print(f"고객 수: 11월 {len(queue_train)}명(응대 {len(service_train)}명), 12월 {len(queue_test)}명(응대 {len(service_test)}명)")

    models = train(train_data)
    results = {"11월 롤링(7일 학습 -> 다음 날)": rolling_rmse(train_data), "12월 시험(11월 전체 학습)": rmse(models, test_data)}
    print(f"\n{'RMSE':<28}{'대기 인원(명)':>12}{'대기 시간(분)':>12}")
    for name, r in results.items():
        print(f"{name:<28}{r['customers']:>12.3f}{r['time']:>12.3f}")

    if args.time:
        pred = predict_at(models, queue_test, args.time)
        print(f"\n{args.time:%Y-%m-%d %H:%M} 예상 대기 인원 {pred['customers']:.0f}명, 예상 대기 시간 {pred['time']:.1f}분")


if __name__ == "__main__":
    main()
