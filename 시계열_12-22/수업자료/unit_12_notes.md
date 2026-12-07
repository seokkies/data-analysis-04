# 12단원 시계열 데이터와 시간 인덱스

원본: source/학생배포_12-22단원/12_시계열_데이터와_시간인덱스.py (괄호의 [번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 시계열은 값뿐 아니라 줄 순서도 데이터다. 순서가 깨지거나 간격이 깨지면 오류 없이 틀린 답이 나온다.
- 표가 두 개다. 사이클 표 cm(엔진 5대, 1116행 26열, 시간축 time_cycles 숫자)와 시각 표 ts_raw(엔진 1을 1시간 간격으로 적은 182행 6열, 시간축 timestamp 글자).
- 흐름: 대상별로 끊기 -> 글자를 시각으로 -> 시각을 인덱스로 -> 구멍 찾기 -> 묶기(resample) -> 변화 추적(diff, pct_change, rolling).

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `cm.groupby(UNIT)[CYCLE].agg(["count","min","max"])` | DataFrame (엔진 5줄 x 3열) | 엔진별 수명(max) 확인 |
| `cm[SENSORS].std()` | Series (센서 21개, 인덱스는 센서 이름) | 안 변하는 센서 거르기 |
| `e1[c].iloc[0]`, `e1[c].iloc[-1]` | 스칼라 | 첫 값/끝 값 비교 |
| `pd.to_datetime(열)` | Series (datetime64) | 글자 시각을 시각으로. 모든 시간 도구의 관문 |
| `pd.read_csv(..., parse_dates=[STAMP])` | DataFrame (그 열이 datetime64) | 읽을 때 한 번에 변환 |
| `열.dt.hour` / `.dt.day_name()` | Series | 열에서 시간 조각 꺼내기 |
| `df.set_index(STAMP).sort_index()` | DataFrame (인덱스가 DatetimeIndex, 열은 하나 줄어듦) | 시간 인덱스 만들기. 항상 sort_index와 같이 |
| `ts.index.hour` / `.day_name()` | Index (Series 아님) | 인덱스에서 꺼낼 때는 .dt 없이 |
| `ts.index.is_monotonic_increasing`, `.has_duplicates` | 스칼라 bool | 시간 인덱스 안전 점검 |
| `ts.loc["2024-03-01 05:00:00"]` | Series (그 줄 하나) | 시각 하나 꼭 집기 |
| `ts.loc["2024-03-02"]`, `ts.loc["2024-03-05":"2024-03-07"]` | DataFrame | 하루 / 기간 고르기 (기간은 끝 포함) |
| `pd.Series(ts.index).diff()` | Series (Timedelta) | 측정 간격 재기 |
| `.value_counts().sort_index()` | Series (간격 종류별 개수) | 간격 분포 보기 |
| `pd.date_range(처음, 끝, freq="h")` | DatetimeIndex | 있어야 할 시각 명단 |
| `full.difference(ts.index)` | DatetimeIndex | 없는 시각 목록 |
| `ts.groupby(ts.index.date).size()` | Series (날짜별 줄 수) | 24줄 아닌 날 찾기 |
| `ts["temp_out"].resample("D").mean()` | Series (인덱스가 DatetimeIndex) | 하루 단위로 묶기 |
| `ts["temp_out"].resample("D")` (계산 안 붙임) | 묶음 객체. 숫자가 아님 | .mean()/.size() 등을 붙여야 값이 나옴 |
| `.resample("D").size()` / `.count()` | Series | 줄 수 / 값이 있는 줄 수. 둘이 다르면 빈 칸 있음 |
| `ts.resample("D").agg({"vibration":"max", ...})` | DataFrame | 열마다 다른 대표값 |
| `ts["flow"].asfreq("30min")`, `ts.asfreq("h")` | Series / DataFrame | 눈금만 다시 놓기. 없던 칸은 NaN |
| `ts.dropna()` | DataFrame (줄이 줄어듦) | 시계열에서는 먼저 고르지 않는다 |
| `s.ffill()`, `s.interpolate()` | Series (길이 그대로) | 빈 칸 채우기 (유지되는 값 / 이어서 변하는 값) |
| `s.shift(1)`, `s.shift(-1)` | Series (길이 그대로) | 직전 값 / 다음 값을 같은 줄로 |
| `s.diff()` | Series (길이 그대로, 첫 줄 NaN) | 윗줄과의 차이. `s - s.shift(1)`과 같음 |
| `s.pct_change() * 100` | Series (%) | 윗줄 대비 비율 |
| `s.rolling(window=5).mean()` | Series (길이 그대로, 앞 window-1개 NaN) | 이동평균 (다듬기) |
| `df.groupby(UNIT)[열].diff()` | Series (길이 그대로, 대상마다 첫 줄 NaN) | 대상이 섞인 표에서 diff |

## 3. 조립 순서 (원본 흐름)

### A. 사이클 표: 한 가닥으로 끊고 방향 보기 ([2] [4] [6])

```python
cm = pd.read_csv(CM, encoding="utf-8-sig")            # DataFrame (1116, 26)
life = cm.groupby(UNIT)[CYCLE].agg(["count","min","max"])  # DataFrame 5줄
e1 = cm.loc[cm[UNIT] == 1]                              # DataFrame (조건 필터)
e1 = e1.sort_values(CYCLE, kind="stable")               # DataFrame (시간순)
e1 = e1.reset_index(drop=True)                          # DataFrame (원본은 한 줄로 이어 씀)
first, last = e1[c].iloc[0], e1[c].iloc[-1]             # 각각 스칼라
last - first                                            # 스칼라
sd = cm[SENSORS].std()                                  # Series
flat = [c for c in SENSORS if sd[c] == 0]               # list
live = [c for c in SENSORS if sd[c] > 0.01]             # list (기준선 0.01은 사람이 정함)
```

원본에서 센서 21개 중 sd==0은 3개(s_1, s_18, s_19), 0.0000으로 찍히는 건 7개다. 나머지 4개는 부동소수 오차 때문에 0이 아니다.

### B. 시각 표: 글자 -> 시각 -> 인덱스 ([8]~[11])

```python
ts_b = pd.read_csv(TS, encoding="utf-8-sig", parse_dates=[STAMP])  # DataFrame (timestamp가 datetime64)
ts = ts_b.set_index(STAMP).sort_index()    # DataFrame, 인덱스=시각, 열 9 -> 8
ts.index.is_monotonic_increasing           # bool
ts.index.has_duplicates                    # bool
ts.loc["2024-03-02"]                       # DataFrame (20줄. 24줄 아님)
ts.loc["2024-03-05":"2024-03-07"]          # DataFrame (70줄. 끝 날짜 23시까지 포함)
ts.loc["2024-03-01 05:00:00"]              # Series (한 시점은 Series)
```

(가) `ts_raw[STAMP] = pd.to_datetime(ts_raw[STAMP])`로 읽은 뒤 바꿔도 같은 결과다. parse_dates가 깜빡할 일이 없어 원본이 권한다.

### C. 구멍 찾기 ([12])

```python
gaps = pd.Series(ts.index).diff()              # Series (Timedelta, 첫 줄 NaT)
gaps.value_counts().sort_index()               # Series (간격 종류별 개수)
full = pd.date_range(ts.index.min(), ts.index.max(), freq="h")  # DatetimeIndex 192개
missing = full.difference(ts.index)            # DatetimeIndex 10개
ts.isna().sum()                                # Series (열별 빈 칸. 줄이 없는 건 못 셈)
```

182줄은 192시간 중 10시간이 빠진 것이다. 칸이 빈 것(pressure 2, vibration 3)과 줄이 없는 것(10)은 다른 결측이다.

### D. 묶기와 눈금 ([13] [14])

```python
daily = ts["temp_out"].resample("D").mean()    # Series 8줄
size  = ts["temp_out"].resample("D").size()    # Series 8줄 (평균 옆에 항상)
summary = ts.resample("D").agg({"temp_out":"mean","vibration":"max","flow":"sum", ...})  # DataFrame 8줄
grid = ts.asfreq("h")                           # DataFrame 192줄, 없던 10줄은 전부 NaN
d_asf = ts["temp_out"].asfreq("D")             # Series. 매일 0시 값 '하나'만 가져옴
```

### E. 지우기 대신 채우기 ([15])

```python
dropped = ts.dropna()                           # DataFrame 182 -> 177줄
pd.Series(dropped.index).diff().value_counts()  # Series. 지운 뒤 간격 다시 재기
ts["vibration"].ffill()                         # Series (앞 값 복사, 계단)
ts["vibration"].interpolate()                   # Series (앞뒤를 직선으로 이음)
```

### F. 변화 추적 ([17]~[19])

```python
d4 = e1["s_4"].diff()                           # Series 192줄, NaN 1개
bad  = cm["s_4"].diff()                         # Series 1116줄, NaN 1개 (엔진 경계 4곳이 계산돼 버림)
good = cm.groupby(UNIT)["s_4"].diff()           # Series 1116줄, NaN 5개 (엔진당 첫 줄)
d11 = e1["s_11"].diff()                         # Series
thr = d11.abs().mean() + 2 * d11.abs().std()    # 스칼라 (기준선)
hits = e1.loc[d11.abs() > thr, [CYCLE, "s_11"]] # DataFrame (6곳)
ma20 = e1["s_4"].rolling(window=20).mean()      # Series 192줄, 앞 19개 NaN
```

`d11.abs() > thr`는 bool Series이고, `.sum()`은 스칼라(걸린 곳 수), `.loc[...]`에 넣으면 DataFrame이 된다.

## 4. 오류 없이 틀린 답이 나오는 함정 (원본에서 직접 돌려 본 것)

| 함정 | 증상 | 확인 방법 |
|---|---|---|
| 글자인 채로 날짜 정렬 | 자리수가 안 맞으면 "2024-3-10"이 "2024-3-2" 앞에 옴. 이 CSV는 0을 채워 적어서 우연히 맞음 | `pd.to_datetime` 후 정렬 |
| 줄이 섞인 표 | 평균·표준편차·최솟값·최댓값은 그대로, 추세만 사라짐 (앞 20 평균 1402.274 -> 뒤 20 평균 1415.151이 섞으면 거의 같아짐) | 앞/뒤 평균 비교 |
| 대상 안 끊고 diff | 1116줄에 NaN 1개뿐. 엔진 경계 4곳이 -18.2, -10.15, -17.25, -11.57 같은 가짜 변화량. 급변 1위가 가짜가 됨. 평균 차이는 0.8%뿐이라 평균으로 못 잡음 | `cm[CYCLE].diff().min()`이 음수면 섞인 것 |
| isna 로만 결측 세기 | 빈 칸 5칸만 세짐. 줄이 없는 10개는 센 게 0. 명단과 비교해야 셈 | `date_range` 명단과 `difference` |
| dropna 후 간격 안 확인 | 182 -> 177줄, 평균은 거의 그대로(temp_out 0.01 차이). 1시간 간격 175 -> 166, 구멍 6곳 -> 10곳. 다음 줄 diff가 3시간 변화가 됨 | `index.diff().value_counts()` |
| 일별 평균만 보고 보고 | 20줄 평균과 24줄 평균이 똑같이 믿을 만해 보임 | 평균 옆에 `.size()`, `.count()` |
| asfreq("D")로 일별 만들기 | 0시 값 하나만 가져오고 나머지 버림. 3월 6일 0시는 없는 시각이라 NaN | 하루 묶기는 `resample("D").mean()` |
| 묶는 단위를 키움 | 3시간으로 묶으면 NaN이 0이 되지만 구멍이 메워진 게 아니라 안 보이는 것. 2D는 점 4개, 4D는 점 2개 | 묶기 전에 구멍부터 세기 |
| 오르내린 횟수로 방향 판단 | 시간당은 내림 94 : 오름 79인데 일별 평균은 7번 모두 오름. s_4 diff도 올라간 97 : 내려간 94인데 처음~끝은 20.03 상승 | 크기로 판단. 첫 값/끝 값, 묶은 평균 |
| 단위 다른 센서의 변화량 비교 | 변화량은 s_4가 크고 변화율은 s_11이 조금 큼(순위 뒤집힘). 보고서에 변화량인지 변화율인지 적기 | 질문에 맞게 선택 |
| 기준선 없이 "급변 N곳" | 배수 1 -> 29곳, 2 -> 6곳, 3 -> 2곳. 같은 데이터 | 개수와 기준선을 같이 적기 |
| 센서별 급변 개수 비교 | 센서마다 기준선이 달라 개수를 바로 비교 못 함 | 같은 자(Z-score, 17단원)가 필요 |
| 요일별로 묶기 | 8일 안에 금요일이 두 번이라 Friday가 46줄. 기간이 7의 배수인지 먼저 | `value_counts`와 기간 길이 |
| 하루=24줄 가정 | `ts.loc["2024-03-02"]`는 20줄. `loc` 기간 슬라이싱은 끝 포함이라 3일 = 72가 아니라 70줄 | `len()`, `index.min()`, `index.max()` |
| interpolate 하면 흩어짐이 준다고 가정 | pressure에서 표준편차 2.3336 -> 2.3426으로 오히려 증가(채운 칸이 평균에서 먼 앞쪽에 몰림). 최솟값·최댓값은 그대로면 정상 | 채운 칸이 어디에 몰렸는지 세기 |
| 첫 값/끝 값만으로 판정 | 두 점만 봄. 앞 20 vs 뒤 20 차이(+12.88)는 절반끼리(+7.71)보다 큰데, 두 묶음이 더 멀어서일 뿐 | 두 방법(첫/끝, ma20)이 같은지 |
| `shift(-1)` | 미래 값을 지금 줄로 가져옴. 예측 입력에 쓰면 누수(19단원 주제) | 방향 확인 |
| 인덱스가 시각이 아닌 표에 resample | e1은 RangeIndex라 TypeError. 사이클 표에는 rolling | 인덱스 종류 확인 |
| 시계열 `to_csv(index=False)` | 시각이 파일에서 통째로 빠짐 (사이클 표 저장은 시간축이 열이라 index=False가 맞음) | |

## 5. 이 단원 한 줄 정리

순서와 간격이 깨지면 평균은 멀쩡한데 답이 틀리니, 먼저 한 가닥으로 끊고(`groupby`) 시각을 인덱스로 올린 뒤(`to_datetime` -> `set_index` -> `sort_index`) 구멍은 `date_range`로 세고, 묶기와 기준선은 사람이 정해 적는다.
