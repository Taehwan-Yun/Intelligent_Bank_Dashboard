"""뉴스 키워드 워드클라우드 이미지(assets/*_wc.png) 만들기. 대시보드 실행에는 필요 없다.

뉴스 CSV(본문 열 '내용')는 저장소에 없다. konlpy는 Java가 필요하다.
    python dashboard/wordcloud_news.py 금융_news.csv dashboard/assets/finance_wc.png --font malgun.ttf
"""
import argparse
import re

import matplotlib.pyplot as plt
import pandas as pd
from konlpy.tag import Okt
from wordcloud import WordCloud

STOPWORDS = set("""
그리고 그래서 이것 저것 것 하지만 그 의 가 를 에 와 과 에서 으로 이다 수 등 있다 것으로 0 통해 있는 위해 지난 기자 및 이 말했다
밝혔다 위한 1 이후 올해 대한 3분기 등을 최대 연 금융 따르면 이번 관계자는 중 전 했다 같은 대비 다양한 따라 말 국내 3 함께 한
이상 있도록 이날 관련 시 경우 서비스를 주요 있다는 지난달 원 고객 은행 최근 더 나온다 총 높은 후 금리를 가장 이어 지난해 설명했다
내년 김보형 다른 따른 4 상품을 것은 약 때문이다 또 특히 두 9월 아니라 2 기간 만에 대해 때 평균 할 올 예정이다 모두 가운데 하는
5대 이에 큰 것이다 등의 전체 일부 이를 고 위 로 제공 며 달 개 율 점 날 명 사진 등이 등으로 은 다만 직접 등에 만큼 새로운 10월
앞 기능 시작 지원 관계자 기존 전망 예정 규모 사용 또한 대표 운영 기반 회사 행사 때문 라며 출시 설명 데 진행 평가 분야 세계 제품
기술 활용 발표 기준 개발 적용 대상 수준 상황 현재 업계 한국 시장 포함 브랜드 예상 산업 강조 중심 지역 내 일본 판매 뒤 참여 일
상품 업체 우리 곳 추가 이용 사업 기업 현지 시간 게 비롯 정도 확대 시스템 국가 과정 향후 전략 소비자 공개 주 성과 경제 추진 해외
문제 도 방식 계획 정책 자체 가능성 도입 지적 다음 우려 유지 영향 건 해당 실제 서비스 관리 발생 영업 당국 성장 수익 정보 한편 적극
실적 데이터 구매 각각 선 처음 사람 마련 활동 제 보고 앞서 모든 결과 바 핵심 최초 고려 경영 안 매장 이유 지금 생각
""".split()) | {"한경닷컴 뉴스룸"}

EMAIL = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
URL = re.compile(r"http[s]?://\S+")


def extract_nouns(text, okt):
    """줄바꿈·이메일·링크를 지우고 명사만 뽑아 불용어를 뺀다."""
    text = URL.sub("", EMAIL.sub("", str(text).replace("\n", "")))
    return " ".join(w for w in okt.nouns(text) if w not in STOPWORDS)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", help="뉴스 CSV (본문 열 '내용')")
    parser.add_argument("out", help="저장할 이미지 경로")
    parser.add_argument("--font", default="malgun.ttf", help="한글 폰트 파일")
    args = parser.parse_args()

    news = pd.read_csv(args.csv, index_col=0)
    okt = Okt()
    text = " ".join(extract_nouns(t, okt) for t in news["내용"])
    wc = WordCloud(font_path=args.font, background_color="white", width=800, height=600, max_words=50).generate(text)

    plt.figure(figsize=(15, 10))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.savefig(args.out, dpi=300, bbox_inches="tight")


if __name__ == "__main__":
    main()
