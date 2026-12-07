# 18단원 이상탐지 해석과 IsolationForest

원본: source/학생배포_12-22단원/18_이상탐지_해석과_IsolationForest.py ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 소리 표 220줄(정상 180·이상 40, 피처 rms·spectral_centroid·zero_crossing_rate)에서 이상을 찾는다. 순서는 정상 180줄로 Z-score 기준선 세우기 -> rms 하나로는 이상 17줄을 놓친다는 것 확인 -> 세 특징 종합 -> IsolationForest(라벨 없이 학습) -> Z-score와 교차 확인 -> 점검 리포트.
- 이 단원의 핵심 두 가지. 하나는 기준선을 정상만으로 세우느냐 이상까지 섞느냐에 따라 같은 임계값의 결과가 달라진다는 것. 다른 하나는 IsolationForest의 predict가 -1(이상)/1(정상)을 주기 때문에 라벨(1이 이상)과 뜻이 반대라는 것이다.
- label은 학습에 안 쓰고 채점에만 쓴다. 전부 정상이라고 찍어도 정확도가 81.8%라서 정확도 대신 맞춤·놓침·헛맞춤을 센다.

## 2. 핵심 도구 표

| 도구 | 한 줄이 돌려주는 것 | 언제 쓰나 |
|---|---|---|
| `normal = df[df[LABEL] == 0]` | DataFrame (180, 4) | 정상 줄만 골라 기준선 재료로 |
| `normal["rms"].mean()` / `.std()` | 스칼라 | 정상 기준의 중심·폭 |
| `(df["rms"] - mu) / sd` | Series | rms의 Z-score |
| `np.abs(z)` / `z.abs()` | Series | 부호 떼기 |
| `df["z_abs"] > 3` | Series bool | 임계값 판정 |
| `(picked & truth).sum()` | 스칼라 | 맞춤. 놓침은 `~picked & truth`, 헛맞춤은 `picked & ~truth` |
| `anomaly[col].between(lo, hi)` | Series bool | 이상 줄이 정상 범위 안에 든 개수 |
| `is_any = is_any \| (np.abs(z) > 3)` | Series bool | 세 특징 중 하나라도 넘으면 이상(OR 누적) |
| `df[z_cols].abs().idxmax(axis=1)` | Series (열 이름 문자열) | 줄마다 가장 많이 벗어난 특징 |
| `(missed[[a, b]].abs() > 3).any(axis=1)` | Series bool | 줄 방향으로 "하나라도" |
| `IsolationForest(contamination=0.18, random_state=42)` | 모델 객체 | 라벨 없이 학습할 모델 |
| `iso.fit(X)` | 모델 객체(자기 자신) | 학습. X에 label을 넣지 않는다 |
| `iso.predict(X)` | ndarray (n,) 값은 -1 또는 1 | -1이 이상 |
| `iso.score_samples(X)` | ndarray (n,) float | 이상 점수. 작을수록 이상 |
| `iso.decision_function(X)` | ndarray (n,) float | score_samples - offset_. 0보다 작으면 이상 |
| `iso.offset_` | 스칼라 | 자르는 경계값(-0.511) |
| `StandardScaler().fit_transform(X)` | ndarray (n, 3). DataFrame이 아님 | 평균 0·표준편차 1로 맞추기 |
| `pd.crosstab(df[LABEL], df["pred_anom"])` | DataFrame 2x2 | 정답 대 판정 교차표 |
| `df.sort_values("score").head(10)` | DataFrame (10줄) | 점수 낮은 순(오름차순) 상위 10줄 |
| `for i, row in hits.iterrows()` | i는 인덱스, row는 Series 한 줄 | 줄마다 문장 만들기 |

## 3. 조립 순서 (원본 흐름)

### A. 정상으로 기준선 세우고 rms 하나로 판정 ([3] [4] [5])

