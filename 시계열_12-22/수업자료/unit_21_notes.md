# 21단원 정비 판단과 RUL 통합 분석

원본: source/학생배포_12-22단원/21_정비판단과_RUL통합분석.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 18\~20단원의 결과를 정비 판단으로 옮긴다. 소리 표(220줄, 설비 M01\~M06)는 IsolationForest로 이상을 찾고, 엔진 표(5419줄, 30대)는 RandomForest로 "곧 고장"을 맞히고, 두 결과를 합쳐 "최우선 점검·관찰 대상·정상 운영"으로 번역한다.
- 새로 하는 일은 "곧 고장인가"(분류) 대신 "몇 사이클 남았나"를 숫자로 맞히는 RUL 회귀다. LinearRegression으로 맞히고 MAE·RMSE·r2로 채점한 뒤, pd.cut으로 RUL을 등급(즉시정비·계획정비·정상운영)으로 접어 엔진 30대의 스냅샷 리포트를 만든다.
- 가져갈 결론 둘. "MAE만큼 여유를 두면 안전하다"는 말은 틀렸고(그 안에 드는 예측은 59.6%뿐), 교재의 스냅샷 30줄은 새 엔진이 아니라 학습 표 안의 줄이다.
- 아래 숫자는 노트를 만들며 원본을 다시 돌려 얻은 값이다. 랜덤포레스트·IsolationForest 숫자는 환경에 따라 한두 건 달라질 수 있다(원본 화면은 숲의 헛맞춤 25·정확도 96.1%, 내 환경은 27·96.0%). LinearRegression 숫자는 같다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `np.where(raw == -1, 1, 0)` | ndarray 0/1 | IsolationForest의 -1/1을 1(이상)/0으로. 열로 대입 |
| `pd.crosstab(sound["label"], sound["anomaly"])` | DataFrame 2x2 | 정답 대 판정 |
| `sound[FEATURES].quantile(0.10)` | Series (열별 경계값) | 열마다 "아래 10%" 기준 |
| `(sound[FEATURES] > top_25).all(axis=1)` | Series bool | 세 특징이 모두 경계 위인 줄 |
| `sound.groupby("machine_id")["anomaly"].agg(["sum", "count"])` | DataFrame (설비 6 x 2열) | 설비별 이상 판정 수·녹음 수 |
| `per_machine["sum"].idxmax()` | 스칼라 ('M03' 같은 인덱스 이름) | 이상이 가장 많은 설비 |
| `flagged.loc[flagged["rms"].idxmax()]` | Series (한 줄) | 가장 시끄러운 이상 줄 한 행 |
| `engines.groupby("unit_id")["cycle"].max()` | Series (30,) | 엔진별 수명 |
| `model.predict_proba(X_test)[:, 1]` | ndarray | 곧 고장 확률 |
| `LinearRegression().fit(Xr_train, yr_train)` | 모델 객체 | RUL을 숫자로 학습 |
| `reg.predict(X)` | ndarray float (소수) | RUL 예측. 0/1이 아님 |
| `reg.coef_` / `reg.intercept_` | ndarray (6,) / 스칼라 | 센서별 기울기 / 절편 |
| `mean_absolute_error(실제, 예측)` | 스칼라 | MAE. 평균 절대 오차 |
| `np.sqrt(mean_squared_error(실제, 예측))` | 스칼라 | RMSE. 크게 빗나간 하나에 민감 |
| `r2_score(실제, 예측)` | 스칼라 | 평균만 찍을 때(0)보다 얼마나 나은가 |
| `StandardScaler().fit(Xr_train).transform(X)` | ndarray (n, 6) | 스케일링. fit은 학습용에서만 |
| `np.clip(rul_pred, 0, None)` | ndarray | 음수 예측을 0으로. 위쪽은 안 자름 |
| `Series.clip(lower=0)` | Series | 같은 일을 Series에서 |
| `pd.cut(배열, bins=BINS, labels=GRADES)` | 배열을 넣으면 Categorical, Series를 넣으면 Series(category) | 숫자를 등급으로 접기 |
| `snap["unit_id"].map(life)` | Series | 엔진 번호를 수명으로 바꿈(life는 번호 -> 수명 Series) |
| `a.merge(b, on=cols, how="inner")` | DataFrame | 학습 표에 같은 줄이 있는지 |
| `table["unit_id"].astype(str) + "-" + table["cycle"].astype(str)` | Series (문자열) | 줄 이름표. `.isin(...)`으로 포함 여부 |
| `snap.astype({"unit_id": int, ...})` | DataFrame | 고른 열만 정수로 |

