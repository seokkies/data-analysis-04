# 14단원 리샘플링과 시점 결측

원본: source/학생배포_12-22단원/14_리샘플링과_시점결측.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 거의 10초마다 들어온 기록(시각이 눈금에서 조금씩 어긋남)을 10초 격자에 올리고, 드러난 빈 칸을 채운다. 순서는 간격 재기 -> 격자에 올리기 -> 빈 칸 확인 -> 채우기.
- 12단원 표는 기록이 전부 정각이라 asfreq가 원본을 그대로 올렸다. 여기서는 시각이 어긋나 asfreq와 resample 결과가 달라지고, 그 차이가 이 단원의 중심이다.
- 데이터: 열처리 설비 한 대의 33분 기록(188줄, 2024-03-01 09:00:00 ~ 09:33:10). 열은 timestamp, 설비(전부 1), 제어출력(0.35~0.8), 소입로온도. 단위와 정상 범위는 파일에 없다. 원본 표의 빈 칸은 0개다. 빈 칸은 칸 안이 아니라 줄과 줄 사이에 숨어 있고, 격자에 올리면 드러난다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `pd.to_datetime(열)` -> `.set_index(STAMP)` -> `.sort_index()` | Series -> DataFrame -> DataFrame | 시간 인덱스 만드는 세 단계. 이 순서 그대로 |
| `df[SENSORS]` (SENSORS는 리스트) | DataFrame | 열 두 개 한 번에 |
| `df[[POWER]]` (이중 대괄호) | DataFrame (열 하나짜리 표) | join/rename처럼 표가 필요할 때 |
| `df[POWER]` | Series | 열 하나. 값 계산용 |
| `pd.Series(df.index).diff(6)` | Series (Timedelta, 6줄 전과의 차이) | "값 6개"가 실제 몇 초인지 |
| `df.index.to_series().diff().dt.total_seconds()` | Series (float, 인덱스는 시각) | 간격을 초 단위 숫자로 |
| `gaps.value_counts().sort_index()` | Series (간격 종류별 개수) | 기준 주기(가장 흔한 간격) 정하기 |
| `gaps.idxmax()` | 스칼라 (Timestamp. 가장 큰 간격이 끝나는 시각) | diff가 `지금 - 윗줄`이라 끝나는 시각을 줌 |
| `df[SENSORS].asfreq("10s")` | DataFrame (200줄, 눈금에 딱 맞는 원본만 올림) | 격자에 올려 빈 칸 드러내기 |
| `df[SENSORS].asfreq("10s", method="ffill")` | DataFrame | 올리면서 앞 값 복사. 정렬 안 한 표면 ValueError |
| `df[SENSORS].resample("10s").mean()` | DataFrame | 눈금 칸 안의 원본을 평균. 어긋난 원본도 씀 |
| `df[SENSORS].resample("1min").mean()` | DataFrame | 듬성하게 만들 때(다운샘플링) |
| `a.join(r)` | DataFrame (인덱스 기준으로 이어 붙임) | asfreq와 resample 결과 나란히 |
| `norm.isna().sum()` / `.mean() * 100` | Series (열별 개수 / 비율) | 빈 칸 개수·비율 |
| `norm[norm[POWER].isna()].index` | DatetimeIndex | 빈 시각 목록 |
| `(isna != isna.shift()).cumsum()` | Series (정수, 묶음 번호) | 연속된 빈 칸 묶음 번호 붙이기 |
| `isna.groupby(groups).sum()` | Series (묶음별 True 개수) | 묶음별 길이. `.max()`가 가장 긴 연속 결측 |
| `s.dropna()` | 줄이 줄어든 같은 타입 | 시계열에서는 간격이 깨져 쓰지 않음 |
| `s.ffill()` / `s.bfill()` | Series (길이 그대로) | 앞 값 / 뒤 값 복사. ffill은 맨 앞 NaN, bfill은 맨 뒤 NaN을 못 채움 |
| `s.interpolate()` | Series | 선형 보간(칸 기준). 격자 위에서는 time과 같음 |
| `s.interpolate(method="time")` | Series | 시각 기준 보간. 간격이 불규칙할 때 정확 |
| `s.interpolate(limit=2)` | Series | 구간마다 앞에서부터 2칸까지만 채움 |
| `s.rolling(window=6, min_periods=1).mean()` | Series | 추세선. 첫 칸이 원본 1개짜리 평균 |
| `norm.interpolate(method="time")` | DataFrame | 열 두 개를 한 번에 채움 |
| `def preprocess(path, freq="10s")` -> `return clean` | DataFrame (return을 빼면 None) | 전처리 단계를 함수 하나로 |

## 3. 조립 순서 (원본 흐름)

### A. 시간 인덱스 ([1])

```python
raw = pd.read_csv(HEAT, encoding="utf-8-sig")        # DataFrame (188, 4)
unsorted = raw.copy()                                 # DataFrame
unsorted[STAMP] = pd.to_datetime(unsorted[STAMP])     # (열 대입) STEP 1 글자 -> 시간
unsorted = unsorted.set_index(STAMP)                  # DataFrame  STEP 2 시간 열 -> 인덱스
df = unsorted.sort_index()                            # DataFrame  STEP 3 시간순 정렬
df.index.is_monotonic_increasing                      # 스칼라 bool (정렬 전 False -> 후 True)
```

