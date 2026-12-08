"""대시보드 데이터 불러오기·전처리."""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# 상품명에 이 글자가 들어가면 그 상품 종류. 위에서부터 차례로 적용해 아래 규칙이 위 규칙을 덮어쓴다. 해당 없음은 수시입출금
CATEGORY_RULES = {
    "예금": ["예금", "보증서담보대출"],
    "적금": ["적금"],
    "연금": ["연금", "퇴직"],
    "특수목적": [  # 특수목적 통장, 한정 대상 판매 상품
        "취업", "대전", "희망저축", "미래행복통장", "장병", "청년", "주택청약", "함께하는 사랑 통장",
        "영하나플러스 통장", "Easy-One Pack(이지원 팩) 통장", "건설하나로 통장", "하도급협력대금 통장",
        "행복나눔 통장", "하나 행복지킴이 통장", "하나 희망지킴이 통장",
    ],
    "기타": ["표지어음", "양도성예금증서", "당좌예금"],
    "사업자": ["사업자 주거래 우대통장", "하나 부가가치세 매입자 납부전용계좌"],
    "수시입출금": ["주거래하나 통장", "하나 플러스 통장", "급여하나 통장", "빅팟(BIG POT) 통장", "증권저축계좌"],
}


def label_category(names):
    category = pd.Series("수시입출금", index=names.index)
    for label, keywords in CATEGORY_RULES.items():
        mask = pd.concat([names.str.contains(k, regex=False, na=False) for k in keywords], axis=1).any(axis=1)
        category[mask] = label
    return category


def load_data():
    """대시보드에 필요한 표와 값을 dict로 돌려준다."""
    queue = pd.read_csv(DATA_DIR / "Bank_Simulation_Queue.csv", index_col=0, parse_dates=["Arrival Date"])
    service = pd.read_csv(DATA_DIR / "Bank_Simulation_Service.csv", index_col=0)
    contract = pd.read_excel(DATA_DIR / "Contract_Deposit.xlsx", index_col=0, parse_dates=["Contract_Date"])
    bank = pd.read_excel(DATA_DIR / "Bank_Deposit.xlsx", index_col=0)
    prime = pd.read_excel(DATA_DIR / "Prime_Rate.xlsx", index_col=0)
    tfidf = pd.read_csv(DATA_DIR / "Bank_TFIDF.csv", index_col=0)

    # 상품 코드: 상품코드 + 상품일련번호
    bank["Deposit_Code"] = bank["상품코드"].astype(str) + bank["상품일련번호"].astype(str)

    # 고객 계약 기록 + 상품명, 연령대, 상품 종류
    contracts = contract.merge(bank[["Deposit_Code", "상품명"]], on="Deposit_Code", how="left")
    contracts["연령대"] = (contracts["Age"] // 10 * 10).astype(str) + "대"
    contracts["상품종류"] = label_category(contracts["상품명"])

    # 키워드 검색용 상품 표: 우대금리 + 키워드 TF-IDF + 상품 정보
    keywords = [c for c in tfidf.columns if c not in ("상품명", "상품코드", "Deposit_Code")]
    products = (
        prime[["상품명", "Deposit_Code", "은행명", "최대우대금리"]]
        .merge(tfidf.drop(columns=["상품명", "상품코드"]), on="Deposit_Code")
        .merge(bank.drop(columns=["상품코드", "은행명", "상품명", "상품일련번호", "상품그룹코드"]), on="Deposit_Code")
        .rename(columns={"Deposit_Code": "상품코드"})
    )
    product_keywords = products[keywords]
    product_info = products.drop(columns=keywords).astype(object)
    product_info = product_info.where(product_info.notna(), "-")

    # 상단 지표: 계약은 계약 기록의 마지막 날, 방문은 시뮬레이션 기록의 마지막 날 기준
    last_contract = contract["Contract_Date"].max()
    last_visit = queue["Arrival Date"].max()
    visit_month = queue["Arrival Date"].dt.to_period("M") == last_visit.to_period("M")
    metrics = {
        "date": f"{last_contract:%Y-%m-%d}",
        "contracts": len(contract),
        "contracts_month": int((contract["Contract_Date"].dt.to_period("M") == last_contract.to_period("M")).sum()),
        "visitors_month": int(visit_month.sum()),
        "visitors_today": int((queue["Arrival Date"].dt.date == last_visit.date()).sum()),
        "mean_waiting": service["Waiting Duration"].mean(),
        "mean_service": service["Service Duration"].mean(),
    }

    return {
        "contracts": contracts,
        "product_info": product_info,
        "product_keywords": product_keywords,
        "keywords": keywords,
        "metrics": metrics,
        "families": [f for f in contract["Family"].unique() if f != "미확인"],
    }
