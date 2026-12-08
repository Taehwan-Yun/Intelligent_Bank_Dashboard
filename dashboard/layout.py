"""대시보드 화면 구성과 공통 스타일."""
import dash_bootstrap_components as dbc
from dash import dcc, html

TEAL = "#008485"
GRAY = "#757575"
FONT = "Segoe UI"
PANEL = {"border": "1px solid #d3d3d3", "borderRadius": "10px", "padding": "20px", "backgroundColor": "#ffffff"}
BOLD_LABEL = {"fontWeight": "bold", "marginBottom": "10px"}
INPUT = {"width": "100%", "height": "40px", "marginBottom": "20px", "fontSize": "14px",
         "border": "1px solid #CBCBCB", "borderRadius": "8px"}
CHART_COLORS = ["#004D40", "#00796B", "#009688", "#4DB6AC", "#80CBC4"]


def title(text, **style):
    return html.H5(text, style={"textAlign": "left", "fontWeight": "bold", "fontSize": "20px", "color": TEAL, **style})


def message(text, line_height="400px"):
    """차트·표 자리에 띄우는 안내 문구."""
    return html.Div(text, style={"textAlign": "center", "lineHeight": line_height, "color": "#6c757d",
                                 "fontFamily": FONT, "backgroundColor": "rgba(0,0,0,0)"})


def button_pair(search_id, reset_id, margin_top):
    def button(text, bid, color, cls, margin_right):
        return html.Button(text, id=bid, className=f"btn {cls}", style={
            "width": "46%", "marginRight": margin_right, "fontWeight": "bold",
            "border": f"3px solid {color}", "backgroundColor": color})
    return html.Div([button("검색", search_id, TEAL, "btn-primary", "30px"),
                     button("초기화", reset_id, GRAY, "btn-secondary", "0px")], style={"marginTop": margin_top})


def metric_card(label, value, icon):
    return html.Div(html.Div([
        html.Img(src=f"/assets/{icon}", style={"width": "70px", "height": "70px", "marginRight": "15px"}),
        html.Div([
            html.Div(label, style={"fontWeight": "bold", "fontSize": "16px", "color": "#797979", "textAlign": "right"}),
            html.Div(value, style={"fontSize": "24px", "fontWeight": "bold", "color": "#212529", "textAlign": "right"}),
        ], style={"flex": "1"}),
    ], style={"display": "flex", "alignItems": "center", "border": "3px solid #17a2b8", "borderRadius": "15px",
              "padding": "10px 20px", "backgroundColor": "#ffffff", "boxShadow": "0px 4px 6px rgba(0, 0, 0, 0.1)"}),
        style={"width": "300px", "margin": "10px"})


def chart_panel(text, container_id, container_height, title_margin="0px"):
    return dbc.Row(html.Div([
        title(text, marginBottom=title_margin),
        html.Div(id=container_id, style={"width": "100%", "height": container_height, "padding": "0",
                                         "backgroundColor": "rgba(0,0,0,0)"}),
    ], style={**PANEL, "marginBottom": "20px", "height": "450px"}))


def image_panel(text, src, title_margin, img_style):
    return dbc.Row(html.Div([
        title(text, marginBottom=title_margin),
        html.Img(src=src, style={"borderRadius": "10px", "margin": "0 auto", "display": "block", **img_style}),
    ], style={**PANEL, "height": "450px"}))


def wordcloud_panel(text, src):
    return dbc.Col(html.Div([
        title(text, textAlign="center", marginBottom="15px", fontSize="24px", padding="10px 0"),
        html.Img(src=src, style={"width": "90%", "height": "500px", "borderRadius": "10px", "margin": "0 auto",
                                 "display": "block"}),
    ], style={**PANEL, "height": "600px"}))


def options(values):
    return [{"label": v, "value": v} for v in values]


def customer_filter(data):
    contracts = data["contracts"]
    radio = {"inline": True, "style": {"marginBottom": "20px", "fontSize": "14px"}, "labelStyle": {"fontSize": "14px"}}
    return html.Div([
        html.H5("고객 상품 계약 패턴 검색", style={"marginBottom": "20px", "fontWeight": "bold", "color": TEAL}),
        html.Label("이름", style=BOLD_LABEL),
        dcc.Input(type="text", style=INPUT),
        html.Label("성별", style=BOLD_LABEL),
        dbc.RadioItems(id="gender", options=options(contracts["Gender"].unique()), **radio),
        html.Label("결혼", style=BOLD_LABEL),
        dbc.RadioItems(id="family", options=options(data["families"]), **radio),
        html.Label("연령", style=BOLD_LABEL),
        dcc.Input(id="age", type="number", style=INPUT),
        html.Label("직업", style=BOLD_LABEL),
        dcc.Dropdown(id="job", options=options(contracts["Job"].unique()), placeholder="직업을 선택하시오",
                     style={"marginBottom": "20px", "fontSize": "14px", "borderRadius": "8px"}),
        html.Label("상품 종류", style=BOLD_LABEL),
        dcc.RadioItems(id="category", options=options(contracts["상품종류"].unique()), inline=False,
                       style={"marginBottom": "50px", "fontSize": "14px"},
                       labelStyle={"fontSize": "14px", "marginBottom": "15px"}),
        button_pair("filter-btn", "reset-btn1", "20px"),
    ], style={**PANEL, "height": "921px"})


