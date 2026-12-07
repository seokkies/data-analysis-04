# 19단원 고장 임박 예측: RUL과 랜덤포레스트

원본: source/학생배포_12-22단원/19_고장임박예측_RUL과_랜덤포레스트.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 엔진 20대의 사이클 기록(3614줄, 열 9개: unit_id·cycle·센서 6개·RUL)에서 "곧 고장 나는 줄"을 맞힌다. 정답(failure_soon)은 표에 없고 `RUL <= 30`으로 직접 만든다. 센서 6개를 X, 만든 열을 y로 놓고 랜덤포레스트를 학습·예측·채점한다.
- 순서는 엔진 한 대의 일생 보기 -> RUL을 0/1로 접기 -> 불균형 확인 -> X·y 가르기(RUL·unit_id·cycle 제외) -> 나누기 -> 학습 -> 예측과 확률 -> 기준선과 점수 비교 -> 중요도 -> 점검 우선순위 표.
- 점수를 볼 때는 "전부 0이라고만 답해도 82.8%"를 먼저 놓고 본다. 표의 한 줄은 엔진이 아니라 엔진의 한 시점이다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `df.groupby("unit_id")["cycle"].max()` | Series (20,) 엔진당 하나 | 엔진별 수명 |
| `df.groupby("unit_id")["cycle"].transform("max")` | Series (3614,) 원래 줄 수 그대로 | 줄마다 "그 엔진의 마지막 cycle" 붙이기 |
| `(df["RUL"] <= 30).astype(int)` | Series 0/1 | 라벨 만들기. 30도 1 |
| `df["failure_soon"].value_counts()` | Series (0과 1의 개수) | 불균형 확인 |
| `df[features]` | DataFrame (3614, 6) | X |
| `train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)` | 4개: DataFrame, DataFrame, Series, Series | X_train, X_test, y_train, y_test 순서 |
| `RandomForestClassifier(n_estimators=100, random_state=42)` | 모델 객체 (fit 전에는 나무가 없음) | 나무 100그루의 다수결 |
| `model.fit(X_train, y_train)` | 모델 객체(자기 자신) | 학습. 평가용은 넣지 않는다 |
| `model.predict(X_test)` | ndarray (723,) 0/1 | 예측. y는 넣지 않는다 |
| `model.predict_proba(X_test)` | ndarray (723, 2). 열 0은 0일 확률, 열 1은 1일 확률 | 확신도 |
| `model.predict_proba(X_test)[:, 1]` | ndarray (723,) | 1일 확률만 |
| `model.feature_importances_` | ndarray (6,) 합이 1 | 센서 중요도. `pd.Series(..., index=features)`로 이름 붙임 |
| `model.estimators_` | list (나무 100개) | 나무 하나씩 꺼내 보기 |
| `df["unit_id"].isin(test_units)` | Series bool (3614,) | 엔진째로 평가용 지정 |
| `X[~is_test]` | DataFrame | 엔진째로 뺀 학습용 |
| `DummyClassifier(strategy="most_frequent")` | 모델 객체 | 기준선 |
| `(y_pred == 1) & (y_true == 1)` | ndarray bool | 맞춤. y_true는 `y_test.to_numpy()`라 둘 다 ndarray |
| `pd.concat([where, result], axis=1)` | DataFrame | 표 두 개를 옆으로 이어 붙이기. 인덱스 기준으로 맞춰짐 |
| `.sort_values("곧고장확률", ascending=False, kind="stable")` | DataFrame | 확률 높은 순 점검표 |

## 3. 조립 순서 (원본 흐름)

### A. 엔진 한 대의 일생과 수명 ([3] [4])

```python
df = pd.read_csv(CMAPSS)                                     # DataFrame (3614, 9)
unit1 = df[df["unit_id"] == 1]                                # DataFrame (147, 9)
last_cycle = df.groupby("unit_id")["cycle"].transform("max")  # Series (3614,)
(df["RUL"] == last_cycle - df["cycle"]).all()                 # 스칼라 True (3614줄 전부)
life = df.groupby("unit_id")["cycle"].max()                   # Series (20,)
life.sort_values(kind="stable")                               # Series. 수명 147 ~ 215
```

