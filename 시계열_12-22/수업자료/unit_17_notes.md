# 17단원 머신러닝 최소 개념과 Z-score 이상탐지

원본: source/학생배포_12-22단원/17_머신러닝_최소개념과_Zscore.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 앞 단원까지는 판단 기준(IQR 1.5배, 중앙값으로 채우기)을 사람이 정했다. 여기서는 그 기준을 데이터에서 뽑아 낸다. 뽑아 낸 숫자 몇 개가 "모델"이고, 뽑는 일이 fit, 그 숫자로 답을 내는 일이 predict다.
- 이 단원의 중심은 기법이 아니라 의심이다. 이상을 한 줄도 못 잡는 모델이 정확도 92.3%를 받고, 라벨을 피처에 섞어도 100%가 나온다. 점수를 보면 "아무것도 안 해도 몇 점인가"부터 묻는다.
- 데이터는 둘. 소리 표(104줄, 정상 96·이상 8, 피처 rms·spectral_centroid·zero_crossing_rate, 라벨 label)와 엔진 표(40줄, cycle·sensor_2·RUL·failure_soon, 1은 8줄). 두 표 모두 빈 칸 0, 중복 0인 교육용 샘플이다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `sound[FEATURES]` (리스트로 고름) | DataFrame (104, 3) | 피처 X |
| `sound[LABEL]` (글자 하나로 고름) | Series (104,) | 라벨 y |
| `sound[["rms"]]` | DataFrame (104, 1) | 피처가 하나여도 sklearn은 2차원만 받음 |
| `s.mean()` / `s.std()` | 스칼라 (pandas std는 ddof=1) | 중심·폭 |
| `s.quantile(0.25)` | 스칼라 | IQR 경계 |
| `sound.loc[sound[LABEL] == 0, "rms"]` | Series (96,) | 정상 줄의 rms만 꺼내 기준 세우기 |
| `(values - center) / spread` | Series | Z-score. 값 하나가 아니라 열 전체를 한 번에 |
| `z.abs() > threshold` | Series bool | 이상 판정 |
| `(a & b).sum()` / `(~a & b).sum()` | 스칼라 | 맞춤 / 놓침 / 헛맞춤 개수. 조건마다 괄호 |
| `DecisionTreeClassifier(max_depth=1, random_state=0)` | 모델 객체 | 데이터에서 경계 하나 찾기 |
| `model.fit(X, y)` | 모델 객체(자기 자신). 학습 결과는 모델 안에 쌓임 | 학습 |
| `model.predict(X)` | ndarray (n,). Series 아님 | 예측 |
| `model.tree_.threshold[0]` | 스칼라 | 나무가 고른 첫 경계 |
| `DummyClassifier(strategy="most_frequent")` | 모델 객체. predict는 전부 0인 ndarray | 기준선(바닥 점수) |
| `accuracy_score(정답, 예측)` | 스칼라 float | 정확도. 순서는 (정답, 예측) |
| `train_test_split(X, y, test_size, random_state, stratify)` | 4개: DataFrame, DataFrame, Series, Series | X_train, X_test, y_train, y_test 순서 |
| `sound.corr(numeric_only=True)[LABEL]` | Series (열별 상관) | 라벨과 1.000에 붙은 열 찾기 |
| `pd.crosstab(정답, 판정)` | DataFrame 2x2 | 맞춤·놓침·헛맞춤 한눈에 |
| `np.array(...).std(ddof=1)` | 스칼라 | numpy 기본은 ddof=0, pandas 기본은 ddof=1 |
| `engine.loc[mask, "cycle"].tolist()` | 파이썬 list | 경보가 울린 cycle 목록 |

## 3. 조립 순서 (원본 흐름)

### A. 열 가르기 ([1] [3])

```python
sound = pd.read_csv(SOUND, encoding="utf-8-sig")   # DataFrame (104, 4)
X_sound = sound[FEATURES]                           # DataFrame (104, 3)
y_sound = sound[LABEL]                              # Series (104,)
sound[["rms"]]                                      # DataFrame (104, 1)  대괄호 두 겹
sound[LABEL].mean()                                 # 스칼라 0.0769  (0/1 열의 평균 = 1의 비율)
```

엔진 표는 5열 중 cycle·sensor_2만 X다. unit_id는 값이 1 하나뿐이라 쓸모가 없고, RUL은 라벨을 만든 재료, failure_soon은 라벨 자체라 쓰면 안 된다.

### B. 사람 규칙과 데이터 규칙 ([2])

