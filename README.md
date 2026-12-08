# Intelligent Bank Dashboard

하나은행 성수동 지점 업무 지원 시스템(DigitalHana): 창구 혼잡도 예측 모델과 행원 상담 지원 대시보드.

```
congestion/   창구 대기열 시뮬레이션(SimPy)과 대기 인원·대기 시간 예측(랜덤 포레스트)
dashboard/    행원 상담 지원 대시보드(Dash), assets/ 이미지
data/         대시보드 데이터(상품 계약 기록, 상품 정보, 우대금리, 키워드 TF-IDF, 대기열 시뮬레이션)
```

## 실행

```bash
pip install -r requirements.txt

python congestion/run.py --time "2024-12-16 15:00"   # 11월 학습, 12월 평가, 해당 시각 예측
python dashboard/app.py                              # http://127.0.0.1:8050
```