엔진마다 수명이 달라서(147~215 사이클) 같은 cycle 50이라도 엔진 1은 RUL 97, 엔진 2는 RUL 152다. 엔진끼리 cycle로 비교할 수 없다.

### B. 라벨 만들기와 불균형 ([5] [6] [7] [8])

```python
df["failure_soon"] = (df["RUL"] <= 30).astype(int)   # Series 0/1 열 추가
df["failure_soon"].value_counts()                      # Series: 0이 2994, 1이 620 (17.2%)
X = df[features]                                       # DataFrame (3614, 6)  features = sensor_2·3·4·7·11·15
y = df["failure_soon"]                                 # Series (3614,)
(df["RUL"] <= 20).sum(), (df["RUL"] <= 50).sum()       # 스칼라 420, 1020  임계값에 따라 1의 개수가 바뀜
```

엔진마다 1은 31줄(RUL 0~30)이다. features 안에 RUL·unit_id·cycle이 들어 있지 않은 것을 확인한다.

### C. 나누기, 학습, 예측 ([9] [11] [12])

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)   # (2891,6) (723,6) (2891,) (723,)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)                             # 학습. fit 전에는 나무가 없고 후에 100그루
y_pred = model.predict(X_test)                          # ndarray (723,)
proba = model.predict_proba(X_test)                     # ndarray (723, 2)
proba[:, 1]                                             # ndarray (723,)  1일 확률
```

예측 열 수는 X_test와 같은 723이다. 1일 확률은 100그루 중 1이라고 한 나무의 비율(투표 수 / 100)과 723줄 전부 같다.

### D. 채점은 기준선과 같이 ([14])

```python
y_true = y_test.to_numpy()                             # ndarray (723,)
hit = int(((y_pred == 1) & (y_true == 1)).sum())       # 96  맞춤
miss = int(((y_pred == 0) & (y_true == 1)).sum())      # 28  놓침
false_alarm = int(((y_pred == 1) & (y_true == 0)).sum())   # 18  헛맞춤
lazy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)   # 전부 0
one_tree = DecisionTreeClassifier(random_state=42).fit(X_train, y_train) # 나무 한 그루
```

평가용 723줄 중 고장 임박은 124줄. 정확도는 숲 93.6%, 전부 0 기준선 82.8%, 나무 한 그루 89.8%(학습용에서는 100.0%)다. 숲은 고장 124줄 중 96줄을 잡았고 정상 쪽에서 18줄을 잘못 울렸다.

### E. 엔진째로 나눠 보기 ([14])

```python
for k in range(5):
    test_units = list(range(4 * k + 1, 4 * k + 5))      # [1..4] -> [5..8] -> ... -> [17..20]
    is_test = df["unit_id"].isin(test_units)             # Series bool (3614,)
    fold_model = RandomForestClassifier(n_estimators=100, random_state=42)
    fold_model.fit(X[~is_test], y[~is_test])             # 나머지 16대로만 학습
