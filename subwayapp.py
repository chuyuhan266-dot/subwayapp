
import requests
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from datetime import date,timedelta
from html import escape

인증키 =st.secrets['seoulkey']

plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False

st.set_page_config(
    page_title='서울지하철 승하차 분석',
    layout='wide',
    initial_sidebar_state='expanded'
)
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)
with st.sidebar:
    if st.button('📖 프로젝트 설명서 보기'):
        st.session_state['show_readme'] = not st.session_state.get(
            'show_readme', False
        )

    st.divider()

    st.header('📅 조회 조건 설정')

    사용일자 = st.date_input(
        '사용일자 선택',
        value=date.today() - timedelta(days=7),
        max_value=date.today()
    ).strftime('%Y%m%d')

    st.info(
        '원하는 날짜를 선택하면 서울시 공공데이터 API에서 '
        '해당 날짜의 지하철 승하차 데이터를 조회합니다.'
    )
st.markdown(
    "<h1 style='text-align: center;'>서울지하철 승하차 분석</h1>",
    unsafe_allow_html=True
)

if st.session_state.get('show_readme', False):
    readme_url = (
        'https://raw.githubusercontent.com/'
        'chuyuhan266-dot/subwayapp/main/README.md'
    )

    try:
        readme_response = requests.get(readme_url, timeout=10)
        readme_response.raise_for_status()
        readme_response.encoding = 'utf-8'
        st.markdown(readme_response.text)

    except requests.exceptions.RequestException:
        st.error('프로젝트 설명서를 불러올 수 없습니다.')

st.divider()

if not 인증키:
    st.error('.env 파일에서 인증키를 찾을 수 없습니다.')
    st.stop()

