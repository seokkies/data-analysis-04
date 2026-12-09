# 15단원 상태 변화 추적과 다중 센서

원본: source/학생배포_12-22단원/15_상태변화추적과_다중센서.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 13단원의 도구(이동평균, 이동표준편차, 변화량, 상관)를 엔진 자료 하나에 모아 쓴다. 앞부분 [1]\~[8]은 센서 하나의 상태 변화, 뒷부분 [9]\~[18]은 여러 센서를 함께 읽는다.
- 앞부분 흐름: 엔진 한 대 꺼내기 -> 이동평균 -> 이동표준편차 -> 변화량 -> 잔차로 변화점 -> 창 크기·배수 바꿔 보기 -> 비율의 분모 확인.
- 뒷부분 흐름: 시각 입히기 -> resample -> 0\~1 정규화 -> 변화 폭 순위 -> 상관 -> 강한 쌍 뽑기 -> 시계열 분해 -> 정비 리포트.
- 데이터: 23_ 표(1036행 8열). 엔진 5대, 열 이름이 13단원과 다르다. 엔진 번호는 `unit_number`, 센서는 `sensor_2` `sensor_3` `sensor_4` `sensor_7` `sensor_11` `sensor_15`. 엔진 1에 시각을 입힌 표 ts(192행 9열)도 있다(1사이클 = 1시간). 엔진 2는 287줄.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `df[df["unit_number"] == 2].copy().sort_values("time_cycles").reset_index(drop=True)` | DataFrame (엔진 2의 287줄) | 엔진 한 대를 시간순으로 꺼내기 |
| `df.groupby("unit_number").size()` | Series (엔진별 줄 수) | 엔진마다 수명이 다른 것 확인 |
| `df["sensor_2"].diff()[border]` | 스칼라 (엔진 경계의 가짜 변화량) | 안 끊고 diff 걸면 어떻게 되는지 |
| `s.rolling(window=10).mean()` | Series (앞 9개 NaN) | 이동평균. 창이 클수록 매끈하지만 늦음 |
| `s.rolling(10).std()` | Series | 이동표준편차 (흔들림) |
| `s.diff().rolling(10).std()` | Series | 변화량의 이동표준편차 (추세를 걷어낸 흔들림) |
| `resid = s - s.rolling(10).mean()` | Series (잔차) | 이동평균에서 벗어난 정도 |
| `resid.abs() > 2 * resid.std()` | bool Series | 변화점 후보. `.sum()`은 스칼라(개수) |
| `u2.loc[u2["is_change"], "time_cycles"]` | Series | 변화점인 사이클 번호. `.tolist()`는 list |
| `u2.loc[u2.time_cycles > half, "chg"].mean()` | 스칼라 (후반 줄 중 변화점인 비율) | bool 열의 평균은 비율 |
| `u2.loc[u2["chg"], "time_cycles"].gt(half).mean()` | 스칼라 (변화점 중 후반에 있는 비율) | 분모가 다른 비율 |
| `u2[cols].agg(["min","max"])` | DataFrame (2줄 x 열) | 정규화 전 범위 확인 |
| `(u2[cols] - u2[cols].min()) / (u2[cols].max() - u2[cols].min())` | DataFrame (0\~1) | 0\~1 정규화 (min-max) |
| `n6ma.iloc[150:].mean() - n6ma.iloc[10:40].mean()` | Series (센서별 변화 폭) | 후반 평균 - 초반 평균 |
| `change.abs().sort_values(ascending=False).index` | Index (센서 이름 순서) | 크기 순으로 줄 세우기 |
| `u2[sensors].corr()` / `u2[sensors].diff().corr()` | DataFrame (6x6) | 원본 상관 / 변화량 상관 |
| `corr.where(~np.eye(len(corr), dtype=bool)).unstack().dropna()` | Series (MultiIndex, 30개) | 대각선을 뺀 모든 쌍 |
| `pairs[pairs.index.map(lambda x: x[0] < x[1])]` | Series (15개) | 겹친 쌍((a,b)와 (b,a)) 하나 빼기 |
| `pairs.index[0]`, `pairs.iloc[0]` | 튜플 (센서 이름 두 개) / 스칼라 | 가장 강한 음의 쌍 |
| `ts["sensor_3"].resample("D").mean()` | Series (8줄) | 하루 평균. 시간 인덱스여야 함 |
| `.rolling(3).mean()` (일평균 위에) | Series (앞 2칸 NaN) | 일평균을 한 번 더 다듬기 |
| `s.rolling(24, center=True).mean()` | Series | 추세 |
| `detrended.groupby(detrended.index.hour).transform("mean")` | Series (원본과 같은 길이) | 주기 성분. `.mean()`이면 24개짜리 Series라 뺄셈이 안 맞음 |
| `np.allclose(a, b)` | 스칼라 bool | 분해 조각 합이 원본과 같은지 |
| `s.autocorr(24)` | 스칼라 | 24시간 뒤와 닮았는지 |
| `def count_changes(series, window, k)` -> `return int(...)` | int | 창과 배수를 바꿔 개수 비교 |

