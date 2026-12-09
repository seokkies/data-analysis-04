# 16단원 시계열 종합 실습

원본: source/학생배포_12-22단원/16_시계열_종합실습.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 새 도구는 거의 없다. 12\~15단원 도구를 엔진 자료 하나에 처음부터 끝까지 이어 붙여 정비 리포트 한 장을 만든다.
- 네 단계. STEP 1 데이터 준비 [1]\~[5], STEP 2 추세·변동성 [6]\~[8], STEP 3 상관·이상 구간 [9]\~[11], STEP 4 리포트 [12] [13].
- 반복 주제는 "숫자를 읽기 전에 기준이 어디인지 확인한다". 앞 절반의 이상 3건은 고장 신호가 아니라 전체 평균과 먼 갓 나온 엔진이고, 같은 8곳이어도 고정 임계선과 이동 밴드는 다른 것을 묻는다.
- 데이터: 24_ 표(1042행 26열, 엔진 5대, 길이 154\~287, 엔진 4는 230줄. 15단원 표에서는 223줄이었다). 엔진 1에 시각을 입힌 표 ts(192행 9열), ts에서 줄 8개를 지우고 칸 15개를 비운 표 miss(184행). 열 이름은 `unit_nr`, `time_cycles`, `setting_1~3`, `s_1~s_21`. 엔진 2는 287줄. 12·13·15단원 표와 이름만 비슷한 또 다른 표다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `[c for c in df.columns if c.startswith("s_")]` | list (센서 열 이름) | 열 이름 목록을 코드로 만들기 |
| `df.loc[df["unit_nr"] == 1, "time_cycles"].max()` | 스칼라 (엔진 1의 마지막 사이클) | RUL = 마지막 사이클 - 지금 사이클 |
| `e2[sc].std()` | Series (센서 21개의 표준편차) | 죽은 센서 거르기 |
| `stds[stds <= 0.01]` | Series (조건을 만족한 센서만) | 죽은 센서 / 살아있는 센서 나누기 |
| `dead.idxmax()`, `alive.idxmin()` | 스칼라 (센서 이름) | 경계 양쪽의 가장 가까운 센서 |
| `e2[alive.index].corrwith(e2["time_cycles"])` | Series (센서마다 사이클과의 상관) | 살아있는 센서가 시간 따라 움직이는지 |
| `ts.resample("6h").mean()` | DataFrame (32줄) | 6시간 묶음 |
| `(ts.index - ts.index[0]) // pd.Timedelta("1h") + 1` | Index (몇 번째 시간) | 시각을 사이클 번호로 되돌리기 |
| `miss.sort_index().asfreq("1h")` | DataFrame (192줄, 빠진 줄은 NaN) | 격자에 올려 빈 칸 드러내기 |
| `grid.index.difference(miss.index)` | DatetimeIndex (8개) | 통째로 없던 시각 |
| `clean.equals(grid.interpolate())` | 스칼라 bool | 두 방법의 결과가 같은지 |
| `(clean - truth).abs()[filled]` | DataFrame (같은 모양, filled가 False인 칸은 NaN) | 채운 칸만 오차 보기. filled는 bool DataFrame |
| `err_i.mean()` | Series (센서별 평균 오차. NaN은 무시) | 센서마다 비교 |
| `err_i.max().idxmax()`, `err_i[col].idxmax()` | 스칼라 (센서 이름 / 시각) | 가장 크게 틀린 칸 찾기 |
| `(err_i < err_f).sum().sum()` | 스칼라 (열별 합의 합) | 어느 방법이 더 가까웠던 칸 수 |
| `e2["s_11"].rolling(w).mean()` | Series (앞 w-1개 NaN) | 이동평균 여러 창 |
| `rstd = e2["s_11"].rolling(20).std()` | Series | 흔들림. `rstd[seg.index]`로 구간마다 |
| `pd.Series(means).diff().tolist()[1:]` | list (구간마다 오른 폭. NaN 하나 버림) | 구간별 평균 상승폭 |
| `(e2[zc] - e2[zc].mean()) / e2[zc].std()` | DataFrame (열마다 Z-score) | 센서끼리 같은 눈금 |
| `z.abs() > 2` | bool DataFrame | 평균에서 2 표준편차 이상 벗어난 칸 |
| `(z.abs() > 2).sum(axis=1)` | Series (줄마다 개수) | 사이클마다 이상 센서 수 (axis=0이면 센서마다) |
| `flag >= 2` | bool Series | 2개 이상 겹친 사이클. `.sum()`은 스칼라 |
| `ef.iloc[:half].any(axis=1)` | bool Series | 앞 절반에서 한 센서라도 넘은 줄 |
| `early_rows[early_rows].index` | Index (True인 줄의 라벨) | 걸린 줄 번호 꺼내기 |
| `ma.shift(1) + 2 * sd.shift(1)` | Series (어제까지 20개로 만든 밴드) | 지금 값을 기준에 안 넣기 |
| `z[after].mean()` | Series (센서 6개. + 오른 쪽, - 내린 쪽) | 이후 구간의 방향 |
| `corr.abs().where(off).min().min()` | 스칼라 (대각선 뺀 최솟값) | `.min()`을 두 번: 열별 -> 전체 |
| `def scan_engine(table, unit)` -> `return {...}` | dict (요약 한 줄) | 같은 흐름을 엔진마다 |
| `pd.DataFrame([scan_engine(df, u) for u in ...])` | DataFrame (엔진당 한 줄) | 엔진 5대 한 표로 |