```python
df = pd.read_csv(SOUND, encoding="utf-8-sig")   # DataFrame (220, 4)
normal = df[df[LABEL] == 0]                      # DataFrame (180, 4)
mu, sd = normal["rms"].mean(), normal["rms"].std()   # 스칼라 둘 (0.050, 0.012)
df["z_rms"] = (df["rms"] - mu) / sd              # Series 열 추가 (부호 있음: -2.91 ~ 9.01)
df["z_abs"] = df["z_rms"].abs()                  # Series
truth = df[LABEL] == 1                           # Series bool
for cut in (2, 3):
    picked = df["z_abs"] > cut                   # Series bool
    (picked & truth).sum(), (~picked & truth).sum(), (picked & ~truth).sum()   # 스칼라 셋
```

임계값 3은 잡은 줄 23·맞춤 23·놓침 17·헛맞춤 0, 임계값 2는 36·26·14·10. 임계값 2의 헛맞춤 10줄 중 5줄은 평균보다 작은 쪽이다.

### B. 세 특징 종합 ([6] [8])

```python
is_any = pd.Series(False, index=df.index)        # Series bool 전부 False (빈 누적판)
for f in FEATURES:
    z = (df[f] - normal[f].mean()) / normal[f].std()   # Series (특징마다 정상 기준)
    df["z_" + f] = z                                    # 열 추가
    is_any = is_any | (np.abs(z) > 3)                   # Series bool 누적
```

종합 이상 39줄(맞춤 37·놓침 3·헛맞춤 2). rms 하나로 놓친 17줄 중 16줄은 톤(spectral_centroid)이 평소보다 2칸 넘게 높은 줄이다. rms 임계선은 0.0866.

### C. IsolationForest 한 바퀴 ([10] [11] [12])

```python
X = df[FEATURES]                                  # DataFrame (220, 3). label 없음
iso = IsolationForest(contamination=0.18, random_state=42)
iso.fit(X)                                        # 학습
pred = iso.predict(X)                             # ndarray (220,) -1 또는 1
df["pred_anom"] = (pred == -1).astype(int)        # -1 -> 1(이상), 1 -> 0(정상). Series 0/1
pd.crosstab(df[LABEL], df["pred_anom"])           # [[166, 14], [14, 26]]  맞춤 26·놓침 14·헛맞춤 14
df["score"] = iso.score_samples(X)                # ndarray -> 열. -0.678 ~ -0.372
decision = iso.decision_function(X)               # ndarray. (decision < 0)과 (pred == -1)이 220줄 모두 같음
df.sort_values("score").head(10)                  # DataFrame. 상위 10줄 중 label 1은 9줄
```

### D. contamination과 스케일링 ([13] [14])

```python
for c in (0.05, 0.10, 0.18, 0.25):
    model = IsolationForest(contamination=c, random_state=42).fit(X)   # fit이 모델을 돌려줌
    picked = model.predict(X) == -1                                    # ndarray bool
    np.array_equal(model.score_samples(X), df["score"].to_numpy())     # 스칼라 bool 4번 모두 True
X_scaled = StandardScaler().fit_transform(X)      # ndarray (220, 3)
```

잡은 줄은 11·22·40·55로 변하지만 점수는 그대로다. contamination은 자르는 선만 옮긴다. 스케일링 후에도 맞춤 26, 판정이 다른 줄 0.

### E. 새 데이터와 교차 확인 ([15] [16])

```python
new = pd.read_csv(NEW, encoding="utf-8-sig")      # DataFrame (40, 3). label 열 없음
X_new = new[FEATURES]                              # DataFrame
new["anomaly"] = (iso.predict(X_new) == -1).astype(int)   # 다시 fit하지 않고 기존 iso로 예측. 8줄
new["score"] = iso.score_samples(X_new)            # ndarray -> 열

only_z = df[(df["z_anom"] == 1) & (df["if_anom"] == 0)]   # DataFrame. Z만 잡은 5줄 (전부 label 1)
only_if = df[(df["if_anom"] == 1) & (df["z_anom"] == 0)]  # DataFrame. IF만 잡은 22줄 (label 0이 14, 1이 8)
```

같은 40개를 골라 비교하면 IsolationForest 26, 세 특징 Z(기준 정상 180줄, label을 씀) 38, 세 특징 Z(기준 전체 220줄, label 안 씀) 32다. label을 쓰지 않는 조건끼리 맞대면 32 대 26이다.

### F. 점검 리포트 ([17] [18] [20])