## 3. 조립 순서 (원본 흐름)

### A. 소리: 이상탐지 -> 설비별 판단 ([3] [4] [5])

```python
X_sound = sound[FEATURES]                                          # DataFrame (220, 3). label 없음
iso = IsolationForest(contamination=0.18, random_state=42)
iso.fit(X_sound)
raw = iso.predict(X_sound)                                         # ndarray (220,) -1 또는 1
sound["anomaly"] = np.where(raw == -1, 1, 0)                       # ndarray -> 열 (0: 180, 1: 40)
pd.crosstab(sound["label"], sound["anomaly"])                      # [[171, 9], [9, 31]]  일치율 0.918
miss_rows = sound[(sound["anomaly"] == 0) & (sound["label"] == 1)] # DataFrame 9줄 (놓침)
per_machine = sound.groupby("machine_id")["anomaly"].agg(["sum", "count"])   # DataFrame (6, 2)
per_machine["비율(%)"] = (per_machine["sum"] / per_machine["count"] * 100).round(1)   # Series 열 추가
worst = per_machine["sum"].idxmax()                                # 스칼라 'M03' (9 / 37, 24.3%)
```

판단 문장은 함수 `judgement(target, evidence, status, action)`이 대상·근거·판단·조치 넷을 다 받아야 f-string 한 줄(str)을 만든다. 근거에는 "녹음 37개 중 9개 이상 판정, 그 rms 평균이 정상 판정의 1.53배"처럼 숫자를 넣는다.

### B. 엔진: 곧 고장 분류 ([6] [7] [8] [9] [10])

```python
X = engines[SENSORS]                       # DataFrame (5419, 6). RUL은 넣지 않음
y = engines["failure_soon"]                # Series. RUL <= 30이 1 (5419줄 전부 일치)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)   # (3793,6) (1626,6)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)             # ndarray (1626,)
tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()   # 스칼라 넷: 1320, 27, 38, 241
proba = model.predict_proba(X_test)[:, 1]  # ndarray (1626,)
(proba > 0.3).astype(int)                  # ndarray 0/1. 이 단원은 '초과(>)'로 자름
```

정확도는 숲 96.0%, 전부 정상 82.8%. 재현율 0.864·정밀도 0.899·F1 0.881. 임계값 0.3이면 재현율 0.950·정밀도 0.820(놓침 14·헛맞춤 58), 0.7이면 재현율 0.767·정밀도 0.943이다.

### C. 두 모델을 정비 판단으로 묶기 ([11])

```python
def combine(anomaly, soon):
    if anomaly == 1 and soon == 1:
        return "최우선 점검"
    if anomaly == 1 or soon == 1:        # 한쪽만 경고해도 무시하지 않음
        return "관찰 대상"
    return "정상 운영"                     # str 반환
```

이상탐지 1·고장분류 1이면 최우선, 한쪽만 1이면 관찰, 둘 다 0이면 정상 운영이다. 교재 표에 빠져 있던 "정상+임박" 칸까지 채웠다. 소리 설비(M01\~M06)와 엔진(1\~30)은 서로 다른 대상이라 한 줄로 합쳐 판단하지 않는다.

### D. RUL 회귀와 채점 ([13] [14] [15] [16])