파일에는 38번 줄이 09:06:45, 39번 줄이 09:06:40이다. 시간이 거꾸로 간다. 이 표의 df.index.freq는 None (pandas가 몇 초 간격인지 모름).

### B. 간격 진단 ([3] [4])

```python
gaps = df.index.to_series().diff().dt.total_seconds()   # Series (초). 첫 줄 NaN
gaps.value_counts().sort_index()                          # Series. 10초가 169개 (187개 중)
odd = gaps[(gaps != 10) & (gaps < 20)]                    # Series (10초에서 조금 어긋난 간격 11개)
end = gaps.idxmax()                                       # 스칼라 (80초 공백이 끝나는 09:11:10)
end - pd.Timedelta(seconds=gaps.max())                    # 스칼라 Timestamp (공백 시작 09:09:50)
```

20초 5개는 기록을 하나 건너뛴 자리, 80초 1개는 통째로 빈 공백.

### C. 격자에 올리기 ([5] [6] [8])

```python
norm = df[SENSORS].asfreq("10s")                  # DataFrame (200, 2). 두 열 모두 NaN 22칸
a = df[[POWER]].asfreq("10s")                     # DataFrame (열 하나). 빈 칸 22
r = df[[POWER]].resample("10s").mean()            # DataFrame (열 하나). 빈 칸 16
a["asfreq"].notna().sum()                         # 스칼라 (178. 188개 중 10개를 버림)
down = df[[POWER]].resample("1min").mean()        # DataFrame (34줄, 빈 칸 1)
a1 = df[[POWER]].asfreq("1min")                   # DataFrame (34줄, 빈 칸 5, 쓴 원본 29개)
```

asfreq는 눈금에 딱 맞는 원본만 올리고 나머지는 버린다. resample은 눈금 칸 안의 원본을 평균한다. 09:05대는 원본이 :11 :18 :35 :42 :49에 있어서 asfreq는 6칸 전부 NaN, resample은 3칸에 값이 있다.

### D. 빈 칸 확인 ([7] [9])

```python
norm.isna().sum().to_dict()                       # dict (열별 개수)
(norm.isna().mean() * 100).round(1).to_dict()     # dict (비율. 11.0%)
(norm[POWER].isna() == norm[TEMP].isna()).all()   # 스칼라 bool (두 센서가 같은 자리에서 빔)
isna = norm[POWER].isna()                         # bool Series
groups = (isna != isna.shift()).cumsum()          # Series (묶음 번호)
int(isna.groupby(groups).sum().max())             # 스칼라 (가장 긴 연속 결측 10칸)
```

연속 결측 묶음 값: 10칸, 7칸, 한 칸짜리 다섯 곳. 10칸 구간 안에 원본이 9개 있었고(asfreq가 버림), resample로는 4칸만 빈다. 진짜 공백은 7칸(09:10:00~09:11:00)이다.

### E. 채우기 ([10]~[13])

```python
dropped = norm.dropna()                           # DataFrame 178줄. 간격이 다시 들쭉날쭉 (110초 공백 새로 생김)
norm[POWER].ffill()                               # Series (NaN 0)
norm[POWER].ffill().bfill()                       # Series (양 끝까지 채움. 작은 예에서 차이 확인)
lin = norm[POWER].interpolate()                   # Series (선형)
tim = norm[POWER].interpolate(method="time")      # Series (시간)
(lin != tim).sum()                                # 스칼라 (0. 격자 위라 칸 간격이 모두 10초)
norm[POWER].interpolate(limit=2).isna().sum()     # 스칼라 (13 = 10칸 구간에서 8 + 7칸 구간에서 5)
restored = norm.interpolate(method="time")        # DataFrame (200, 2), NaN 0
```

작은 예: `pd.Series([10, NaN, 40], index=[09:00:00, 09:00:10, 09:01:00])`에서 선형은 25, 시간은 10 + 30 x 10/60 = 15.

### F. 순서와 함수 ([15] [16])

```python
interp_first = df[SENSORS].interpolate(method="time").asfreq("10s")   # DataFrame. 빈 칸 22 그대로
grid_first = df[SENSORS].asfreq("10s").interpolate(method="time")     # DataFrame. 빈 칸 0
ready = preprocess(HEAT)                                              # DataFrame (200, 2)
for freq in ["10s", "30s", "1min"]:
    n = df[[POWER]].asfreq(freq)                                      # asfreq는 30초 58개, 1분 29개만 씀
    rs = df[[POWER]].resample(freq).mean()                            # resample은 결측 2개, 1개
```

순서는 정규화(격자) -> 결측 확인 -> 채우기. 빈 칸은 격자를 깐 다음에야 생기므로 보간을 먼저 하면 할 일이 없다.

### G. 판단과 점검 ([17] [18])