## 3. 조립 순서 (원본 흐름)

### A. STEP 1 데이터 준비 ([1]\~[5])

```python
df = pd.read_csv(CM, encoding="utf-8-sig")                # DataFrame (1042, 26)
e1_end = df.loc[df["unit_nr"] == 1, "time_cycles"].max()   # 스칼라 192
e1_end - 100                                               # 스칼라 92 (RUL = 마지막 - 지금)
e2 = df[df["unit_nr"] == 2].reset_index(drop=True)        # DataFrame (287줄)
sc = [f"s_{i}" for i in range(1, 22)]                     # list
stds = e2[sc].std()                                       # Series 21개
dead = stds[stds <= 0.01]                                 # Series 7개 (표준편차 딱 0은 6개, s_6만 0.000964)
alive = stds[stds > 0.01]                                 # Series 14개 (기준을 0.001, 0.05로 바꿔도 14개)
```

시각을 입히고 빠진 줄을 채운다.

```python
ts = pd.read_csv(TS, encoding="utf-8-sig")                # DataFrame
ts["timestamp"] = pd.to_datetime(ts["timestamp"])         # (열 대입)
ts = ts.set_index("timestamp")                            # DataFrame (DatetimeIndex)
miss = pd.read_csv(MISS, encoding="utf-8-sig")            # DataFrame (184줄)
miss["timestamp"] = pd.to_datetime(miss["timestamp"])     # (열 대입)
miss = miss.set_index("timestamp")                        # DataFrame
grid = miss.sort_index().asfreq("1h")                     # DataFrame 192줄. 빈 칸 79 (원래 15 + 빠진 줄 8 x 센서 8 = 64)
clean = miss.interpolate().sort_index().asfreq("1h").interpolate()   # DataFrame 192줄, 결측 0
```

순서는 정렬 -> 격자 -> 채우기. 이 파일은 격자 먼저 보간 한 번 해도 결과가 같다(`clean.equals(grid.interpolate())` True). 이미 시간순이고 빈 칸이 빠진 줄 바로 옆에 없기 때문이다.

채점. truth는 완전 파일이라 참값이다.

```python
truth = ts                                          # DataFrame
filled = grid.isna()                                # bool DataFrame (True 79칸)
err_i = (clean - truth).abs()[filled]               # DataFrame (보간 오차. 채운 칸 밖은 NaN)
err_f = (grid.ffill() - truth).abs()[filled]        # DataFrame (앞 값 복사 오차)
int((err_i < err_f).sum().sum())                    # 스칼라 49 (앞 값은 30칸에서 더 가까움)
```

### B. STEP 2 추세와 변동성 ([6]\~[8])

