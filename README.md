# 서울지하철 승하차 분석

## 1. 프로젝트 소개

서울시 열린데이터광장의 공공데이터 Open API를 활용하여 선택한 날짜의 지하철 역별·호선별 승하차 인원을 조회하고 분석하는 Streamlit 웹 애플리케이션입니다. 주요 통계, 이용객 순위, 그래프 및 상세 데이터를 제공하며 CSV 파일로 분석 결과를 저장할 수 있습니다.

## 2. 주요 기능

- 날짜 선택: 사이드바에서 조회 날짜를 선택합니다. 기본값은 오늘로부터 7일 전입니다.
- 데이터 수집: `CardSubwayStatsNew` API를 호출하며, 1,000건을 초과하는 경우 추가 페이지를 조회합니다.
- 핵심 지표(KPI): 수집된 역/노선 데이터 행 수, 결측치 수, 중복 행 수, 최대·최소·평균 총승객수를 표시합니다.
- TOP 3: 동일한 역명을 기준으로 호선별 승하차 인원을 합산하여 상위 3개 역을 표시합니다.
- TOP 10: 역명과 호선명을 기준으로 집계하여 총승객수 상위 10개 항목을 표시합니다.
- 시각화: 총승객수는 막대그래프, 승차 및 하차 인원은 꺾은선그래프로 표시합니다.
- 상세 데이터: 상위 10개 항목의 표를 제공하고 CSV 파일로 다운로드할 수 있습니다.

## 3. 사용 기술 및 라이브러리

| 기술 | 용도 |
| --- | --- |
| Python | 프로그램 개발 |
| Streamlit | 웹 인터페이스 및 대시보드 |
| requests | Open API 호출 |
| pandas | 데이터 처리 및 집계 |
| matplotlib | 그래프 시각화 |
| datetime, html | 날짜 처리 및 HTML 문자열 처리 (표준 라이브러리) |

## 4. 프로젝트 파일 구성

```text
프로젝트 폴더/
├── subwayapp.py
├── requirements.txt
├── README.md
└── .streamlit/
    └── secrets.toml
```

`requirements.txt`와 `.streamlit/secrets.toml`은 실행 환경에 맞게 준비하는 파일입니다. `secrets.toml`은 공개 저장소에 업로드하지 않습니다.

## 5. 설치 및 실행 방법

### 5.1 라이브러리 설치

`requirements.txt` 파일에 다음 내용을 작성합니다.

```text
streamlit
pandas
matplotlib
requests
```

터미널에서 프로젝트 폴더로 이동한 후 실행합니다.

```bash
pip install -r requirements.txt
```

### 5.2 API 인증키 설정

[서울 열린데이터광장](https://data.seoul.go.kr/)에서 일반 인증키를 발급받습니다. 프로젝트 폴더 안에 `.streamlit` 폴더를 만들고 `secrets.toml` 파일에 다음과 같이 입력합니다.

```toml
seoulkey = "발급받은_API_인증키"
```

실제 인증키를 입력해야 합니다. 현재 소스 코드는 `st.secrets['seoulkey']`를 사용하므로 `.env` 파일만으로는 인증키가 설정되지 않습니다.

### 5.3 웹 프로그램 실행

```bash
streamlit run subwayapp.py
```

브라우저에서 `http://localhost:8501`에 접속합니다. 실제 포트는 실행 환경에 따라 달라질 수 있습니다.

## 6. 사용 방법

1. 왼쪽 사이드바에서 조회할 날짜를 선택합니다.
2. 핵심 지표와 역명별 총승객수 TOP 3를 확인합니다.
3. 승하차 인원 시각화 탭에서 TOP 10 그래프를 확인합니다.
4. 상세 데이터 탭에서 상위 10개 항목의 데이터를 확인합니다.
5. CSV 파일 다운로드 버튼을 클릭하여 결과를 저장합니다.

## 7. 데이터 출처 및 분석 방법

- 제공 기관: 서울특별시
- 데이터 출처: 서울 열린데이터광장
- API 서비스명: `CardSubwayStatsNew`
- 데이터 형식: JSON
- 요청 주소 형식: `http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{사용일자}`

| 데이터 항목 | 설명 |
| --- | --- |
| USE_YMD | 사용일자 |
| SBWY_ROUT_LN_NM | 지하철 호선명 |
| SBWY_STNS_NM | 지하철 역명 |
| GTON_TNOPE | 승차 인원 |
| GTOFF_TNOPE | 하차 인원 |
| REG_YMD | 등록일자 |

총승객수 = 승차 인원 + 하차 인원

승하차 인원은 숫자형으로 변환하며, 변환할 수 없는 값은 결측치로 처리합니다. 결측치와 중복 행의 개수를 표시하지만 별도로 삭제하지는 않습니다. 총승객수는 승하차 건수의 합이며 고유 이용자 수를 의미하지 않습니다.

## 8. Streamlit Community Cloud 배포 방법

1. GitHub 저장소에 `subwayapp.py`, `requirements.txt`, `README.md`를 업로드합니다.
2. [Streamlit Community Cloud](https://share.streamlit.io/)에 접속합니다.
3. GitHub 저장소를 선택하고 Main file path를 `subwayapp.py`로 지정합니다.
4. Advanced settings의 Secrets에 `seoulkey = "발급받은_API_인증키"`를 입력합니다.
5. Deploy 버튼을 클릭합니다.

인증키가 포함된 `.env` 또는 `secrets.toml` 파일은 GitHub에 공개하지 않습니다.

## 9. 참고 사항

- 조회 날짜의 데이터가 아직 제공되지 않으면 다른 날짜를 선택합니다.
- `INFO-100` 또는 `JSONDecodeError`가 발생하면 인증키와 API 응답 형식을 확인합니다.
- 현재 소스는 Windows의 `Malgun Gothic` 글꼴을 지정합니다. 배포 환경에 해당 글꼴이 없으면 한글이 깨질 수 있으므로 설치된 한글 글꼴로 변경해야 할 수 있습니다.
- 인증키 관련 오류 메시지에는 `.env`가 언급되지만 실제 인증키 설정 방식은 Streamlit Secrets입니다.
- 본 설명서는 제공된 소스 코드를 기준으로 작성되었으며 실제 API 호출 및 클라우드 배포 결과는 별도로 확인해야 합니다.