```python
q1 = rms.quantile(0.25)                              # 스칼라
iqr = q3 - q1                                        # 스칼라
human_pick = (rms < low_cut) | (rms > high_cut)      # Series bool (104,)  8줄
one_rule = DecisionTreeClassifier(max_depth=1, random_state=0)
one_rule.fit(sound[["rms"]], sound[LABEL])           # 학습 (반환값 안 받아도 one_rule 안에 남음)
one_rule.tree_.threshold[0]                          # 스칼라 0.2717
machine_pick = one_rule.predict(sound[["rms"]]) == 1 # ndarray bool (104,)  8줄
human_pick.to_numpy() == machine_pick                # ndarray bool. Series와 ndarray를 섞지 않으려 to_numpy
```

경계는 0.1607과 0.2717로 다르지만 같은 8줄이 나온다. 정상 rms 최대 0.1509와 이상 rms 최소 0.3925 사이가 텅 비어 있어서다.

### C. 학습과 예측을 함수 둘로 ([4])

```python
def fit_center_spread(values):
    return float(values.mean()), float(values.std())     # tuple(스칼라, 스칼라)

def predict_anomaly(values, center, spread, threshold):
    z = (values - center) / spread                        # Series
    return z.abs() > threshold                            # Series bool

normal_rows = sound[sound[LABEL] == 0]                    # DataFrame (96, 4)
center, spread = fit_center_spread(normal_rows["rms"])    # 0.1015, 0.0184
guess = predict_anomaly(sound["rms"], center, spread, 3)  # Series bool (104,)
truth = sound[LABEL] == 1                                 # Series bool (104,)
(guess & truth).sum()      # 8  맞춤
(~guess & truth).sum()     # 0  놓침
(guess & ~truth).sum()     # 0  헛맞춤
```

학습은 정상 96줄만 보고 숫자 둘(평균·표준편차)을 뽑는 일이고, 예측은 그 숫자로 104줄을 판정하는 일이다. predict 안에서 평균을 다시 계산하지 않는다.

### D. 기준선과 누수 점검 ([5] [6])

```python
lazy = DummyClassifier(strategy="most_frequent")
lazy.fit(X_sound, y_sound)
lazy_guess = lazy.predict(X_sound)                   # ndarray (104,) 전부 0
accuracy_score(y_sound, lazy_guess)                  # 0.923  이상은 0줄 잡음
sound.corr(numeric_only=True)[LABEL]                 # Series (4,)  label 자신만 1.000
((engine["RUL"] <= 7).astype(int) == engine[TARGET]).all()   # 스칼라 True
```

마지막 줄은 failure_soon이 "RUL 7 이하면 1"로 만든 열이라는 검산이다(Series 비교 -> 0/1 Series -> all()로 True 하나).

### E. 학습용·테스트용 나누기 ([7])

```python
X_train, X_test, y_train, y_test = train_test_split(
    X_sound, y_sound, test_size=0.25, random_state=0, stratify=y_sound)
# DataFrame (78,3), DataFrame (26,3), Series (78,), Series (26,)
# y_train {0: 72, 1: 6} / y_test {0: 24, 1: 2}
```

### F. Z-score 열 만들고 임계값 바꿔 채점 ([17] [18] [19])

```python
clean_center, clean_spread = fit_center_spread(
    sound.loc[sound[LABEL] == 0, "rms"])                         # 스칼라 둘
sound["z_rms"] = ((sound["rms"] - clean_center) / clean_spread).abs()   # Series 열 추가 (104줄을 한 줄로)
sound["is_anomaly"] = (sound["z_rms"] > THRESHOLD).astype(int)  # Series 0/1
for cut in (2, 2.5, 3, 5, 10, 25, 30):
    picked = sound["z_rms"] > cut                                # Series bool
    picked.sum()                                                 # 스칼라
```

|Z| 최댓값은 28.15. 임계값별 잡은 줄은 2 -> 13, 2.5 -> 9, 3·5·10 -> 8, 25 -> 1, 30 -> 0.

### G. 엔진 센서에 같은 자 대기 ([20])

```python
early_rows = engine[engine["cycle"] <= 20]                       # DataFrame (20, 5)
engine_center, engine_spread = fit_center_spread(early_rows["sensor_2"])   # 642.0175, 0.3801
engine["z_sensor_2"] = ((engine["sensor_2"] - engine_center) / engine_spread).abs()
engine["alarm"] = (engine["z_sensor_2"] > THRESHOLD).astype(int)
alarm_cycles = engine.loc[engine["alarm"] == 1, "cycle"].tolist()   # list [28, 29, 31, ..., 40]
first_rul = int(engine.loc[engine["cycle"] == min(alarm_cycles), "RUL"].iloc[0])   # 스칼라 12
```

