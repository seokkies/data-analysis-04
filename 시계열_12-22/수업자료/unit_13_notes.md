# 13단원 추세와 변동성과 주기

원본: source/학생배포_12-22단원/13_추세와_변동성과_주기.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 한 점이나 한 회차의 변화로는 방향을 못 말한다. 창을 옮겨 가며 재는 도구(rolling)로 추세(평균), 변동성(표준편차), 변화점, 주기(자기상관), 센서 간 관계(상관)를 잰다.
- 이 단원의 반복 주제는 "도구가 낸 숫자가 내가 생각한 뜻이 아니다"다. 표준편차는 흔들림이 아니라 퍼짐, 자기상관은 주기가 아니라 추세, 상관은 관계가 아니라 같이 올라감을 잴 수 있다. 답을 아는 가짜 데이터(음성대조)로 먼저 확인한다.
- 데이터: 13단원 사이클 표 cm(21_ 파일, 1031행, 엔진 5대, 센서 s_2 s_3 s_4 s_7 s_11)와 시각 표 ts_raw(엔진 1을 1시간 간격으로 적은 192행, 구멍 0). 12단원 표(20_)와는 다른 표다. 엔진 4, 5의 회차 수가 다르다(21_: 218, 155).

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `s.rolling(window=20)` (뒤에 아무것도 안 붙임) | 창 객체. 숫자가 아님 | `.mean()`, `.std()` 를 붙여야 값 |
| `s.rolling(20).mean()` | Series (길이 그대로, 앞 19개 NaN) | 이동평균. 추세 |
| `s.rolling(20).std()` | Series (길이 그대로, 앞 19개 NaN) | 이동표준편차. 퍼짐의 추세 |
| `rolling(20, center=True)` | Series (앞 10, 뒤 9개 NaN) | 지난 데이터 분석(전후 평균). 예측용 열에는 금지 |
| `rolling(20, min_periods=5)` | Series (앞 NaN이 4개로 줄음) | 앞쪽에 개수가 다른 평균이 섞임 |
| `m.dropna().iloc[0]`, `.iloc[-1]` | 스칼라 | 이동평균의 첫 유효값/끝값으로 방향 판정 |
| `np.array_split(r.values, 4)` | list (배열 4개) | 사분기로 나눠 변동성 모양 비교 |
| `q[3].mean() / q[0].mean()` | 스칼라 | 4분기/1분기 비 |
| `s.diff(20).abs()` | Series | 창 안 기울기(20칸 전과의 차이) |
| `e1[c].diff().rolling(20).std()` | Series | 변화량의 이동표준편차. 추세를 걷어낸 흔들림 |
| `e1[CYCLE][rs11 > t]` | Series (조건을 만족한 회차) | 기준선을 넘은 회차. `.iloc[0]`이 처음 넘은 회차 |
| `(s3 >= lower) & (s3 <= upper)` | bool Series (조건마다 괄호) | 띠 안에 들어온 점 찾기. `.sum()`은 스칼라 |
| `idxmax()` (bool Series에) | 스칼라 (첫 True의 인덱스) | 처음 넘은 자리. True가 없으면 0이 나옴 |
| `ts.groupby(ts.index.hour)[c].mean()` | Series (인덱스 0\~23) | 시간대별 평균 |
| `ts.resample("D").mean()` | DataFrame (8줄 x 센서) | 일별 평균 |
| `s.autocorr(24)` | 스칼라 | 24칸 떨어진 자기와의 상관 |
| `s - s.rolling(24, center=True).mean()` | Series (앞 12, 뒤 11개 NaN) | 추세를 걷어낸 잔차 |
| `r.groupby(r.index.day_name()).mean()` | Series | 요일별 평균 |
| `e1[SENSORS].corr()` | DataFrame (5x5, 대각선 1) | 원본 상관행렬 |
| `e1[SENSORS].diff().corr()` | DataFrame (5x5) | 변화량 상관. 추세를 걷어낸 상관 |
| `a.corr(b)` | 스칼라 | 두 열 상관 |
| `corr.iloc[i, j]`, `corr.loc['s_2','s_4']` | 스칼라 | 상관행렬에서 한 칸 |
| `ax.imshow(mat.values, vmin=-1, vmax=1)` | 이미지 (그림 객체) | seaborn 없이 히트맵 |
| `fill_between`, `axvline`, `axvspan`, `axhline` | 그림에 얹는 것 | 변동성 띠, 변화점 선, 구간 색칠, 기준선 |