```python
df["anomaly"] = (pred == -1).astype(int)
anom_df = df[df["anomaly"] == 1].sort_values("score")     # DataFrame (40줄), 가장 이상한 줄이 위
main_col = anom_df[z_cols].abs().idxmax(axis=1).map(NAMES)  # Series (열 이름 -> 한글 이름)
```

점검 1순위 70번(rms Z 9.0). 2순위 54번은 rms가 가장 낮은 줄(Z -2.9)이고 label은 0이다.

## 4. 오류 없이 틀린 답이 나오는 함정

- predict의 -1/1을 label처럼 읽기: -1이 이상이다. `(pred == -1)`로 바꾸는 줄을 빼먹거나 `(pred == 1)`로 쓰면 에러 없이 결과가 뒤집힌다. 원본이 일부러 뒤집어 보인 결과는 "이상 개수 180, 맞춤 14"다.
- 기준선을 이상까지 섞은 전체 220줄로 세우기: rms 표준편차가 2.08배로 커져 기준선이 0.0866에서 0.1351로 올라가고, 넘는 점이 23개에서 5개로 줄어든다. 교재가 쓴 0.134 기준선이 이쪽이다.
- 한 특징(rms)만 보면 이상 17줄을 놓친다. 그중 16줄은 톤이 평소보다 2칸 넘게 높고, rms Z는 0.36~2.32로 임계값 3 아래에 있다. 세 특징 어디든 |Z| 3을 넘는 줄을 합치면 37줄이 맞는다.
- 임계값 2는 이상을 더 잡지만 정상 180줄 중 10줄(5.6%)에 헛경보를 낸다. 3은 헛경보 0이지만 17줄을 놓친다. 어느 쪽이 맞는지는 놓침과 헛경보 중 무엇이 비싼지로 정한다.
- contamination 0.18은 사람이 "이상이 대략 이 정도"라고 알려 주는 값이다. 바꿔도 점수는 그대로고 자르는 선만 옮겨져 잡은 줄·놓침·헛맞춤이 같이 움직인다. 0.05면 11줄만 잡고 놓침이 30이다.
- random_state를 안 적으면 나무가 매번 달라져 점수와 순위가 바뀐다. 원본은 42로 고정했다.
- 점수는 작을수록 이상이다. 원본은 `sort_values("score")`(오름차순)로 위에 올린다.
- 이상 점수가 낮다고 고장은 아니다: 2순위 54번은 소리가 가장 작은 줄인데 label은 0이다. IsolationForest만 잡은 정상(label 0) 14줄 중 8줄은 어느 특징이 평균보다 2칸 넘게 작은 쪽으로 벗어난 줄이다. Z-score와 IsolationForest를 같이 보면 한쪽만 잡은 줄(Z만 5, IF만 22)을 사람이 확인할 수 있다.
- 점수 상위 10줄 중 9줄이 진짜 이상이어도 나머지 하나(54번)는 정상이다. 점검 순위를 라벨 채점 전의 "근거 목록"으로 쓰고, 채점은 label이 있는 이 표에서만 된다.
- 교재 숫자와 다르게 나온다: 교재는 맞춤 약 27(27·13·13)이지만 sklearn 1.7.2·1.8.0·1.9.1에서 26·14·14다. 새 데이터 이상도 교재 약 10개, 실제 8개다. 교재 리포트 예시 번호(70·142·203·58·185)는 70번 말고 넷이 정상이다.
- 스케일링은 이 데이터에서 IsolationForest 결과를 바꾸지 않았다(판정이 다른 줄 0, 점수 차이 0.0). "스케일링을 해야 좋아진다"고 외우지 않는다.
- 참고: set(pred)를 찍으면 numpy 2에서는 `{np.int64(1), np.int64(-1)}`처럼 나온다.

## 5. 한 줄 정리

Z-score 기준선은 정상 줄로 세우고 한 특징이 아니라 세 특징을 합쳐 보며, IsolationForest는 label 없이 학습해 -1을 이상·점수 작은 쪽을 더 이상으로 읽고(label과 반대 표기 주의), 둘을 교차하면 한쪽만 잡은 줄을 사람이 확인할 수 있다.
