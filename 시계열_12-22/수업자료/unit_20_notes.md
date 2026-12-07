# 20단원 분류 평가와 혼동행렬

원본: source/학생배포_12-22단원/20_분류평가와_혼동행렬.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 학습한 분류 모델이 얼마나 잘 맞히는지를 숫자로 읽는 단원이다. 정확도 -> 기준선(전부 정상) -> 혼동행렬 네 칸(TN·FP·FN·TP) -> 정밀도·재현율·F1 -> 확률과 임계값 -> 비용으로 임계값 정하기 -> 줄 단위 대 엔진 단위 나누기 순서로 간다.
- 데이터는 엔진 센서 1000줄(센서 6개·RUL·failure_soon, 고장 임박 219줄 21.9%)을 학습 700·평가 300으로 나눈 것이다. 평가용 300줄 중 고장 임박은 60줄이다. 소리 표(MIMII 800줄)에도 같은 도구를 대어 본다.
- 이 단원에서 값을 만드는 줄은 몇 개뿐이고 나머지는 같은 네 칸(tn, fp, fn, tp)에서 계산한다. 네 칸이 어느 순서로 나오는지가 가장 중요하다.
- 아래 숫자는 이 노트를 만들 때 원본을 다시 돌려 얻은 값이다. 랜덤포레스트 결과는 환경에 따라 한두 건 달라질 수 있어, 원본 화면은 tn 225·fp 15·fn 23·tp 37로 한 건씩 다르다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `train_test_split(X, y, test_size=0.3, random_state=42)` | 4개: DataFrame, DataFrame, Series, Series | Xtr, X_test, ytr, y_test 순서 |
| `RandomForestClassifier(random_state=42).fit(Xtr, ytr)` | 모델 객체 | 학습. 점 하나로 이어 붙여도 모델이 대입됨 |
| `model.predict(X_test)` | ndarray (300,) 0/1 | 예측 |
| `(y_test == y_pred).sum()` | 스칼라 (Series와 ndarray 비교 -> Series bool -> 합) | 맞힌 개수. 나누기 전체 줄 수 = 정확도 |
| `accuracy_score(y_test, y_pred)` / `dummy.score(X_test, y_test)` | 스칼라 float | 정확도 |
| `confusion_matrix(y_test, y_pred)` | ndarray (2, 2). 행 = 정답, 열 = 예측. `[[TN, FP], [FN, TP]]` | 네 칸 |
| `tn, fp, fn, tp = cm.ravel()` | cm을 펴면 ndarray (4,). 풀어서 스칼라 넷 | 네 칸에 이름 붙이기. 순서 tn, fp, fn, tp |
| `precision_score(y_test, y_pred)` | 스칼라 float | tp / (tp + fp). 경보 중 진짜 고장 비율 |
| `recall_score(y_test, y_pred)` | 스칼라 float | tp / (tp + fn). 진짜 고장 중 잡은 비율 |
| `f1_score(y_test, y_pred)` | 스칼라 float | 정밀도와 재현율의 조화평균 |
| `classification_report(y_test, y_pred)` | 문자열 str (print로 표를 봄) | 클래스별 정밀도·재현율·F1·개수 |
| `model.predict_proba(X_test)[:, 1]` | ndarray (300,) | 1일 확률 |
| `(proba >= t).astype(int)` | ndarray 0/1 | 임계값 t로 직접 자른 예측 |
| `precision_score(..., zero_division=0)` | 스칼라 | 분모가 0일 때 경고 대신 0 |
| `IsolationForest(...).fit_predict(Xm)` | ndarray -1/1 | 이상탐지 한 번에. `(raw == -1).astype(int)`로 0/1 |
| `table["재현율"] >= 0.9` -> `ok.loc[ok["FP"].idxmin()]` | Series bool -> DataFrame -> Series (한 행) | "재현율 0.9 이상 중 FP 최소" 고르기 |
| `curve["F1"].idxmax()` | 스칼라 (인덱스 값 = 임계값) | F1이 가장 큰 임계값 |
| `train_test_split(eng.index, test_size=0.3, ...)` | Index 두 개 | 줄 번호를 나누기 |
| `groupby("unit_id")[cols].transform(lambda s: s.rolling(10, min_periods=1).mean())` | DataFrame (원래 줄 수 그대로) | 엔진 안에서만 이동평균 |

## 3. 조립 순서 (원본 흐름)