## 3. 조립 순서 (원본 흐름)

### A. 한 센서의 방향과 변동성 모양 ([2]\~[6])

```python
e1 = cm.loc[cm[UNIT] == 1].sort_values(CYCLE, kind="stable").reset_index(drop=True)  # DataFrame (정렬은 이미 정렬돼 있어도 함)
s3 = e1["s_3"]                                   # Series 192줄
d3 = s3.diff()                                   # Series, NaN 1개
(d3 > 0).sum()                                   # 스칼라 (올라간 회차 수)
ma20 = s3.rolling(window=20).mean()              # Series 192줄, NaN 19개
m = e1[c].rolling(20).mean().dropna()            # Series 173줄 (dropna 빼면 iloc[0]이 NaN)
"상승" if m.iloc[-1] > m.iloc[0] else "하강"       # 문자열
r = e1[c].rolling(20).std().dropna()             # Series 173줄
q = np.array_split(r.values, 4)                  # list (4개 배열)
ratio = q[3].mean() / q[0].mean()                # 스칼라
```

원본 결과: s_3 변동성 4분기/1분기 1.70(점증), s_11 2.74(급증), 나머지 셋은 1.2 아래로 거의 그대로. 추세는 s_7만 하강, 나머지 상승.

### B. 변동성이 커진 이유 가르기 ([10])

```python
rv = e1[c].rolling(20).std().dropna()            # Series (값의 이동표준편차)
rd = e1[c].diff().rolling(20).std().dropna()     # Series (변화량의 이동표준편차)
a_ = np.array_split(rv.values, 4)                # 4분기/1분기 비를 각각 계산
b_ = np.array_split(rd.values, 4)
# a_ > 1.2 and b_ > 1.2 -> "흔들림이 커졌다"
# a_ > 1.2 만         -> "추세가 급해졌다"
sl = e1["s_11"].diff(20).abs()                   # Series (창 안 기울기)
```

원본 결과: s_3는 1.70 / 2.18 (흔들림이 커졌다), s_11은 2.74 / 0.79 (추세가 급해졌다), 창 안 기울기는 4분기가 1분기의 5.8배.

### C. 변화점 찾기 ([11])

```python
rs11 = e1["s_11"].rolling(20).std()              # Series (NaN 19개 포함)
base = rs11.dropna().iloc[:50].mean()            # 스칼라 ('평소'. dropna를 먼저. 안 하면 NaN 19개가 섞임)
over = e1[CYCLE][rs11 > base * 2]                # Series (넘은 회차들)
cp = int(over.iloc[0])                           # 스칼라 (변화점 회차. 원본에서 170)
(over.diff().dropna() == 1).all()                # bool (끊김 없이 이어지나)
```

배수를 1.5\~3으로 바꿔도 처음 넘은 회차는 169\~173. 엔진 5대에서 변화점이 수명의 88.27\~88.54% 지점. 다섯 센서 중 s_11(170)과 s_3(181)만 걸림.

### D. 시각 표에서 주기 찾기 ([12] [13])

```python
ts = ts_raw.set_index(STAMP).sort_index()        # DataFrame (ts_raw는 parse_dates로 읽음)
pd.Series(ts.index).diff().value_counts()        # Series (간격 종류. 1시간 191개 하나뿐)
ts.resample("D").mean()                          # DataFrame 8줄
hm = ts.groupby(ts.index.hour)[c].mean()         # Series 24개
ts[c].autocorr(24)                               # 스칼라 (원본은 0.82~0.97로 높게 나옴. 함정)
r = (ts[c] - ts[c].rolling(24, center=True).mean()).dropna()   # Series 169줄 (잔차)
r.autocorr(24)                                   # 스칼라 (0 근처 -> 주기 없음)
hm = r.groupby(r.index.hour).mean()              # Series 24개
(hm.max() - hm.min()) / r.std()                  # 스칼라 (폭/표준편차. 주기 있는 사인파는 2.828, 이 데이터 1.08~1.57)
```