```python
trend = clean.rolling(window=6, min_periods=1).mean()   # Series
final = trend.iloc[-1]                                  # 스칼라 (0.8)
change = trend.iloc[-1] - trend.iloc[0]                 # 스칼라 (0.374)
ready.index.to_series().diff().dt.total_seconds().value_counts()   # Series (10초 199개 하나뿐)
ready.isna().sum().to_dict()                            # dict (남은 NaN)
```

판단 기준 0.55, 0.1, 0.05는 연습용 예시. 리포트에 추정 비율(11.0%)과 3칸 이상 이어서 채운 구간(7칸, 10칸)을 같이 적는다.

## 4. 오류 없이 틀린 답이 나오는 함정

| 함정 | 증상 | 확인 방법 |
|---|---|---|
| `sort_index()` 를 빼먹음 | 파일 안에서 시간이 거꾸로(09:06:45 다음 09:06:40). 정렬 안 한 표에 `asfreq("10s")`만 하면 에러 없이 돔. `method="ffill"`을 붙이면 ValueError | `is_monotonic_increasing` |
| 간격이 일정하다고 믿고 `rolling(6)` = 1분이라 가정 | 값 6개가 1분인 경우는 182번 중 129번. 짧으면 46초, 길면 2분 10초 | `diff(6)` 의 min, max |
| 가장 긴 빈 칸을 가장 긴 공백으로 읽음 | 10칸 안에 원본 9개. 센서는 살아 있었고 asfreq가 어긋난 시각을 버린 것. 진짜 공백은 7칸 | 묶음 안의 원본 개수. resample 빈 칸과 비교 |
| `asfreq` 를 원본 보존이라고 믿음 | 눈금에 딱 맞는 원본만 보존. 188개 중 178개만 올리고 10개 버림. NaN 22 vs resample 16 | `notna().sum()` 과 `len(df)` 비교 |
| 듬성하게 만들 때 `asfreq` | 1분은 188개 중 29개만, 30초는 58개만 씀 (resample은 빈 칸 1개, 2개) | 듬성하게는 resample, 촘촘하게는 asfreq |
| `dropna()` | 빈 칸 0이 되지만 간격이 다시 들쭉날쭉. 10칸 묶음을 지워 원본에 없던 110초 공백이 새로 생김(원본 최대 80초) | 지운 뒤 간격 다시 재기 |
| 전체 평균으로 채우기 | 공백 앞뒤가 0.404, 0.43인데 0.618이 끼어듦 | 옆 시점 값을 단서로 |
| `ffill` 로 긴 공백 채우기 | 80초 공백 7칸이 전부 0.404인 평평한 계단. 실제 오름이 공백이 끝나는 09:11:10에서 한꺼번에 일어난 것처럼 보임 | 채운 구간을 따로 적기 |
| `ffill` 만 또는 `bfill` 만 | ffill은 맨 앞 NaN을, bfill은 맨 뒤 NaN을 못 채움 (이 표는 양 끝에 값이 있어 0) | `ffill().bfill()` |
| 선형 `interpolate()` 를 불규칙 간격에 사용 | 칸만 보고 시각을 안 봄. 작은 예 25 vs 15. 이 표는 격자 위라 차이 0칸이어서 안 드러남 | 불규칙이면 `method="time"` |
| `limit=2` 의 오해 | "2칸보다 긴 구간은 건너뜀"이 아니라 구간마다 앞에서부터 2칸까지만 채움. 13칸 남음(8+5). `limit_direction="both"` 면 9칸 남음 | 묶음별 남은 칸 세기 |
| 보간 먼저, 격자 나중 | 188줄엔 빈 칸이 없어 보간이 할 일이 없고 격자를 깐 뒤 NaN 22가 그대로 남음 | 격자 -> 결측 확인 -> 채우기 |
| 보간한 값을 측정값처럼 보고 | 10칸 구간은 직선(위 칸에서 거의 평평)이지만 원본은 위아래로 움직였음. 빨간 점은 추정값 | 추정 비율 11.0%와 3칸 이상 이어서 채운 구간을 같이 적기 |
| `rolling(..., min_periods=1)` | 추세 첫 값이 원본 첫 값 0.426과 같음(1개짜리 평균) | 첫 칸은 평균이 아님을 기억 |
| `preprocess` 에서 `return clean` 을 빼먹음 | 에러 없이 None을 돌려받음. 열 이름이 하드코딩되어 세 열 중 하나라도 없으면 KeyError | 돌려받은 표 shape 확인 |
| 판정 기준을 데이터가 준 것으로 착각 | 0.55, 0.1, 0.05는 연습용. 실제 기준은 현장에서 정함 | 기준을 적어서 보고 |

## 5. 이 단원 한 줄 정리

시각이 눈금에서 어긋난 기록은 asfreq로 올리면 원본을 버리니, 촘촘히 할 땐 asfreq, 듬성히 할 땐 resample을 쓰고, 격자를 깐 뒤(`asfreq`) 빈 칸을 세고(`isna`) 채우며(`interpolate(method="time")`) 채운 비율과 구간을 같이 적는다.