## 3. 조립 순서 (원본 흐름)

### A. 엔진 한 대와 이동평균 ([1] [2] [3])

```python
df = pd.read_csv(CM, encoding="utf-8-sig")                    # DataFrame (1036, 8)
u2 = df[df["unit_number"] == 2].copy()                         # DataFrame (287줄)
u2 = u2.sort_values("time_cycles").reset_index(drop=True)      # DataFrame (원본은 한 줄로 이어 씀)
u2["ma10"] = u2["sensor_3"].rolling(window=10).mean()          # (열 대입) Series, 앞 9개 NaN
for w in [5, 10, 30]:
    u2[f"ma{w}"] = u2["sensor_3"].rolling(window=w).mean()     # 열 3개 추가
m = u2["ma30"]                                                  # Series
m.diff().abs().mean()                                           # 스칼라 (한 칸 평균 이동 폭)
m.iloc[-1]                                                      # 스칼라 (맨 끝 값)
```

창 5, 10, 30의 NaN은 4, 9, 29개. 한 칸 평균 이동 폭 1.794, 0.890, 0.294. 맨 끝 값은 창 30이 1629.10으로 가장 낮고 원본은 1652.81.

빈 칸 하나를 심어 본다(원본 사본에서).

```python
gap = u2["sensor_3"].copy()                  # Series (원본은 두고 사본)
gap.iloc[100] = np.nan                       # 한 칸을 비움
gap.rolling(10).mean().isna().sum()          # 스칼라 19 (원래 9 + 10)
u2["sensor_3"].rolling(10, min_periods=1).mean().isna().sum()   # 스칼라 0 (대신 첫 값이 원본 그대로)
```

### B. 변동성과 변화량 ([4] [5])

```python
u2["std10"] = u2["sensor_3"].rolling(10).std()           # Series
early = u2["std10"].iloc[10:50].mean()                    # 스칼라 5.537
late = u2["std10"].iloc[150:].mean()                      # 스칼라 9.53
late / early                                              # 스칼라 1.72
step_std = u2["sensor_3"].diff().rolling(10).std()        # Series (변화량으로 재도 1.81배)
u2["diff"] = u2["sensor_3"].diff()                        # (열 대입) Series
u2["pct"] = u2["sensor_3"].pct_change() * 100             # (열 대입) Series (%)
u2["ma10"].diff().std()                                   # 스칼라 1.23 (원본 diff는 12.41)
```

### C. 변화점 ([6] [7] [8])

```python
roll = u2["sensor_3"].rolling(10).mean()       # Series
resid = u2["sensor_3"] - roll                  # Series
thr = 2 * resid.std()                          # 스칼라 16.292
u2["is_change"] = resid.abs() > thr            # bool Series
int(u2["is_change"].sum())                     # 스칼라 13
u2.loc[u2["is_change"], "time_cycles"].tolist()   # list (가장 이른 177사이클)
count_changes(s, 10, 2)                        # int 13. 창만 바꾸면 5/10/20 -> 14/13/15, 배수만 바꾸면 1.5/2/3 -> 33/13/3
half = u2["time_cycles"].median()              # 스칼라 (가운데 사이클. 후반 줄 143개)
u2.loc[u2.time_cycles > half, "chg"].mean()    # 스칼라 0.09 (후반 줄 중 변화점 비율)
u2.loc[u2["chg"], "time_cycles"].gt(half).mean()   # 스칼라 1.0 (변화점 중 후반 비율)
```

### D. 시각 표 ([9] [10])