def keyword_search(keywords):
    label = {"fontSize": "16px", "fontWeight": "bold", "color": "#212529", "marginBottom": "10px"}
    dropdowns = []
    for i in (1, 2, 3):
        dropdowns += [html.Label(f"키워드 {i}", style=label),
                      dcc.Dropdown(id=f"keyword{i}", options=options(keywords), placeholder="키워드를 선택하세요.",
                                   style={"marginBottom": "20px", "fontSize": "14px"})]
    return html.Div([title("키워드 기반 상품 검색", marginBottom="20px"), html.Div(dropdowns),
                     button_pair("recommend-btn", "reset-btn2", "10px")], style={**PANEL, "height": "400px"})


def build_layout(data):
    m = data["metrics"]
    cards = [
        ("누적 상품 계약 건수", f"{m['contracts']:,} 건", "money-deposit.png"),
        ("이번 달 상품 계약 건수", f"{m['contracts_month']:,} 건", "deposit.png"),
        ("이번 달 방문 고객수", f"{m['visitors_month']:,} 명", "customers.png"),
        ("오늘 방문 고객수", f"{m['visitors_today']:,} 명", "customer.png"),
        ("고객 평균 대기 시간", f"{m['mean_waiting']:.2f} 분", "waiting.png"),
        ("고객 평균 응대 시간", f"{m['mean_service']:.2f} 분", "counseling.png"),
    ]
    return html.Div(style={"fontFamily": FONT, "backgroundColor": "#f8f9fa", "padding": "20px", "width": "2100px",
                           "height": "2300px", "margin": "0 auto", "overflow": "hidden"}, children=[
        dcc.Store(id="filtered-data"),  # 고객 조건으로 거른 계약 기록의 행 번호

        # 제목
        html.Div([
            html.H1("Bank Dashboard", style={"textAlign": "left", "fontWeight": "bold", "color": TEAL,
                                             "marginBottom": "10px"}),
            html.Div(f"Date: {m['date']}", style={"textAlign": "right", "fontWeight": "bold", "color": TEAL,
                                                  "fontSize": "20px"}),
        ], style={"display": "flex", "justifyContent": "space-between", "alignItems": "center",
                  "marginBottom": "20px"}),

        # 상단 지표
        dbc.Row([dbc.Col(html.Div(metric_card(*card), style={"marginTop": "20px"})) for card in cards],
                style={"marginBottom": "30px"}),

        # 고객 상품 계약 패턴
        dbc.Row([
            dbc.Col(customer_filter(data), style={"marginRight": "13px"}, width=3),
            dbc.Col([
                chart_panel("상품 종류의 비율", "chart-container-1", "430px"),
                image_panel("고객 포트폴리오 비교", "/assets/portfolio1.png", "30px", {"width": "80%", "height": "80%"}),
            ], style={"marginRight": "20px"}, width=3),
            dbc.Col([
                chart_panel("상품 종류에 따른 상품 계약 빈도수", "chart-container-2", "450px"),
                image_panel("고객 설정 목표 달성율", "/assets/portfolio2.png", "20px", {"width": "75%", "height": "90%"}),
            ], style={"marginRight": "15px", "flexBasis": "33.33%"}),
        ], style={"marginBottom": "30px"}),

        # 키워드 기반 상품 검색
        dbc.Row([
            dbc.Col(keyword_search(data["keywords"]), width=3),
            dbc.Col(html.Div([
                title("상품 검색 결과", marginBottom="15px"),
                html.Div(id="result-table", style={"padding": "0 0 0 0", "backgroundColor": "rgba(0,0,0,0)"}),
            ], style={**PANEL, "height": "400px"}), width=9),
        ], style={"marginBottom": "30px"}),

        # 뉴스 키워드 워드클라우드
        dbc.Row([
            wordcloud_panel("금융 뉴스 키워드", "/assets/finance_wc.png"),
            wordcloud_panel("경제 뉴스 키워드", "/assets/economy_wc.png"),
            wordcloud_panel("산업 뉴스 키워드", "/assets/industry_wc.png"),
        ], style={"marginBottom": "30px"}),
    ])