```python
y_rul = engines["RUL"]                                              # Series. 정답이 RUL로 바뀜, X는 그대로
Xr_train, Xr_test, yr_train, yr_test = train_test_split(X, y_rul, test_size=0.3, random_state=42)
reg = LinearRegression()
reg.fit(Xr_train, yr_train)
rul_pred = reg.predict(Xr_test)                                     # ndarray (1626,) 소수
mae = mean_absolute_error(yr_test, rul_pred)                        # 스칼라 12.87
rmse = np.sqrt(mean_squared_error(yr_test, rul_pred))               # 스칼라 16.73
r2 = r2_score(yr_test, rul_pred)                                    # 스칼라 0.909
mean_guess = np.full(len(yr_test), yr_train.mean())                 # ndarray. 평균만 계속 찍는 기준선 (MAE 47.18)
err = rul_pred - yr_test.to_numpy()                                 # ndarray. + 과대예측, - 과소예측
block_pred = pd.Series(0.0, index=engines.index)                    # 빈 Series
for k in range(5):
    test_units = list(range(6 * k + 1, 6 * k + 7))                  # 엔진 6대씩
    is_test = engines["unit_id"].isin(test_units)                   # Series bool
    block_pred[is_test] = LinearRegression().fit(X[~is_test], y_rul[~is_test]).predict(X[is_test])   # 엔진째로 뺀 예측
```

엔진째로 나누면 MAE 12.98·RMSE 16.77로 줄 단위(12.87·16.73)와 거의 같다. 기울기는 s2 -6.388·s3 -0.407·s4 -0.600·s7 +7.539·s11 -15.448·s15 -63.253, 절편 2856.99다. 스케일링한 예측과의 차이는 0.000001보다 작다.

### E. 등급 정책과 MAE 여유 ([17])

```python
rul_clip = np.clip(rul_pred, 0, None)                      # ndarray. 음수 예측 28줄 -> 0
grade = pd.cut(rul_clip, bins=BINS, labels=GRADES)         # Categorical. BINS = [-inf, 30, 60, inf]
```

경계는 30 -> 즉시정비, 30.1 -> 계획정비, 60 -> 계획정비, 60.1 -> 정상운영. 평가용 1626줄은 즉시정비 271·계획정비 263·정상운영 1092다. "|오차|가 MAE 12.87 안"인 줄은 59.6%이고, 열에 아홉(90%)을 덮는 여유는 28.4다.

### F. 스냅샷 30대에 등급 매기기, 그리고 공정한 재채점 ([18] [19] [20])

```python
snap = pd.read_csv(SNAPSHOT)                                         # DataFrame (30, 10). 전부 float로 읽힘
snap = snap.astype({"unit_id": int, "cycle": int, "RUL": int, "failure_soon": int})   # DataFrame. 번호·횟수·정답만 정수로
snap_pred = np.clip(reg.predict(snap[SENSORS]), 0, None)             # ndarray (30,)
snap["등급"] = pd.cut(snap_pred, bins=BINS, labels=GRADES)           # 열 대입
life_pct = snap["cycle"] / snap["unit_id"].map(life) * 100           # Series. 지금이 수명의 몇 %

same_rows = snap[cols].merge(engines, on=cols, how="inner")          # DataFrame. 10열이 같은 줄 30개 -> 전부 학습 표에 있음
for k in range(5):
    test_units = list(range(6 * k + 1, 6 * k + 7))
    train_rows = ~engines["unit_id"].isin(test_units)                # Series bool. 이 6대는 학습에서 통째로 뺌
    pick = snap["unit_id"].isin(test_units)                          # Series bool
    fair_rul[pick] = LinearRegression().fit(X[train_rows], y_rul[train_rows]).predict(snap.loc[pick, SENSORS])
fair_rul = fair_rul.clip(lower=0)                                    # Series
fair_grade = pd.cut(fair_rul, bins=BINS, labels=GRADES)              # Series (category)
```

학습에서 본 줄 그대로 매긴 스냅샷 등급은 즉시정비 7·계획정비 13·정상운영 10, 엔진째로 빼고 매기면 7·12·11이다. 최종 리포트(엔진째로 뺀 값)의 최우선 점검은 "즉시정비이고 숲도 곧 고장(확률 0.5 초과)"인 엔진(10·20·30·19·17·9·29번)이고, 1순위 엔진 10은 예측 RUL 5.6, 곧 고장 확률 0.99다. 실제 RUL 30 이하였던 엔진 [8, 9, 10, 19, 20, 28, 29, 30] 중 최우선으로 잡은 것이 [9, 10, 19, 20, 29, 30], 관찰로 잡은 것이 [8], 놓친 것이 [28]이다.