```python
ts = pd.read_csv(TS, encoding="utf-8-sig")          # DataFrame (192, 9). timestamp는 str
e1 = df[df["unit_number"] == 1].reset_index(drop=True)
ts.drop(columns="timestamp").equals(e1)             # bool True (엔진 1과 같은 표)
ts["timestamp"] = pd.to_datetime(ts["timestamp"])   # (열 대입)
ts = ts.set_index("timestamp")                      # DataFrame (DatetimeIndex)
ts.loc["2024-01-02"]                                # DataFrame (24줄)
ts.loc["2024-01-03":"2024-01-05"]                   # DataFrame (72줄. 끝 날짜 포함)
daily = ts["sensor_3"].resample("D").mean()         # Series 8줄
ts["sensor_3"].resample("D").max()                  # Series 8줄 (마지막 날 1671.1, 평균은 1628.5)
```

### E. 정규화와 상관 ([11]\~[14])

```python
cols = ["sensor_2", "sensor_7", "sensor_11"]
norm = (u2[cols] - u2[cols].min()) / (u2[cols].max() - u2[cols].min())   # DataFrame (열마다 0~1)
norm_ma = norm.rolling(window=10).mean()                                  # DataFrame
change = n6ma.iloc[150:].mean() - n6ma.iloc[10:40].mean()                 # Series (센서 6개)
corr = u2[sensors].corr()                                                 # DataFrame 6x6
dcorr = u2[sensors].diff().corr()                                         # DataFrame 6x6
pairs = corr.where(~np.eye(len(corr), dtype=bool)).unstack().dropna()     # Series 30개 (MultiIndex)
pairs = pairs[pairs.index.map(lambda x: x[0] < x[1])].sort_values()       # Series 15개
pairs.index[-1]                                                           # 튜플 ('sensor_11', 'sensor_2')
```

### F. 시계열 분해 ([15])

```python
s3 = ts["sensor_3"]                                                          # Series
trend = s3.rolling(24, center=True).mean()                                    # Series
detrended = s3 - trend                                                        # Series
seasonal = detrended.groupby(detrended.index.hour).transform("mean")          # Series (192줄)
resid3 = s3 - trend - seasonal                                                # Series
np.allclose((trend + seasonal + resid3).dropna(), s3[resid3.notna()])         # bool (잔차를 나머지로 정했으니 항상 True)
detrended.autocorr(24)                                                        # 스칼라 0.079
```

### G. 종합과 리포트 ([16] [17])

```python
seg = u2[(u2.time_cycles > lo) & (u2.time_cycles <= hi)]    # DataFrame (72사이클씩 4구간)
seg["std"].mean()                                           # 스칼라
first = u2[u2.time_cycles <= 72]                            # DataFrame (첫 구간)
last = u2[u2.time_cycles > 216]                             # DataFrame (마지막 구간)
```

리포트 숫자는 손으로 옮기지 말고 f-string에 계산값을 넣는다. 관찰(사실)과 해석(추정)은 줄을 나눈다.

## 4. 오류 없이 틀린 답이 나오는 함정