```python
for w in (5, 10, 20):
    e2[f"ma{w}"] = e2["s_11"].rolling(w).mean()     # (열 대입) Series
rstd = e2["s_11"].rolling(20).std()                 # Series
rstd.iloc[-40:].mean() / rstd.iloc[19:59].mean()    # 스칼라 1.13 (흔들림은 거의 평평)
z = (e2[zc] - e2[zc].mean()) / e2[zc].std()         # DataFrame (s_11 z 범위 -1.74 ~ 2.35)
d = e2["s_11"].diff()                               # Series
thr = d.abs().mean() + 3 * d.abs().std()            # 스칼라
jump = d.abs() > thr                                # bool Series (3배: 1곳, 2배: 12곳)
ma = e2["s_11"].rolling(20).mean()                  # Series
sd = e2["s_11"].rolling(20).std()                   # Series
over = e2["s_11"] > ma + 2 * sd                     # bool Series (8곳)
over_prev = e2["s_11"] > ma.shift(1) + 2 * sd.shift(1)   # bool Series (어제까지 20개로: 15곳)
```

### C. STEP 3 상관과 합의 ([9]\~[11])

```python
core = ["s_2", "s_4", "s_7", "s_11", "s_15", "s_21"]   # list
corr = e2[core].corr()                                 # DataFrame 6x6
dcorr = e2[core].diff().corr()                         # DataFrame 6x6 (s_2-s_15: 0.9 -> 0.08)
z = (e2[core] - e2[core].mean()) / e2[core].std()      # DataFrame (이 단계에서 z를 다시 만듦)
flag = (z.abs() > 2).sum(axis=1)                       # Series (사이클마다 이상 센서 수)
e2.loc[flag >= 2, "time_cycles"].tolist()              # list (9곳, 전부 262~287)
ef = z.abs() > 2                                       # bool DataFrame
half = len(e2) // 2                                    # 스칼라 143
early_rows = ef.iloc[:half].any(axis=1)                # bool Series
int(ef.iloc[:half].sum().sum())                        # 스칼라 3 (앞 절반) vs ef.iloc[half:] 36
```

앞 절반 3건은 전부 s_7 z > +2, 사이클 5, 10, 14. 새 엔진일 때 s_7이 높은 것이다.

### D. STEP 4 리포트와 엔진 5대 ([12] [13])

```python
first2 = int(cyc[flag >= 2].min())              # 스칼라 (처음 2개 이상 겹친 사이클)
lean = z[after].mean()                          # Series (센서 6개, 부호가 방향)
compare = pd.DataFrame({"앞 절반 평균": e2.loc[: half - 1, core].mean(),
                        f"{first2} 이후 평균": e2.loc[after, core].mean()})   # DataFrame (6줄 x 2열)

def scan_engine(table, unit):
    e = table[table["unit_nr"] == unit].reset_index(drop=True)   # DataFrame
    hits = ((e[core] - e[core].mean()) / e[core].std()).abs() > 2   # bool DataFrame
    count = hits.sum(axis=1)                                         # Series
    ...
    return {"엔진": unit, ...}                                       # dict

summary = pd.DataFrame([scan_engine(df, u) for u in sorted(df["unit_nr"].unique())])   # DataFrame 5줄
```

다섯 대 모두 "2개 이상 겹침"이 수명의 89.6\~95.2% 지점에서 처음 나오고, 그때 RUL은 10\~25사이클.

## 4. 오류 없이 틀린 답이 나오는 함정