### E. 상관 ([15]\~[18])

```python
corr = e1[SENSORS].corr()                        # DataFrame 5x5
dcorr = e1[SENSORS].diff().corr()                # DataFrame 5x5 (변화량 상관)
corr.iloc[i, j]                                  # 스칼라
pairs = []                                       # 쌍을 만들 때 j는 i+1부터 (0부터면 25쌍)
for i in range(len(SENSORS)):
    for j in range(i + 1, len(SENSORS)):
        pairs.append((SENSORS[i], SENSORS[j], corr.iloc[i, j]))   # list of tuple (10쌍)
seg = e1.loc[e1[CYCLE] >= cp]                    # DataFrame (변화점 뒤 구간)
seg[a].corr(seg[b])                              # 스칼라
mid_seg = e1.loc[(e1[CYCLE] >= 100) & (e1[CYCLE] < 123)]   # DataFrame (음성대조: 같은 길이로 가운데 자르기)
```

### F. 엔진 5대 전수 ([19])

```python
engines = {u: cm.loc[cm[UNIT] == u].sort_values(CYCLE, kind="stable").reset_index(drop=True) for u in units}  # dict of DataFrame
summary = pd.DataFrame(rec)                      # DataFrame (25, 9) = 엔진 5 x 센서 5
(summary["변동성비"] > 2).sum()                   # 스칼라 (5. 전부 s_11)
```

## 4. 오류 없이 틀린 답이 나오는 함정