try:
    url = f'http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{사용일자}'

    response = requests.get(url, timeout=30)
    response.raise_for_status()
    
    result = response.json()

    if 'CardSubwayStatsNew' not in result:
        st.error('API 오류 또는 해당 날짜의 데이터가 없습니다.')
        st.stop()

    subway_data = result['CardSubwayStatsNew']
    total_count = subway_data.get('list_total_count', 0)

    if total_count == 0:
        st.warning('해당 사용일자의 데이터가 없습니다.')
        st.stop()

    all_rows = subway_data.get('row', [])

    for start in range(1001, total_count + 1, 1000):
        end = min(start + 999, total_count)

        page_url = f'http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/{start}/{end}/{사용일자}'

        page_response = requests.get(page_url, timeout=30)
        page_response.raise_for_status()

        page_data = page_response.json()

        if 'CardSubwayStatsNew' not in page_data:
            raise ValueError('추가 데이터 수집 오류')

        all_rows.extend(
            page_data['CardSubwayStatsNew'].get('row', [])
        )

    if not all_rows:
        st.warning('해당 사용일자의 데이터가 없습니다.')
        st.stop()

    df = pd.DataFrame(all_rows)

    required_columns = [
        'USE_YMD',
        'SBWY_ROUT_LN_NM',
        'SBWY_STNS_NM',
        'GTON_TNOPE',
        'GTOFF_TNOPE',
        'REG_YMD'
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error('필요한 항목이 API 결과에 없습니다.')
        st.write(missing_columns)
        st.stop()

    df = df[required_columns].copy()

    df['GTON_TNOPE'] = pd.to_numeric(
        df['GTON_TNOPE'],
        errors='coerce'
    )

    df['GTOFF_TNOPE'] = pd.to_numeric(
        df['GTOFF_TNOPE'],
        errors='coerce'
    )

except requests.exceptions.RequestException as e:
    st.error('데이터 수집 오류')
    st.error(type(e).__name__)
    if e.response is not None:
        st.write(e.response.status_code)
    st.stop()

except (ValueError, KeyError, TypeError):
    st.error('데이터 처리 오류')
    st.stop()

missing_count = df.isnull().sum().sum()
duplicate_count = df.duplicated().sum()

df['총승객수'] = (
    df['GTON_TNOPE'] + df['GTOFF_TNOPE']
)

st.subheader('📊 핵심 지표 요약 (KPI)')

col1, col2, col3, col4, col5, col6 = st.columns(6)

col1.metric(
    '수집된 역/노선',
    f'{len(df):,} 개'
)

col2.metric(
    '결측치',
    f'{missing_count:,} 개'
)

col3.metric(
    '중복 행',
    f'{duplicate_count:,} 개'
)

col4.metric(
    '최대 총승객수',
    f"{df['총승객수'].max():,.0f} 명"
)

col5.metric(
    '최소 총승객수',
    f"{df['총승객수'].min():,.0f} 명"
)

col6.metric(
    '평균 총승객수',
    f"{df['총승객수'].mean():,.0f} 명"
)

station_total = (
    df.groupby('SBWY_STNS_NM')['총승객수']
    .sum()
    .sort_values(ascending=False)
)

st.divider()

st.subheader('🏆 역명별 총승객수 TOP 3')

rank_cols = st.columns(3)

medals = ['🥇', '🥈', '🥉']
colors = ['#D4AF37', '#A0A8B0', '#CD7F32']

for i, (station, passengers) in enumerate(
    station_total.head(3).items()
):
    with rank_cols[i]:
        st.markdown(
            f"""
            <div style="
                border-left: 5px solid {colors[i]};
                padding: 15px;
                border-radius: 8px;
                background-color: rgba(128,128,128,0.06);
                margin-bottom: 15px;
            ">
                <p style="font-size: 16px;">
                    {medals[i]} {i+1}위
                </p>
                <h3>{escape(str(station))}</h3>
                <p style="
                    color: #3975C6;
                    font-size: 20px;
                    font-weight: bold;
                ">
                    총 {passengers:,.0f} 명
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

top10 = (
    df.groupby(
        ['SBWY_STNS_NM', 'SBWY_ROUT_LN_NM']
    )[
        ['총승객수', 'GTON_TNOPE', 'GTOFF_TNOPE']
    ]
    .sum()
    .sort_values('총승객수', ascending=False)
    .head(10)
    .reset_index()
)

top10['역명(호선명)'] = (
    top10['SBWY_STNS_NM'] + '(' +
    top10['SBWY_ROUT_LN_NM'] + ')'
)

tab1, tab2 = st.tabs([
    '📊 승하차 인원 시각화',
    '📋 상세 데이터'
])

with tab1:

    fig, ax1 = plt.subplots(figsize=(15, 8))

    x = range(len(top10))

    bars = ax1.bar(
        x,
        top10['총승객수'],
        width=0.65,
        color='skyblue',
        label='총승객수'
    )

    ax1.set_ylabel('총승객수 (명)')

    ax1.set_title(
        f'[{사용일자[:4]}년 '
        f'{사용일자[4:6]}월 '
        f'{사용일자[6:8]}일] '
        '지하철 역명(호선명) 기준 승하차 인원 TOP 10',
        fontsize=15,
        fontweight='bold'
    )

    ax1.set_xticks(x)

    ax1.set_xticklabels(
        top10['역명(호선명)'],
        rotation=45,
        ha='right'
    )

    ax1.set_ylim(bottom=0)

    ax2 = ax1.twinx()

    line1, = ax2.plot(
        x,
        top10['GTON_TNOPE'],
        color='red',
        marker='o',
        linewidth=2,
        label='승차 승객수'
    )

    line2, = ax2.plot(
        x,
        top10['GTOFF_TNOPE'],
        color='green',
        marker='s',
        linewidth=2,
        label='하차 승객수'
    )

    ax2.set_ylabel('승하차 승객수 (명)')

    max_passengers = top10[
        ['GTON_TNOPE', 'GTOFF_TNOPE']
    ].max().max()

    upper_limit = max(
        140000,
        (int(max_passengers / 20000) + 1) * 20000
    )

    ax2.set_ylim(0, upper_limit)

    ax2.set_yticks(
        range(0, upper_limit + 1, 20000)
    )

    ax1.legend(
        [bars, line1, line2],
        ['총승객수', '승차 승객수', '하차 승객수'],
        loc='upper right'
    )

    ax1.grid(
        axis='y',
        linestyle='--',
        alpha=0.5
    )

    ax1.set_axisbelow(True)

    plt.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

with tab2:

    st.subheader('승하차 인원 상위 10개 항목')

    display_df = top10[
        [
            '역명(호선명)',
            '총승객수',
            'GTON_TNOPE',
            'GTOFF_TNOPE'
        ]
    ].rename(columns={
        'GTON_TNOPE': '승차 승객수',
        'GTOFF_TNOPE': '하차 승객수'
    })

    st.dataframe(
        display_df.style.format({
            '총승객수': '{:,.0f}',
            '승차 승객수': '{:,.0f}',
            '하차 승객수': '{:,.0f}'
        }),
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        label='📥 CSV 파일 다운로드',
        data=display_df.to_csv(
            index=False
        ).encode('utf-8-sig'),
        file_name=f'지하철승하차_{사용일자}.csv',
        mime='text/csv'
    )