## 4. 오류 없이 틀린 답이 나오는 함정

- MAE는 평균이지 보장이 아니다: "MAE 13이면 안전 여유 13을 두면 된다"가 교재 설명이지만, 오차가 MAE 안에 드는 줄은 59.6%뿐이다. 위험한 쪽(과대예측)으로 MAE를 넘은 줄이 304개다. 열에 아홉을 덮으려면 여유가 28.4 필요하고, 여유를 28.4로 넓히면 관찰 대상이 4대에서 11대로 늘면서 놓친 엔진 28이 들어온다.
- 과대예측이 위험한 쪽이다(실제보다 길게 본 것, `rul_pred - 실제`가 +). 실제 RUL 30 이하 287줄 중 163줄(56.8%)이 과대예측이고, 실제는 30 이하인데 예측이 30을 넘은 줄이 36개다. 가장 길게 본 것 +65.6, 가장 짧게 본 것 -47.2.
- 스냅샷 30줄은 새 엔진이 아니다. 10열이 전부 같은 줄이 학습 표에 30/30개 있다. 선형회귀가 학습에서 본 줄 20개, 숲이 본 줄 27개다. 엔진째로 빼고 다시 재면 숲의 곧 고장 맞힘이 29/30에서 26/30으로 떨어진다(틀린 엔진 8·17·27·28). 선형회귀 등급은 엔진 25 하나만 바뀐다. 예측할 줄이 학습에 들어 있었는지 먼저 확인한다.
- 같은 오차 합도 RMSE는 다르다: 실제 [80, 50, 100]에 예측 [78, 60, 95]이면 MAE 5.67·RMSE 6.56, 예측 [80, 50, 117]이면 MAE 5.67로 같은데 RMSE는 9.81이다. 하나만 크게 빗나가면 RMSE가 커진다.
- 기울기 크기로 중요도를 읽기: s15의 -63.253이 가장 커 보이지만 s15는 표 전체에서 0.85만 움직여 1 오를 일이 없다. 센서마다 움직이는 폭(s2 8.82·s3 44.37·s4 35.98·s7 11.26·s11 2.79·s15 0.85)이 달라 기울기끼리 바로 비교할 수 없다. 선형회귀는 스케일링해도 예측이 같다.
- 스케일러를 평가용까지 합쳐 fit하면 평가용의 평균을 미리 보게 되는 누수다. fit은 학습용에서만, 평가용은 transform만 한다.
- 경계 겹침: 교재 표는 "30 이하"와 "30\~60"으로 적어 30이 두 칸에 걸린다. 이 파일은 pd.cut의 기본(오른쪽 포함)에 따라 30을 즉시정비에 넣는다.
- 분류는 "언제"를 모른다: 숲이 1이라 한 268줄의 실제 RUL이 0\~47(가운데값 16)이다. 곧 고장이라는 말에 며칠 뒤인지는 없다. 그래서 RUL 회귀가 따로 필요하다.
- 이상탐지의 틀린 줄이 꼭 정상은 아니다: 헛맞춤 9줄은 전부 어느 한 특징이 아래 10% 안에 있는, 작게 튄 정상이다. 교재의 "모델이 약 10% 틀림"은 이 데이터에서 220줄 중 18줄(8.2%)이다.
- 분류 임계값을 `>=`로 쓰면 predict와 어긋난다. 이 단원은 `>`로 자르고, 확률이 딱 0.5인 줄이 2개 있다(20단원 함정과 같은 이유).
- 가운데 순위는 random_state만 바꿔도 흔들린다. 이 표는 중요도 1위(s7)가 바뀌기도 한다.
- 참고: RUL을 X에 넣으면 정답을 베끼는 누수(19단원). `unit_id`는 float(1.0)으로 읽히므로 정수가 필요한 자리에는 astype으로 바꾼다.

## 5. 한 줄 정리

모델 출력은 사람이 움직일 수 있는 "대상·근거·판단·조치" 문장으로 옮기고, RUL 예측은 MAE가 평균일 뿐 보장이 아님을 밝혀 등급과 여유를 정하며, 처음 보는 엔진처럼 재려면 그 엔진을 학습에서 통째로 빼고 다시 잰다.