| 함정 | 증상 | 확인 방법 |
|---|---|---|
| 표준편차를 흔들림으로 읽음 (이동표준편차) | 값이 한 방향으로 급히 오르기만 해도 창 안에서 퍼져 커짐. s_11이 2.74배인데 변화량의 이동표준편차는 0.79배. 장난감: 표준편차 1.60 vs 1.47인데 인접 변화량은 2.86 vs 0.6 | `diff()` 후 `rolling().std()` 를 같이 |
| 자기상관을 주기로 읽음 | 추세만 있어도 lag 24 자기상관이 높음. 0,1,2,...,191 열은 1.0000, 추세+잡음은 0.9503. 실제 s_3 원본은 lag 24가 0.96 | 추세를 걷어낸 잔차로 재기. 잔차 lag 24는 0 근처 |
| 상관을 관계로 읽음 | 서로 무관한 잡음 둘에 같은 추세만 더해도 원본 상관 0.968, 변화량 상관 -0.0835. 센서 5개 10쌍이 전부 절댓값 0.8 이상이라 순위가 무의미 | 변화량 상관과 같이 적기. 둘 다 높은 쌍(s_2 - s_4, 0.7975)이 진짜 짝 |
| 변화점 앞뒤 상관 하락을 관계 붕괴로 읽음 | 변화점 뒤 23줄에서 0.3 넘게 떨어진 쌍이 7개. 그런데 변화점과 무관한 100\~122회차(같은 23줄)에서는 9개. 짧은 구간이면 추세 폭이 작아져 상관이 줄 뿐 | 같은 길이의 대조 구간(음성대조) |
| `rolling(20).mean()` 에 `dropna()` 를 빼고 `.iloc[0]` | `.iloc[0]`이 NaN. NaN과의 크기 비교는 항상 False라 판정이 전부 "하강" | `dropna()` 를 먼저 |
| 기준(평소)을 구할 때 `dropna()` 빠짐 | `iloc[:50]`에 NaN 19개가 섞여 평균이 조용히 달라짐 | `valid = rs11.dropna()` 후 슬라이스 |
| 기준을 전체 평균으로 만듦 | 후반이 커지는 데이터에서 기준도 같이 커져 뒤쪽이 덜 걸림. 변화점이 3회차 늦은 173(20곳) vs 170 | 기준은 '정상이라고 보는' 앞 구간으로 |
| 변동성 띠(평균 +- 2 표준편차) | 흔들림이 커지면 띠도 넓어져 정작 이상한 구간에서 기준이 느슨해짐. 띠 안 점은 88.4%(173개 중 153개)이지 95%가 아님 | 띠 안 비율을 직접 세기. 분모는 192가 아니라 173 |
| `idxmax()` 로 처음 넘은 자리를 찾는데 넘은 게 없음 | 오류 없이 0이 나와 "1번째"로 찍힘 (창 100짜리 계단에서 -50칸) | True가 있는지 먼저 |
| `iloc[19]` 대신 `iloc[20]` | 창 20의 첫 값은 `iloc[19]`. 한 칸 밀린 값을 봄 | 손 계산과 비교 |
| `center=True` 로 만든 열을 예측에 사용 | 미래 값이 섞임(누수). 예측용 열에는 쓰지 않음 | 17단원 주제 |
| `min_periods=1` 또는 5 | NaN은 줄지만 앞쪽 몇 줄은 개수 다른 평균 | 개수 확인 |
| 창을 크게 잡음 | 인접 변화량 90%까지 줄지만 창 50이면 49줄(25.5%) 못 쓰고 변화를 25칸 늦게 앎, 양 끝이 깎여 최댓값이 사라짐. 창은 약 절반만큼 늦음 | 창 크기를 적어서 보고 |
| 창 크기를 바꿔 판정이 뒤집히는지 안 봄 | 5 센서 x 5 창 = 25칸이 모두 같으면 믿을 만함 | 창을 여러 개로 |
| 일별 평균만 보고 주기 없음 판정 | 하루 안의 주기는 하루 평균에 지워짐 | 시간대별로 |
| 요일 주기를 8일치로 판정 | 요일마다 하루씩(월요일만 이틀)이고 24시간 창이 느린 변화도 걷어냄. "요일 주기는 판정 못 함"이 맞는 문장 | 데이터 길이 확인 |
| 6곳으로 한 결론 | 12단원 [18]의 "급변 6곳 중 5곳이 전반"은 191곳 중 3.1%만 쓴 것. 191개 전부로 재면 후반/전반 0.868배, 회차와의 상관 -0.0167 | 전부 쓰는 방법 세 가지 |
| 범위를 안 적은 문장 | 같은 엔진 1의 s_11인데 20_ 표는 변동성비 0.95배, 21_ 표는 2.74배. "s_11은 변동성이 안 변한다"는 20_ 표에서만 맞음 | 어느 표, 어느 엔진인지 적기 |
| 히트맵 `vmin`/`vmax` 안 고정 | 변화량 상관 -0.07이 가장 진한 파랑으로 칠해져 -0.96과 같은 색. 그림만 보면 강한 음의 상관으로 읽힘 | `vmin=-1, vmax=1` |
| 센서별 급변 개수를 나란히 비교 | 기준선이 센서마다 달라 개수를 바로 비교 못 함 | 같은 자(17단원) |
| pandas `.std()` 와 `np.std()` | pandas는 n-1, numpy 기본은 n으로 나눠 값이 다름 | 같은 도구끼리 비교 |
| 변화점을 고장 시작으로 보고 | 말할 수 있는 건 "이동표준편차가 앞 50개 평균의 2배를 170회차에서 처음 넘었고 192회차까지 이어졌다"까지. 창 20은 변화를 10칸쯤 늦게 앎 | 사실과 해석 구분 |
| 엔진 5대 변화점으로 "남은 수명을 안다" | 수명을 미리 알고 비율을 구했고, 헛경보는 안 셌음(20단원) | 범위와 조건까지만 |

## 5. 이 단원 한 줄 정리

값이 오르는 것(이동평균), 퍼지는 것(이동표준편차), 흔들리는 것(변화량의 이동표준편차)은 서로 다른 신호이고, 자기상관과 상관은 추세부터 걷어낸 뒤(`diff`, 잔차) 같은 길이의 대조 구간으로 확인해야 뜻이 맞다.
