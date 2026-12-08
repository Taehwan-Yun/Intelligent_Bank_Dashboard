"""행원 상담 지원 대시보드 (Dash).

    python dashboard/app.py                # http://127.0.0.1:8050
    python dashboard/app.py --host 0.0.0.0 # 같은 네트워크의 다른 기기에서 접속
"""
import argparse

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, State, ctx, dash_table, dcc, html
from dash.exceptions import PreventUpdate

from data_loader import load_data
from layout import CHART_COLORS, FONT, TEAL, build_layout, message

DATA = load_data()
CONTRACTS = DATA["contracts"]

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.layout = build_layout(DATA)


@app.callback(
    Output("gender", "value"), Output("family", "value"), Output("age", "value"), Output("job", "value"),
    Output("category", "value"), Output("filtered-data", "data"),
    Input("filter-btn", "n_clicks"), Input("reset-btn1", "n_clicks"),
    State("gender", "value"), State("family", "value"), State("age", "value"), State("job", "value"),
    State("category", "value"),
)
def manage_filters(filter_clicks, reset_clicks, gender, family, age, job, category):
    """검색: 고객 조건에 맞는 계약 기록의 행 번호를 저장. 초기화: 입력값을 비운다."""
    if ctx.triggered_id == "reset-btn1":
        return None, None, None, None, None, []
    if ctx.triggered_id != "filter-btn":
        raise PreventUpdate
    mask = pd.Series(True, index=CONTRACTS.index)
    if gender:
        mask &= CONTRACTS["Gender"] == gender
    if family:
        mask &= CONTRACTS["Family"] == family
    if age:
        mask &= CONTRACTS["연령대"] == f"{int(age // 10) * 10}대"
    if job:
        mask &= CONTRACTS["Job"] == job
    return gender, family, age, job, category, CONTRACTS.index[mask].tolist()


def graph(figure, height="100%"):
    return dcc.Graph(figure=figure, style={"width": "100%", "height": height, "overflow": "hidden"},
                     config={"responsive": True})


@app.callback(
    Output("chart-container-1", "children"), Output("chart-container-2", "children"),
    Input("filtered-data", "data"), Input("category", "value"), Input("reset-btn1", "n_clicks"),
)
def update_charts(rows, category, reset_clicks):
    """선택한 고객과 비슷한 고객의 상품 종류 비율(원 그래프)과, 고른 상품 종류 안의 상위 7개 상품(막대 그래프)."""
    if ctx.triggered_id is None:
        return message("고객 정보를 입력하고 상품 계약 패턴을 확인하세요"), \
            message("고객 정보와 상품 종류를 입력하고 상품 계약 패턴을 확인하세요")
    if ctx.triggered_id == "reset-btn1":
        return message("초기화되었습니다. 고객 정보를 다시 입력하세요"), \
            message("초기화되었습니다. 고객 정보와 상품 종류를 다시 입력하세요")
    if not rows:
        return message("선택한 고객 정보에 해당하는 데이터가 없습니다"), \
            message("선택한 고객 정보와 상품 종류에 해당하는 데이터가 없습니다")

    filtered = CONTRACTS.loc[rows, ["상품종류", "상품명"]]
    pie = px.pie(filtered, names="상품종류", color_discrete_sequence=CHART_COLORS)
    pie.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      title_font=dict(size=22, color=TEAL, family=FONT), font=dict(family=FONT, size=18),
                      legend=dict(font=dict(family=FONT, size=16)))

    if not category:
        return graph(pie), message("상품 종류를 선택하십시오")
    filtered = filtered[filtered["상품종류"] == category]
    if filtered.empty:
        return graph(pie), message("선택한 고객 정보와 상품 종류에 해당하는 데이터가 없습니다")

    top = filtered.groupby("상품명").size().reset_index(name="count").nlargest(7, "count")
    bar = px.bar(top, x="상품명", y="count", color="상품명", color_discrete_sequence=CHART_COLORS)
    bar.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        title_font=dict(size=22, color=TEAL, family=FONT), font=dict(family=FONT, size=16),
        xaxis=dict(title="상품", title_font=dict(size=14), tickfont=dict(size=16), showgrid=True, showticklabels=False),
        yaxis=dict(title="빈도수", title_font=dict(size=14), tickfont=dict(size=16), showgrid=True),
        legend=dict(title="상품명", title_font=dict(size=16), font=dict(size=14)),
    )
    return graph(pie), graph(bar, "95%")


@app.callback(
    Output("result-table", "children"),
    Output("keyword1", "value"), Output("keyword2", "value"), Output("keyword3", "value"),
    Input("recommend-btn", "n_clicks"), Input("reset-btn2", "n_clicks"),
    State("keyword1", "value"), State("keyword2", "value"), State("keyword3", "value"),
)
def update_table(recommend_clicks, reset_clicks, *keywords):
    """고른 키워드 중 하나라도 TF-IDF 값이 있는 상품을 표로 보여준다."""
    if ctx.triggered_id is None:
        return message("키워드를 선택하고 상품을 추천받으세요", "300px"), None, None, None
    if ctx.triggered_id == "reset-btn2":
        return message("초기화되었습니다. 키워드를 다시 선택하세요", "300px"), None, None, None

    selected = [k for k in keywords if k]
    if not selected:
        return (message("최소한 하나의 키워드를 선택해야 합니다", "300px"), *keywords)
    found = DATA["product_info"][DATA["product_keywords"][selected].sum(axis=1) > 0]
    if found.empty:
        return (html.Div("선택한 키워드에 해당하는 상품이 없습니다", style={
            "textAlign": "left", "marginBottom": "0px", "fontWeight": "bold", "fontSize": "16px",
            "color": "#6c757d"}), *keywords)

    table = dash_table.DataTable(
        columns=[{"name": c, "id": c} for c in found.columns],
        data=found.to_dict("records"),
        style_table={"maxHeight": "320px", "overflowY": "auto", "border": "1px solid #d3d3d3"},
        style_cell={"textAlign": "center", "fontFamily": FONT, "fontSize": "14px", "padding": "10px"},
        style_header={"fontWeight": "bold", "backgroundColor": TEAL, "color": "white"},
        style_data_conditional=[{"if": {"row_index": "odd"}, "backgroundColor": "#f8f9fa"}],
    )
    return (table, *keywords)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8050)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    app.run(host=args.host, port=args.port, debug=args.debug)