| 함정 | 증상 | 확인 방법 |
|---|---|---|
| 엔진을 안 끊고 diff | 엔진 1 -> 2 경계에서 -10.09 (엔진 2 안의 최대 변화량은 3.85). 엔진이 바뀐 것을 변화로 읽음 | 엔진마다 꺼내서 계산 |
| 열 이름이 13단원 표와 다름 | `unit_nr`, `s_2`(13) vs `unit_number`, `sensor_2`(15). 표를 열면 열 이름부터 확인 | `df.columns` |
| 창이 클수록 좋다고 판단 | 창 30은 한 칸 이동 폭 0.294로 매끈하지만 맨 끝 값이 1629.10이고 원본은 1652.81. 옛 값 30개가 붙잡아 늦음 | 끝 값과 원본 비교 |
| 빈 칸 하나 | 이동평균 NaN이 9개에서 19개로(창 10). `min_periods=1`은 NaN을 0으로 만들지만 첫 값이 원본 그대로이고 중간 빈 칸을 조용히 건너뜀 | 결측 처리 -> 이동평균 순서 |
| "약 2배"로 적음 | 후반/초반은 1.72배(변화량 기준 1.81배). 자르는 법에 따라 1.62\~2.38배 | 계산값으로 쓰고 어떻게 쟀는지 적기 |
| 같은 1 상승을 같게 봄 | 8 -> 9는 12.5%, 642 -> 643은 0.156%. 교재의 0.15%는 버림이고 반올림하면 0.16% | 크기가 다른 센서는 변화율 |
| 창 크기를 바꾸면 변화점이 한 방향으로 줄 거라고 가정 | 창 5/10/20 -> 14/13/15 (줄었다 늚). 배수는 1.5/2/3 -> 33/13/3 | 손잡이 값(창 10, 배수 2)을 같이 적기 |
| 후반 비율 0.09를 "높다"고 읽음 | 후반 143줄 중 변화점 13개이니 0.09. 변화점 13개 중 후반 비율은 1.0 | 비율을 말할 때 "무엇 중에서" |
| 정규화 전에 이상치를 안 봄 | sensor_2에 700 하나를 심으면 정규화 값의 중앙값이 0.27에서 0.05로 눌림 | 정규화 전에 이상치 확인 |
| "정규화"를 14단원 것과 혼동 | 14단원은 시간 간격을 격자에 맞추기, 15단원은 값을 0\~1로 맞추기 | 용어 |
| 구간 경계를 섞어 비교 | [4]는 `iloc[10:50]`, [12]는 `iloc[10:40]`. 섞어서 비교하면 안 됨 | 같은 경계끼리만 |
| 크기로 센서 줄 세움 | 1위 sensor_2(+0.46)와 2위 sensor_7(-0.41)은 방향이 반대. 교재가 고른 sensor_11은 6개 중 5위, 감시 센서 셋이면 sensor_15가 들어감 | 부호를 같이 보기 |
| 상관 -0.96 / 0.84를 "바로 따라 움직임"으로 읽음 | 변화량 상관은 0.09, 0.2. 시간 따라 꾸준히 오르거나 내려서 나온 숫자 | 변화량 상관을 같이. 반대 방향은 마이너스를 붙여 적기(교재 0.94는 -0.94) |
| 센서 쌍 뽑기에서 겹친 쌍을 안 뺌 | 36칸에서 대각선 빼면 30, 겹친 쌍 빼면 15. 안 빼면 같은 쌍이 두 번 | 개수 찍기 |
| `x[0] < x[1]` 이 숫자 비교라고 생각 | 글자 비교라서 ('sensor_11', 'sensor_2') 순서로 찍힘 ('1' < '2'). 11과 2의 비교가 아님 | 튜플을 찍어 보기 |
| 분해 조각을 서로 비교 | 추세와 주기는 폭, 잔차는 표준편차라 견줄 수 없음. 표준편차로 재면 추세 11.01 > 잔차 6.41 > 주기 2.58. 폭으로 재면 잔차(41.34)가 추세(39.16)보다 큼 | 같은 잣대로 비교 |
| 분해 결과를 믿음 | 세 조각 합이 원본과 같은 건 늘 True(잔차를 나머지로 정함). 주기 칸에 값이 채워져 나와도 24시간 자기상관이 0.079면 주기가 아님 | 자기상관 확인 |
| `groupby(...).mean()` 대신 `transform("mean")` 안 씀 | mean은 24개짜리, transform은 192줄 | 반환 길이 확인 |
| 일평균만 보고 보고 | 하루 평균 1628.5로는 마지막 날 최댓값 1671.1이 안 보임. rolling(24)은 192줄, resample은 8줄 | 목적에 맞는 도구 |
| 구간 경계를 데이터가 정한 것으로 착각 | 217은 72사이클씩 자른 경계일 뿐. 144\~216 구간이 흔들림이 가장 작음(0.295). "약 150 사이클 이후"도 이 엔진엔 안 맞음 | 계산값으로 채운 리포트 |
| 리포트에서 해석을 사실처럼 | ③ 해석은 "추정합니다", ④ 권장은 "권장합니다". 관찰 줄과 섞지 않기 | 줄을 나누기 |

## 5. 이 단원 한 줄 정리

엔진부터 끊고(`unit_number`) 결측을 먼저 처리한 뒤 이동평균·이동표준편차·변화량으로 한 센서를 보고, 여러 센서는 0\~1로 맞춘 뒤 원본 상관과 변화량 상관을 같이 적으며, 모든 비율에는 무엇 중의 비율인지와 창·배수 값을 붙인다.