`.iloc[0]`은 조건에 맞은 Series에서 첫 값을 꺼낸다. 첫 경보는 cycle 28(RUL 12)이고 failure_soon이 1이 되는 cycle은 33이라, 경보가 라벨보다 5 사이클 빠르다.

## 4. 오류 없이 틀린 답이 나오는 함정

- 전부 정상이라고 찍는 모델의 정확도: 소리 표 92.3%, 엔진 표 80.0%. 이상·고장은 한 줄도 못 잡았다. 정확도는 많은 쪽 성적에 끌려간다.
- 기준을 전체 104줄(이상 포함)로 세우기: 평균 0.1015 -> 0.1322, 표준편차 0.0184 -> 0.1098(약 6배). 같은 임계값 3인데 8줄 중 6줄만 잡고 2줄을 놓친다. 에러도 경고도 없고, 현장에서는 어느 줄이 정상인지 몰라 이 방식이 되기 쉽다.
- 라벨을 피처에 섞으면 정확도 100%이지만, 정직하게 학습한 나무도 100%라 점수로는 누수를 못 잡는다. 증상은 현장 데이터(label 열 없음)를 predict에 넣을 때 `ValueError: The feature names should match` 로 나온다. RUL처럼 라벨의 재료인 열도 같다. 상관 0.975짜리 rms는 소리에서 직접 잰 값이라 피처로 써도 된다. 기준은 상관의 크기가 아니라 "어디서 왔나"다.
- train_test_split의 반환 순서: X_train과 X_test 이름을 바꿔 받으면 에러 없이 26줄로 학습한다. stratify를 빼면 random_state에 따라 테스트에 든 이상이 1\~3줄로 흔들려 점수가 0% 아니면 100%가 된다. 테스트 이상이 2줄뿐이라 이 단원의 테스트 점수는 소수점까지 믿을 숫자가 아니다.
- std의 기본값: numpy `std()`는 ddof=0, pandas `.std()`는 ddof=1이다. [48, 50, 52, 49, 51]이면 1.4142 대 1.5811. 섞어 쓰면 Z가 조용히 어긋난다. 이 단원은 pandas 쪽으로 통일했다.
- 임계값이 결론을 정한다: 정확도는 92.3\~100% 안에서 비슷한데 놓침은 0\~8줄이다(임계값 25면 놓침 7). 반대로 임계값 1.5는 정확도 85.6%로 기준선 92.3%보다 낮지만 이상을 하나도 안 놓친다. "기준선보다 낮으니 나쁜 모델"이라고 결론 내면 틀린다.
- 라벨로 채점할 때 헛맞춤이 꼭 틀린 판정은 아니다. 엔진 표 헛맞춤 4줄(cycle 28·29·31·32, RUL 12·11·9·8)은 고장이 코앞이다. failure_soon이 "RUL 7 이하"라는 사람이 그은 선이라 라벨이 늦은 것이다.
- 정상 기준을 어느 줄로 세우느냐: 엔진 표에서 failure_soon이 0인 32줄(표준편차 0.7585)로 세우면 경보 9줄·헛맞춤 1, 앞 20 사이클(0.3801)로 세우면 경보 12줄·헛맞춤 4다. 앞 20 사이클을 10으로 바꾸면 헛맞춤이 5가 된다. 20에도 10에도 근거는 없으니 고른 숫자를 적어 둔다.
- IQR로 거르고 남은 96줄로 기준을 세우면 라벨로 세운 기준과 똑같이 나오지만, 이 표에서만 맞은 것이다. 이상이 8줄(7.7%)뿐이고 정상과 멀리 떨어져 있어서다. 위쪽 이상이 25%를 넘거나 정상과 겹치면 IQR도 못 거른다.
- 참고(에러로 알려 주는 쪽): `picked & engine_truth`를 괄호 없이 쓰면 TypeError, X에 `sound["rms"]`(1차원)를 주면 ValueError.

## 5. 한 줄 정리

머신러닝은 기준 숫자를 데이터에서 뽑는 일(fit)이고, Z-score는 `(값 - 평균) / 표준편차`를 열 전체에 한 줄로 대는 것이며, 점수는 언제나 기준선과 함께, 기준은 정상 줄로 세운다.