### A. 학습·예측·정확도 ([1] [2] [3] [4])

```python
df = pd.read_csv(ENGINE, encoding="utf-8-sig")            # DataFrame (1000, 8)
X = df[feature_cols]                                       # DataFrame (1000, 6)
y = df["failure_soon"]                                     # Series (1000,)
Xtr, X_test, ytr, y_test = train_test_split(X, y, test_size=0.3, random_state=42)   # (700,6) (300,6) (700,) (300,)
model = RandomForestClassifier(random_state=42).fit(Xtr, ytr)   # 모델 객체
y_pred = model.predict(X_test)                             # ndarray (300,)
(y_test == y_pred).sum() / len(y_test)                     # 스칼라 0.87 = 261 / 300
dummy = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
dummy.score(X_test, y_test)                                # 스칼라 0.8  (전부 정상)
```

모델 0.87, 기준선 0.8로 차이는 7%p지만 잡은 고장은 기준선 0대, 모델 36대다.

### B. 혼동행렬 네 칸 ([5] [6] [7])

```python
cm = confusion_matrix(y_test, y_pred)     # ndarray (2, 2)  [[225, 15], [24, 36]]
tn, fp, fn, tp = cm.ravel()               # 스칼라 넷: 225, 15, 24, 36
missed = y_test[(y_test == 1) & (y_pred == 0)].index   # Index. 놓친 설비의 줄 번호
```

세로가 정답, 가로가 예측이다. TP 36(고장을 고장이라 함)·FN 24(고장을 정상이라 함, 놓침)·FP 15(정상을 고장이라 함, 헛경보)·TN 225. 네 칸의 합이 평가용 300과 같은지 확인한다. 놓친 24대의 RUL은 3~29다(정답 라벨은 RUL 30 이하가 1).

### C. 정밀도·재현율·F1 ([8] [9] [10] [11])

```python
precision = tp / (tp + fp)       # 스칼라 0.7059 = 36 / 51   경보 51건 중 진짜 36
recall = tp / (tp + fn)          # 스칼라 0.6    = 36 / 60   진짜 고장 60대 중 잡은 36
f1 = f1_score(y_test, y_pred)    # 스칼라 0.6486 = 2pr / (p + r)
print(classification_report(y_test, y_pred))   # str
```

함수 결과와 손계산이 같음을 확인한다. 보고서에서는 정확도 한 줄이 아니라 "고장을 60% 잡고, 경보의 70.6%가 진짜"로 쓴다.

### D. 확률과 임계값 ([12] [13])

```python
proba = model.predict_proba(X_test)[:, 1]      # ndarray (300,)
for t in [0.3, 0.5, 0.7]:
    pred_t = (proba >= t).astype(int)           # ndarray 0/1
    tn_t, fp_t, fn_t, tp_t = confusion_matrix(y_test, pred_t).ravel()   # 스칼라 넷
    recall_score(y_test, pred_t)                # 스칼라
grid = np.arange(1, 100) / 100                  # ndarray 0.01 ~ 0.99
curve = pd.DataFrame(curve, columns=["재현율", "정밀도", "F1"], index=grid)   # list였던 curve가 DataFrame으로 (행 99개, 인덱스 = 임계값)
best_t = curve["F1"].idxmax()                   # 스칼라 0.45
```

임계값 0.3이면 재현율 0.817·정밀도 0.57, 0.5이면 0.65·0.709, 0.7이면 0.383·0.852다. 내릴수록 재현율이 오르고 정밀도가 떨어진다.

### E. 이상탐지·지도학습 같은 도구로 ([14] [15] [16])

```python
raw = IsolationForest(contamination=0.1, random_state=42).fit_predict(Xm)   # ndarray -1/1
y_iso = (raw == -1).astype(int)                                              # ndarray 0/1
def evaluate(model, X_test, y_test, name="모델"):
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    print("    " + name, "재현율", round(recall_score(y_test, pred), 3), "FN", fn)   # 반환 없음(None)
```

소리 표에서 IsolationForest(contamination 0.1)는 재현율 0.254, 지도학습 RandomForest는 0.885다. 경보 80개로 잡을 수 있는 이상은 많아야 80개라 재현율 상한이 0.462(= 80 / 이상 173)다.

### F. 비용과 엔진 단위 나누기 ([17] [18])