| 함정 | 증상 | 확인 방법 |
|---|---|---|
| 죽은 센서를 `std == 0` 으로 거름 | 7개 중 6개만 걸리고 s_6(0.000964)은 남음. 기준 0.01은 죽은 쪽 최대 0.000964와 살아있는 쪽 최소 0.0554 사이의 틈 안에 있어 안전 | 기준을 0.001, 0.05로 바꿔 보기. 단위가 작은 센서가 섞이면 기준 재확인 |
| 가상 시각을 실제 시각으로 읽음 | 1사이클 = 1시간은 가정해 붙인 가상 시각. 교재 예시는 2024-01-01인데 이 파일은 2025-03-01 시작 | 파일 머리의 설명 |
| 결측을 칸 안의 빈 칸 15개로만 셈 | 줄 8개가 통째로 없었음. 격자에 올려야 79칸이 보임(15 + 8 x 8 = 79) | 격자에 올린 직후 `isna().sum().sum()` |
| 채운 값을 참값으로 취급 | 79칸 중 보간이 49칸, 앞 값이 30칸에서 더 가까움(12단원 5칸은 판정하기엔 적었음). 가장 크게 틀린 칸은 s_4 사이클 35(참값 1413.46이 앞 1391.81, 뒤 1405.99보다 튐) | 앞뒤만 보는 채우기는 튄 값을 모른다 |
| 채우기 순서 | 정렬 -> 격자 -> 채우기. 이 파일은 우연히 같지만 빈 칸이 빠진 줄 바로 옆에 있으면 격자 전에 채울 때 값이 달라짐 | `equals` 로 확인 |
| "고장이 가까우면 출렁임이 커진다"를 전제 | s_11 흔들림은 처음 40개 vs 마지막 40개가 1.13배뿐(네 구간 0.185\~0.223). 대신 평균 오름폭이 구간마다 커짐(0.369 -> 0.603 -> 0.766) | 이동표준편차와 이동평균을 둘 다 |
| 급변 배수를 정해진 값으로 착각 | 2배는 12곳, 3배는 1곳. 배수는 "놓치면 더 손해인 쪽"으로 | 개수와 배수를 같이 적기 |
| 밴드에 지금 값을 넣음 | 튄 값이 자기 기준을 끌어올려 덜 잡힘. 8곳이 어제까지 20개로 만들면 15곳 | 기준을 어떻게 만들었는지 같이 적기 |
| z 절댓값 3을 이상 기준으로 | 이 엔진은 3을 넘는 칸이 0. 곧게 오르기만 하는 가짜 선도 z가 -1.72 \~ 1.72. 추세만으로 2 근처까지 감 | 데이터 모양을 보고 기준 정하기 |
| 고정 임계선과 이동 밴드를 같은 것으로 | s_11에서 둘 다 8곳인데 겹치는 건 3곳. 고정 임계선은 250 이후 끝에만(쌓인 열화), 밴드는 59부터 수명 내내(갑작스러운 변화) | 묻는 것이 다름 |
| 앞 절반의 이상 3건을 "정상 구간 이상"으로 | 고장 신호가 아니라 전체 평균에서 먼 새 엔진 3줄(s_7, 사이클 5·10·14). 기준을 전체 평균으로 잡은 탓. 뒤 절반 36건도 249사이클(RUL 38)부터 | 걸린 사이클 번호를 꺼내 보기. 정상 구간 기준은 17단원 |
| 상관 0.9를 "따라 움직임"으로 | 변화량 상관은 s_2-s_15가 0.08, 가장 강한 쌍도 0.19. 둘 다 수명 내내 한쪽으로 기운 것 | 변화량 상관을 같이 |
| 부호 | 교재의 "1에 가까우면 반대 방향"은 -1이 맞음 | 값의 부호 |
| 교재 예시 문장을 그대로 인용 | "s_4가 150사이클부터 2 초과"는 149에 한 번, 그다음 171·185·186·192. "4개 동시"는 192 한 곳. 표준화 범위 표는 빼기 누락 | 예시도 숫자로 확인 |
| 표준편차 기준 0.01이 모든 센서에 같은 무게라고 가정 | 센서 눈금에 따라 무게가 다름 (s_15는 값 8 근처에서 0.0554, s_8·s_13은 값 2388 근처에서 0.37·0.34) | 값이 아주 작은 센서가 섞이면 재확인 |
| 리포트에서 해석을 확정처럼 씀 | ④ 권장 조치는 "의심됩니다·권장합니다". 고장 확정이 아님. 숫자는 손으로 옮기지 않고 계산값으로 채움 | 사실 줄과 해석 줄 구분 |
| 수명 비율로 "남은 수명을 안다" | 처음 겹친 시점 RUL 10\~25는 수명을 알고 구한 값 | 범위와 조건까지 |

## 5. 이 단원 한 줄 정리

준비(죽은 센서 빼기, 격자에 올려 빈 칸 채우기) -> 추세·변동성 -> 표준화로 센서 합의 -> 리포트 순으로 잇되, 모든 숫자에 기준(평균, 밴드, 배수, 구간)을 붙이고 채운 값은 참값이 아님을 적는다.