```

엔진 4대를 통째로 평가용으로 떼면 92.5~94.0%로, 줄을 섞어 나눈 93.6%와 거의 같다.

### F. 중요도와 점검표 ([15] [16])

```python
importance = pd.Series(model.feature_importances_, index=features).sort_values(ascending=False)
# Series (6,)  sensor_7 0.287, sensor_15 0.200, sensor_2 0.167, sensor_11 0.152, sensor_4 0.129, sensor_3 0.066
result = pd.DataFrame({"예측": y_pred, "실제": y_test.values, "곧고장확률": proba[:, 1]})   # DataFrame (723, 3), 인덱스 0~722
where = df.loc[X_test.index, ["unit_id", "cycle", "RUL"]].reset_index(drop=True)   # DataFrame (723, 3), 인덱스를 0~722로 새로
ranked = pd.concat([where, result], axis=1).sort_values("곧고장확률", ascending=False, kind="stable")
```

X_test의 인덱스는 섞여 있어서 `reset_index(drop=True)`로 result와 같은 0~722로 맞춘 뒤 옆으로 붙인다. 1로 예측된 줄은 114줄이다.

## 4. 오류 없이 틀린 답이 나오는 함정

- 정확도만 보기: 전부 0이라고 답해도 82.8%다. 숲의 93.6%는 그 위에 얹은 점수로 읽는다(1을 96줄 맞혀 13.3%p를 벌고 0을 18줄 틀려 2.5%p를 잃은 합).
- 라벨 정의가 바뀌면 점수의 뜻이 바뀐다: RUL 임계값 20·30·50이면 1이 420·620·1020줄, 전부 0 정확도가 88.4·82.8·71.8%다. 같은 모델이라도 어느 임계값의 점수인지 같이 적는다. 경계는 "이하"다. RUL이 정확히 30인 줄도 1이다(교재 문장은 "작으면").
- 누수: RUL만으로 라벨이 3614줄 전부 복원된다. X에 RUL을 넣으면 센서를 볼 필요가 없어진다. unit_id·cycle도 X에서 뺀다.
- train_test_split 반환 순서: 학습용과 평가용을 통째로 맞바꿔 받으면 마지막까지 에러 없이 틀린 결과가 나온다. 나머지 틀린 순서 23가지 중 22가지는 ValueError로 멈춘다.
- 줄을 섞어 나누면 같은 엔진의 이웃 사이클이 학습·평가에 나뉜다. 이 표는 엔진째로 나눠도 점수가 비슷했지만, 현장 엔진마다 버릇이 있을 수 있어 원칙은 엔진째로 나누는 것이다.
- 확신이 높아도 틀린다: 확률 0.99인데 실제는 0인 줄이 있다(엔진 19의 163 사이클, RUL 42). 나무 99그루가 함께 틀린 것이다.
- random_state를 바꿔도 앞 10개는 똑같지만 723줄 전체로는 14줄이 달라진다. 앞 10개만 비교해 "안 바뀐다"고 결론 내면 틀린다.
- 중요도는 원인이 아니라 단서다. 1위 sensor_7과 맨 아래 sensor_3만 믿는다(random_state 0~9에서 10번 다 그대로). 2위는 거의 sensor_15, 가운데 셋(sensor_2·11·4)의 순서는 8/10만 같아서 읽지 않는다.
- 교재 예시가 이 표에서 안 맞는다: "sensor_4가 1400보다 크면 대부분 1"은 1400 초과 줄 2423개 중 1이 20.3%뿐이다. 교재의 "전부 0 모델 정답률 95%"도 예시 숫자고 이 표는 82.8%다.
- 점검 목록의 한 줄은 엔진이 아니라 엔진의 한 시점이다. 상위 10줄에 엔진 9가 두 번 나온다. 현장 목록으로 쓰려면 엔진마다 지금 시점 한 줄만 남겨야 한다.
- 나무 한 그루는 학습용을 외운다(학습 100.0%, 평가 89.8%). 숲은 이걸 줄이지만 모두 같은 쪽으로 틀리면 다수결도 틀린다.
- 소리 표(MIMII 1000줄)에 같은 여섯 단계를 대면 정확도 99.5%지만 전부 0도 80.0%다. 이상 200줄 중 51줄은 rms가 정상 범위 안에 있다.
- 참고: `df.head()`만 쓰면 .py 파일로 실행할 때 아무것도 안 찍힌다(print로 감싼다). 불린 조건을 괄호 없이 `&`로 묶으면 ValueError.

## 5. 한 줄 정리

정답은 RUL로 직접 만들되 RUL·unit_id·cycle은 X에서 빼고, 랜덤포레스트의 점수는 "전부 0" 기준선과 나란히 놓고 읽으며, 중요도는 맨 위와 맨 아래만 믿고 나누기는 엔진째로 한다.