```python
COST_A = (500, 10)      # (놓침 한 건, 헛경보 한 건) 만원
loss_a.append(COST_A[0] * fn_t + COST_A[1] * fp_t)           # 임계값마다 스칼라 하나씩 list에 쌓고
loss_a = pd.Series(loss_a, index=grid)                        # Series. loss_a.idxmin()이 손실 최소 임계값(스칼라) 0.04
smooth = eng.groupby("unit_id")[feature_cols].transform(lambda s: s.rolling(10, min_periods=1).mean())   # DataFrame
is_test = eng["unit_id"].isin(units.sample(frac=0.3, random_state=seed))   # Series bool. 엔진 6대 통째로
```

가정 A(놓침 500·헛경보 10): 임계값 0.5는 FN 21·FP 16으로 10660, 0.3은 FN 11·FP 37로 5870. 가정 B(놓침 100·헛경보 50): 0.5가 2900, 0.3이 2950으로 순서가 뒤집힌다.

## 4. 오류 없이 틀린 답이 나오는 함정

- 정확도 0.87만 보기: 기준선(전부 정상)이 이미 0.8이다. 정확도는 정상 240대에 끌려간다. classification_report의 weighted avg 0.87도 마찬가지라 "고장임박" 행(재현율 0.60)부터 읽어야 한다.
- ravel() 순서: `tn, fp, fn, tp`다. 순서를 헷갈려 받으면 에러 없이 지표가 전부 엉터리가 된다.
- 인자 순서: `precision_score(y_pred, y_test)`로 거꾸로 넣으면 정밀도 0.706과 재현율 0.6이 자리를 바꾼다. 늘 (정답, 예측) 순서.
- 정상을 양성으로 잡으면 정밀도·재현율·F1이 고장이 아니라 정상을 잰다. 정확도는 그대로라 티가 안 난다.
- predict()는 확률이 0.5 "초과"일 때 1이고, 교재 코드 `(proba >= t)`는 "이상"이다. 확률이 딱 0.5인 설비가 있어서 경보 수가 갈린다(내 환경 51건 대 55건, 원본 화면 52건 대 55건). `>`로 바꾸면 300대 전부 predict와 같다. 임계값 0.5 표와 predict 결과를 섞어 읽으면 재현율이 0.65와 0.6로 어긋난다.
- 임계값의 정답은 없다: 0.2는 재현율 0.9·FP 63, 0.5는 재현율 0.65·FP 16. F1이 가장 큰 임계값은 0.45다. 비용으로 정하는 것이지 0.5라서 정하는 것이 아니다.
- F1은 산술평균이 아니다: 정밀도 1.0·재현율 0.0이면 산술평균 0.5인데 F1은 0.0이다. 한쪽이 낮으면 F1이 끌려 내려간다.
- '무조건 정상'의 정밀도는 0.0이다. 고장이라고 한 적이 없어 분모가 0이고, `zero_division=0`이 없으면 경고가 뜬다(값은 같은 0.0).
- 이상탐지(0.254)와 지도학습(0.885)의 재현율을 곧바로 비교하면 틀린다. 지도학습은 label로 학습했고 데이터를 나눈 방식도 다르다. 같은 시험이 아니다.
- 비용 가정이 정답을 바꾼다: 가정 A에서 손실이 가장 작은 임계값은 0.04(경보 199건, 평가용 300대 중)로 현실성이 없다. 가정 B에서는 0.3과 0.5가 거의 같다. 임계값은 비용 가정과 함께 적는다.
- 줄 단위 나누기가 점수를 부풀릴 수 있다: 센서 그대로는 F1 평균 줄 단위 0.802·엔진 단위 0.796으로 거의 같다. 이동평균 특징은 줄 단위 0.927, 엔진 단위 0.877로 벌어진다. 이웃 사이클끼리의 상관이 0.54에서 0.99로 올라가 이웃 줄을 학습에서 미리 본 효과다. 나누는 방법도 점수의 일부다.
- 그림 읽기: 교재는 "진한 칸 = 많은 칸"이라고 하지만 기본 색(viridis)은 많을수록 밝은 노랑이다. `cmap="Blues"`를 주면 진할수록 많다.

## 5. 한 줄 정리

`tn, fp, fn, tp = confusion_matrix(정답, 예측).ravel()`에서 모든 지표가 나오고, 정확도는 기준선과 비교하고, 재현율과 정밀도는 임계값 하나로 서로 맞바뀌며, 그 임계값은 놓침과 헛경보의 비용이 정한다.
