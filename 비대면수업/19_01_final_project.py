# ============================================
# 19-1. 제조 데이터 분석 종합 실습
# ============================================
# 새 문법을 배우는 날이 아니라, 따로 배운 것(Pandas · 결측 · 이상치 · 그래프)을
# 정해진 순서로 이어 붙여 결과물까지 만들어 보는 날.
# 함수 이름은 잊어도 되고 흐름을 손에 익히는 게 목표
# "열고, 살피고, 닦고, 재고, 그리고, 적는다"
#
# 결과물 두 개 = 정제 데이터셋(결측 0 · 중복 0 · 이상치 판단 완료) + 분석 리포트
# 데이터 두 개 = 공정 센서 데이터(수업은 SECOM) 로 한 바퀴, AI4I 로 한 바퀴 더
#
# ★ 수업 자료는 secom_샘플.csv 를 쓰는데 내 data 폴더에는 그 파일이 없어서
#   같은 생김새(측정시각 + sensor_01~20 + 판정, 302행 22열)인 19_열처리_공정.csv 로 따라 함.
#   그래서 PDF 정답에 적힌 숫자와 내 출력이 다른 곳이 있음. 주석 숫자는 전부 내 출력 기준.

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

plt.rcParams["font.family"] = "Malgun Gothic"  # 한글 글꼴
plt.rcParams["axes.unicode_minus"] = False  # 마이너스 부호 깨짐 방지


def dp(name):
    """
    실행 위치가 어디든 data 폴더를 찾아주는 작은 도우미 함수
    """

    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


PROC = dp("19_열처리_공정.csv")  # 빈 칸 많은 센서 데이터 (PDF 의 secom_샘플 자리)
AI4I = dp("19_ai4i_샘플.csv")  # 밀링머신 데이터
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "19_01")
os.makedirs(OUT, exist_ok=True)  # 그림 · 정제 파일 · 리포트는 전부 여기로
CLEAN = os.path.join(OUT, "19_열처리_정제완료.csv")

# ============================================
# 1. 분석 워크플로우 7단계
# ============================================
# STEP 1 불러오기    pd.read_csv()
# STEP 2 구조 파악   shape · info()
# STEP 3 결측치 처리 fillna · drop
# STEP 4 이상치·중복 IQR · duplicated
# STEP 5 통계·상관   describe · corr
# STEP 6 시각화      histplot · heatmap
# STEP 7 리포트      발견을 남이 이해할 말로 정리
#
# ★ 순서가 굳어진 이유 = 각 단계는 앞 단계 결과 위에서만 제대로 돌아감
#   결측을 그냥 두면 평균이 왜곡되거나 계산이 막힘 -> 그래서 통계보다 먼저
#   이상치를 그냥 두면 그래프 전체가 찌그러져 봐야 할 패턴이 가려짐 -> 그래서 시각화보다 먼저
# ★ 한 방향으로만 가는 건 아님. 통계 보다가 이상하면 전처리로 돌아가도 됨
# ★ 전처리(결측·이상치)가 전체 시간의 절반 이상. "데이터 분석의 80%는 청소"
#   그래프는 마지막에 잠깐임
print("=" * 60)
print("[1] 워크플로우 7단계")
steps = ["불러오기", "구조 파악", "결측치 처리", "이상치·중복", "통계·상관", "시각화", "리포트"]
for i, s in enumerate(steps, start=1):
    print(f"  STEP {i} {s}")

# ============================================
# 2. 데이터 배경 - 숫자 보기 전에 알고 갈 것
# ============================================
# SECOM = 반도체 공장 센서 데이터. 센서 수백 개가 온도·압력·전류를 계속 잼
#   행 하나 = 제품 하나가 라인을 지나가며 측정된 기록
#   열 하나 = 센서 하나의 값 (그래서 열이 많음)
#   판정    = 마지막 열. ★ 통과 -1 / 불량 +1 (PDF: 교육용 샘플도 같은 방식)
#
# 불균형 = 불량이 전체의 아주 일부. 잘 관리되는 공장은 대부분 정상이라 그럼
#   ★ 불량 그룹은 표본이 적어서 평균이 우연에 크게 흔들림 -> 그룹 통계 해석할 때 조심
# 결측치 = 센서가 고장 났거나 측정을 놓친 시점이 빈 칸으로 남은 것
# 이상치 = 센서 오작동일 수도, 실제 공정 문제 신호일 수도 있음
#   같은 숫자라도 둘 중 뭐냐에 따라 처리 방향이 달라짐

# ============================================
# 3. 첫 점검 다섯 가지 (실습 1 · 불러오기와 구조 진단)
# ============================================
# 어떤 데이터를 받아도 첫 5분에 기계적으로 하는 것
#   크기   df.shape              행, 열 개수
#   자료형 df.info()             숫자인지 글자인지
#   결측   df.isna().sum()       빈 칸이 어디에 얼마나
#   이상치 df.describe()         최솟값·최댓값 훑기 (온도 142도처럼 말이 안 되면 의심)
#   중복   df.duplicated().sum() 똑같은 줄. 있으면 그만큼 통계가 왜곡됨
# ★ 숫자 열인 줄 알았는데 글자로 들어와 있으면 계산이 막힘 -> 자료형 확인은 필수
print("=" * 60)
print("[3] 불러오기와 구조 진단")
df = pd.read_csv(PROC, encoding="utf-8-sig")
print("크기:", df.shape)  # (302, 22)
print(df.head())
df.info()  # sensor 20개는 float64, 판정은 int64, 측정시각만 글자
print(df["판정"].value_counts())  # -1: 282, 1: 20
# value_counts() = 값별 개수 세기. 판정 분포 볼 때 씀
# PDF 정답은 통과(-1) 285 · 불량(1) 17 인데 내 파일은 282 · 20
# 1 이 20개(6.6%)뿐이라 불균형이라는 설명과는 맞음
print("불량(1) 비율:", round((df["판정"] == 1).mean() * 100, 1), "%")
print("중복 줄:", df.duplicated().sum())  # 2

# ============================================
# 4. 요약 통계로 품질 진단 (실습 2)
# ============================================
# describe() = 숫자 열의 count · mean · std · min · 25% · 50% · 75% · max 를 한 번에
# ★ count 가 전체 행 수(302)보다 작은 열 = 결측이 있는 열
#   describe().loc['count'] 로 count 줄만 뽑아 보면 바로 보임
# 결측 비율 = df.isna().sum() / len(df) * 100
#   isna()          빈 칸이면 True
#   .sum()          열마다 True 개수
#   / len(df) * 100 전체 행 수로 나눠 퍼센트로
#   sort_values(ascending=False) 높은 순으로 정렬
print("=" * 60)
print("[4] 요약 통계와 결측 비율")
print(df.describe().T[["count", "mean", "min", "max"]].round(2))
cnt = df.describe().loc["count"]
print("count 가 302 보다 작은 열:", int((cnt < len(df)).sum()), "개")  # 16
ratio = (df.isna().sum() / len(df) * 100).round(1)
print(ratio.sort_values(ascending=False).head(7))
# sensor_12 40.4 / sensor_06 39.7 / sensor_18 39.7 <- 30% 초과 (PDF 와 같은 세 열)
# 그 다음은 sensor_11 25.5 / sensor_05 25.2 / sensor_17 25.2
print("빈 칸 전체:", df.isna().sum().sum())  # 746

# ============================================
# 5. 결측치 - 제거할까 채울까 (실습 3)
# ============================================
# 고르는 기준은 결측 비율
#   제거 df.drop(columns=...)    빈 칸이 너무 많은 열. 대부분 비었으면 정보가 거의 없음
#   대체 df.fillna(df.median())  일부만 빈 열. 채우는 게 데이터를 살리는 길
#
# 판단 흐름
#   1) 열별 결측률 계산 (isna() / len)
#   2) 기준선 30%
#   3) 초과 -> 제거 검토 (열 통째로 drop)
#   4) 이하 -> 중앙값으로 대체
# ★ 평균 말고 중앙값을 쓰는 이유 = 이상치에 덜 흔들림
# ★ 30% 는 절대 법칙이 아니라 처음 배울 때 기준점. 데이터와 상황에 따라 달라짐
print("=" * 60)
print("[5] 결측 처리")
drop_cols = ratio[ratio > 30].index.tolist()
print("제거할 열:", drop_cols)  # ['sensor_06', 'sensor_12', 'sensor_18']
df_clean = df.drop(columns=drop_cols)
df_clean = df_clean.fillna(df_clean.median(numeric_only=True))
# median(numeric_only=True) = 숫자 열만 중앙값 계산. 측정시각이 글자라서 안 붙이면 막힘
# fillna 에 열별 중앙값을 통째로 넘기면 열 이름끼리 맞춰서 채워 줌
print("남은 결측:", df_clean.isna().sum().sum())  # 0
print("열 수:", df.shape[1], "->", df_clean.shape[1])  # 22 -> 19
# ★ 처리하고 나면 꼭 검증. 결측이 0인지, 열 수가 줄었는지

# ============================================
# 6. 이상치 - 오류인가 신호인가 (실습 4 · IQR, 중복 제거, 저장)
# ============================================
# ★ 이상치는 무조건 지우는 값이 아님. 찾으면 먼저 판단
#   측정 오류 : 원인 센서 오작동 / 처리 제거·보정 / 예) 접촉 불량 스파이크
#   진짜 신호 : 원인 설비 이상   / 처리 보존·주목 / 예) 고장 전 진동 급증
#   처리 방법이 정반대. 판단 없이 지우면 고장 직전 신호 같은 결정적 정보도 같이 사라짐
#   예지보전에서는 이상치가 곧 고장 신호인 경우가 많아서 더 신중하게
#
# IQR = Q3 - Q1 (가운데 50% 가 퍼진 폭)
#   quantile(0.25) = Q1, quantile(0.75) = Q3
#   정상 범위 = Q1 - 1.5*IQR ~ Q3 + 1.5*IQR, 이 밖이면 이상치 후보
#   (v < low) | (v > high) 는 True/False 줄이라 .sum() 하면 개수
print("=" * 60)
print("[6] IQR 이상치 탐색")
# PDF 는 sensor_03 인데 내 파일의 sensor_03 은 범위 밖이 0개라 sensor_07 로 함
v = df_clean["sensor_07"]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
out7 = (v < low) | (v > high)
print("정상 범위:", round(low, 2), "~", round(high, 2))  # 14.68 ~ 27.35
print("이상치 개수:", int(out7.sum()))  # 6
print("이상치 값:", sorted(v[out7].tolist()))

print()
print("[6-1] 같은 계산을 센서 전부에")


def iqr_out(s):
    """IQR 정상 범위를 벗어났는지 True/False 로 돌려주는 함수 (위 계산 그대로)"""
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    return (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)


sensor_cols = [c for c in df_clean.columns if c.startswith("sensor")]
out_count = pd.Series({c: int(iqr_out(df_clean[c]).sum()) for c in sensor_cols})
print(out_count.sort_values(ascending=False).head(5))
# sensor_11 54 / sensor_09 41 / sensor_17 40 / sensor_05 36 / sensor_13 29
print(
    "sensor_11 채우기 전:", int(iqr_out(df["sensor_11"].dropna()).sum()),
    "-> 채운 뒤:", out_count["sensor_11"],
)  # 16 -> 54
# ★ sensor_11·05·17 은 결측이 25% 였던 열. 빈 칸을 전부 중앙값 하나로 채우니
#   가운데가 뭉쳐 IQR 이 좁아지고 범위 밖 개수가 늘어남 -> 개수만 보고 지우면 안 됨

print()
print("[6-2] 지우기 전에 판정과 같이 보기")
out9 = iqr_out(df_clean["sensor_09"])
bad = df_clean["판정"] == 1
print("sensor_09 이상치:", int(out9.sum()), "개 / 그중 불량:", int((out9 & bad).sum()))
print("이상치인 줄의 불량 비율:", round(bad[out9].mean() * 100, 1), "%")
print("나머지 줄의 불량 비율  :", round(bad[~out9].mean() * 100, 1), "%")
# 41개 중 20개가 불량(48.8%), 나머지 줄은 0.0% = 불량 20줄이 전부 sensor_09 범위 밖
# -> 오류가 아니라 신호 쪽. 지웠으면 불량 줄이 통째로 사라졌을 것. 그래서 안 지우고 둠

print()
print("[6-3] 중복 제거 후 저장")
df_final = df_clean.drop_duplicates()
print("행 수:", len(df_clean), "->", len(df_final))  # 302 -> 300
df_final.to_csv(CLEAN, index=False, encoding="utf-8-sig")
# index=False          왼쪽 번호(인덱스)는 파일에 안 씀
# encoding='utf-8-sig' 엑셀에서 열어도 한글이 안 깨짐
print("저장:", os.path.relpath(CLEAN, os.path.dirname(os.path.abspath(__file__))))

# ============================================
# 7. 기초 통계 · 그룹 통계 (실습 5)
# ============================================
# 통계는 어려운 수학이 아니라 데이터 성격을 읽는 도구
#   평균 · 중앙값 · 표준편차 -> 분포 모양
#   ★ 평균과 중앙값이 비슷하면 고른 분포, 크게 다르면 치우친 분포
#   상관 -> 어떤 값들이 함께 움직이는지 (온도 오를 때 진동도 오르나)
# groupby('판정')[열].agg(['mean', 'std']) = 판정 값별로 묶어 평균과 표준편차를 나란히
print("=" * 60)
print("[7] 기초 통계와 그룹 통계")
df = pd.read_csv(CLEAN, encoding="utf-8-sig")  # 저장한 정제 파일을 다시 읽어서 시작
for c in ("sensor_01", "sensor_03"):
    print(
        c,
        "평균", round(df[c].mean(), 2),
        "중앙값", round(df[c].median(), 2),
        "표준편차", round(df[c].std(), 2),
    )
# sensor_01 평균 75.54 · 중앙값 79.15 · 표준편차 22.4 -> 평균이 낮은 쪽으로 끌려감 (치우침)
# sensor_03 평균 329.73 · 중앙값 329.31 · 표준편차 6.62 -> 거의 같음 (고른 편)
print(df.groupby("판정")[["sensor_01", "sensor_09"]].agg(["mean", "std"]).round(2))
# sensor_01  -1: 75.00 / 21.14   1: 83.11 / 35.65
# sensor_09  -1: 859.51 / 1.84   1: 856.24 / 6.03
print(df["판정"].value_counts().to_dict())  # {-1: 280, 1: 20}
# ★ 불량은 20줄뿐. 평균 차이가 보여도 우연일 수 있다는 걸 같이 적어 둘 것

# ============================================
# 8. 상관 분석 (실습 6)
# ============================================
# ★ 상관은 인과가 아니다
#   아이스크림 판매와 익사 사고는 같이 늘지만 아이스크림이 원인은 아님
#   여름이라는 숨은 제3의 요인이 둘 다 끌어올린 것
#   강한 상관은 단서일 뿐이고, 원인은 추가 실험·도메인 지식으로 따로 확인
#
# select_dtypes(include=np.number) = 숫자 열만 고르기 (측정시각 같은 글자 열 제외)
# corr()                           = 열끼리의 상관계수 표 (-1 ~ 1)
# corr['판정'].abs().sort_values(ascending=False) = 판정과의 상관을 절댓값 큰 순으로
#   abs() 를 붙이는 이유 = 음의 상관도 크기가 크면 관련이 큰 것이라서
print("=" * 60)
print("[8] 판정과 상관이 큰 센서")
num_cols = df.select_dtypes(include=np.number).columns
corr = df[num_cols].corr()
print(corr["판정"].abs().sort_values(ascending=False).round(3).head())
# 판정 1.0 / sensor_09 0.33 / sensor_10 0.133 / sensor_03 0.118 / sensor_13 0.111
print("부호 그대로:", round(corr.loc["sensor_09", "판정"], 3))  # -0.33 (낮을수록 불량 쪽)

# ============================================
# 9. 시각화 (실습 7 · 분포, 이상치, 상관)
# ============================================
# 예쁜 그래프보다 맞는 그래프. 보고 싶은 게 정해지면 차트도 정해짐
#   값의 분포   -> 히스토그램 sns.histplot
#   이상치 범위 -> 박스플롯   sns.boxplot
#   두 값 관계  -> 산점도     sns.scatterplot
#   여러 상관   -> heatmap    sns.heatmap
# ★ 잘못 고른 차트는 패턴을 오히려 가림 (분포를 봐야 하는데 산점도를 그리면 헷갈림)
# heatmap 옵션: cmap='coolwarm' 은 파랑(음)~빨강(양), center=0 은 0 을 가운데 색으로
print("=" * 60)
print("[9] 그림 세 장")
sns.histplot(df["sensor_07"])
plt.title("sensor_07 분포")
plt.savefig(os.path.join(OUT, "01_sensor_07_분포.png"), dpi=120, bbox_inches="tight")
plt.show()
plt.close()

sns.boxplot(x=df["sensor_07"])
plt.title("sensor_07 이상치")
plt.savefig(os.path.join(OUT, "02_sensor_07_박스플롯.png"), dpi=120, bbox_inches="tight")
plt.show()
plt.close()

plt.figure(figsize=(10, 8))
sns.heatmap(df[num_cols].corr(), cmap="coolwarm", center=0)
plt.title("센서 상관 heatmap")
plt.savefig(os.path.join(OUT, "03_센서_상관_heatmap.png"), dpi=120, bbox_inches="tight")
plt.show()
plt.close()
print("저장한 그림:", sorted(f for f in os.listdir(OUT) if f[:2] in ("01", "02", "03")))

# ============================================
# 10. 분석 리포트 - 개요 · 전처리 · 발견 · 결론
# ============================================
# 1) 개요   데이터 크기·성격과 분석 목적
# 2) 전처리 무엇을 얼마나 왜 처리했는지. ★ 근거가 가장 중요 (왜 그렇게 했는지 한 줄)
# 3) 발견   통계·시각화로 찾은 사실. 막연하게 말고 센서 이름과 숫자로
#           시각화 인사이트는 실제로 본 것만 (분포 치우침, heatmap 진한 칸)
# 4) 결론   ★ 좋은 결론 = 데이터 사실 + 다음 행동
#           "sensor_09 가 불량과 상관이 높음"        <- 사실만 나열, 그냥 보고서
#           "sensor_09 를 우선 점검 대상으로"        <- 행동까지, 의사결정을 돕는 제안
# 다 쓰면 개요부터 결론까지 흐름이 자연스러운지 한 번 읽어 보기
print("=" * 60)
print("[10] 리포트")
g9 = df.groupby("판정")["sensor_09"].mean().round(2)
m9 = iqr_out(df["sensor_09"])  # 정제 후 300행 기준으로 다시 셈
n9, n9_bad = int(m9.sum()), int((m9 & (df["판정"] == 1)).sum())
report = f"""열처리 공정 데이터 분석 리포트

1. 개요
- 공정 센서 데이터 원본 302행 22열 (측정시각, 센서 20개, 판정)
- 중복 제거 뒤 판정 -1 {int((df['판정'] == -1).sum())}건 / 1 {int((df['판정'] == 1).sum())}건. 불량과 관련 있는 센서를 찾는 것이 목적

2. 전처리 요약
- 결측 30% 초과 열 제거: {', '.join(drop_cols)} (비어 있는 칸이 많아 정보가 부족)
- 남은 열의 결측은 중앙값으로 대체 (이상치에 덜 흔들리는 값)
- 완전히 같은 줄 2개 제거 -> 300행 19열
- IQR 밖 값은 지우지 않음 (sensor_09 는 범위 밖 {n9}줄 중 {n9_bad}줄이 불량)

3. 통계·시각화 발견
- 판정과 상관 절댓값 1위 sensor_09 ({round(corr.loc['sensor_09', '판정'], 3)}), 2위 sensor_10 ({round(corr.loc['sensor_10', '판정'], 3)})
- sensor_09 그룹 평균: 통과 {g9[-1]} / 불량 {g9[1]}
- sensor_01 은 평균 {round(df['sensor_01'].mean(), 2)} · 중앙값 {round(df['sensor_01'].median(), 2)} 로 낮은 쪽에 치우친 분포
- 불량 표본이 20건뿐이라 그룹 평균은 우연에 흔들릴 수 있음. 상관은 인과가 아님

4. 정비 판단 결론
- sensor_09 를 우선 점검 대상으로 지정하고 다음 정비 우선순위에 반영
- 이상치와 불량이 같이 나온 센서는 매일 모니터링
"""
print(report)
with open(os.path.join(OUT, "열처리_리포트.txt"), "w", encoding="utf-8") as f:
    f.write(report)

# ============================================
# 11. 새 데이터에 같은 흐름 반복 - AI4I (실습 8)
# ============================================
# 뼈대(7단계)는 데이터가 바뀌어도 같고, 데이터 성격에 따라 단계별 비중만 달라짐
#   결측이 많으면 전처리에 무게, 그룹이 분명하면 그룹 비교에 무게
#
# AI4I = 밀링머신(금속을 깎는 공작기계) 데이터
#   측정값   온도 · 회전속도 · 토크 · 공구마모
#   제품타입 L / M / H 품질 등급 (범주형) -> 그룹 기준
#   고장여부 정상 0 / 고장 1
#   ★ 0과 1의 평균이 곧 고장 비율 -> groupby(...)['고장여부'].mean() 이 바로 고장률
#
#   특성       SECOM               AI4I
#   설비       반도체 공정         밀링머신
#   컬럼 수    많음 (22개)         적음
#   결측치     많음                거의 없음
#   그룹 기준  판정 (통과/불량)    제품타입 (L/M/H)
#   -> 전처리는 가볍게, 그룹 비교는 풍부하게
print("=" * 60)
print("[11] AI4I 진단")
ai = pd.read_csv(AI4I, encoding="utf-8-sig")
print(ai.shape, "/ 결측", ai.isna().sum().sum())  # (800, 8) / 결측 0
print(ai["제품타입"].value_counts().to_dict())  # {'L': 410, 'M': 229, 'H': 161}

print()
print("[11-1] 전처리 - 결측이 없으니 이상치·중복·타입만")
t_out = iqr_out(ai["토크_Nm"])  # IQR 코드는 6번과 똑같음. 열 이름만 바뀜
print("토크 이상치:", int(t_out.sum()), "개 / 그중 고장:", int(ai.loc[t_out, "고장여부"].sum()))
# 6개, 그중 고장 0 -> 이 표본에서는 토크 이상치가 고장과 같이 나오지 않음
# ★ 여기서도 무조건 지우지 말고 고장과 관련 있는지부터 따져 보기
print("중복 줄:", ai.duplicated().sum())  # 0
print("제품타입 자료형:", ai["제품타입"].dtype)
# PDF 는 object 라고 하는데 내 pandas(3.x)에서는 str 로 찍힘
# 어느 쪽이든 글자 열이라 평균 계산(numeric_only=True)에서는 빠짐

print()
print("[11-2] 제품타입별 그룹 비교")
print(ai.groupby("제품타입")["고장여부"].mean().round(3))  # H 0.075 / L 0.054 / M 0.061
print(ai.groupby("제품타입").mean(numeric_only=True).drop(columns="UID").round(2))
# 판정으로 묶던 것과 방식은 같고 묶는 기준만 제품타입으로 바뀜
# 공구마모 평균은 H 143.66 / L 128.21 / M 120.75

print()
print("[11-3] 고장여부와 상관이 큰 측정값")
nc = ai.select_dtypes(include=np.number).columns
ai_corr = ai[nc].corr()
print(ai_corr["고장여부"].abs().sort_values(ascending=False).round(3).head(3))
# 고장여부 1.0 / 공구마모_min 0.22 / 토크_Nm 0.093
print("공구마모 평균 (고장 0 / 1):", ai.groupby("고장여부")["공구마모_min"].mean().round(1).to_dict())
print("공기온도-공정온도:", round(ai_corr.loc["공기온도_K", "공정온도_K"], 2))  # 0.89
print("회전속도-토크   :", round(ai_corr.loc["회전속도_rpm", "토크_Nm"], 2))  # -0.04
# PDF: 공정 온도가 공기 온도보다 높고, 회전속도와 토크는 보통 반대로 움직인다고 함
# 내 파일에서는 온도 평균 300.0 K / 310.0 K 로 맞는데, 회전속도-토크는 -0.04 로 거의 안 보임

# heatmap - 컬럼이 적어서 annot=True 로 칸마다 숫자까지 같이 찍을 수 있음
# SECOM 은 익명 번호였는데 AI4I 는 공구마모·토크처럼 이름이 분명해서 해석이 쉬움
# UID 는 일련번호라 의미 없는 칸
plt.figure(figsize=(8, 6))
sns.heatmap(ai_corr, cmap="coolwarm", center=0, annot=True, fmt=".2f")
plt.title("AI4I 측정값 상관 heatmap")
plt.savefig(os.path.join(OUT, "04_ai4i_상관_heatmap.png"), dpi=120, bbox_inches="tight")
plt.show()
plt.close()

print()
print("[11-4] AI4I 리포트 - 같은 4단 구조")
rate = ai.groupby("제품타입")["고장여부"].mean().round(3)
wear = ai.groupby("고장여부")["공구마모_min"].mean().round(1)
ai_report = f"""AI4I 밀링머신 데이터 분석 리포트

1. 개요
- 밀링머신 데이터 800행 8열, 고장 {int(ai['고장여부'].sum())}건 ({round(ai['고장여부'].mean() * 100, 1)}%)

2. 전처리 요약
- 결측 0, 중복 0 이라 채우거나 지운 것 없음
- 토크 IQR 밖 6건은 고장이 한 건도 없어 그대로 둠

3. 통계·시각화 발견
- 타입별 고장 비율 H {rate['H']} / M {rate['M']} / L {rate['L']}
- 고장여부와 상관이 가장 큰 측정값은 공구마모 ({round(ai_corr.loc['공구마모_min', '고장여부'], 2)})
- 공구마모 평균: 정상 {wear[0]}분 / 고장 {wear[1]}분

4. 결론
- 공구마모가 일정 수준을 넘으면 교체하도록 점검 주기를 정함
- H 타입은 고장 비율이 가장 높아 따로 지켜봄 (H 161건 중 고장 {int(ai.loc[ai['제품타입'] == 'H', '고장여부'].sum())}건이라 표본은 적음)
"""
print(ai_report)
with open(os.path.join(OUT, "ai4i_리포트.txt"), "w", encoding="utf-8") as f:
    f.write(ai_report)

# ============================================
# 12. 두 데이터 분석, 무엇이 같고 달랐나
# ============================================
#   항목        같았던 것     달랐던 것
#   흐름        7단계 동일    없음
#   전처리      절차 동일     결측 비중
#   그룹 비교   방식 동일     판정 vs 타입
#   리포트      4단 구조 동일 담긴 내용
# 마지막 활동 = 두 리포트를 나란히 놓고 같은 점·다른 점을 한 줄씩 적은 뒤 옆 사람과 공유
print("=" * 60)
print("[12] 두 데이터 나란히")
compare = pd.DataFrame(
    {
        "열처리 공정": [df.shape[0], df.shape[1], 746, len(drop_cols), 2, "판정"],
        "AI4I": [ai.shape[0], ai.shape[1], int(ai.isna().sum().sum()), 0, 0, "제품타입"],
    },
    index=["정제 후 행", "정제 후 열", "원본 빈 칸", "제거한 열", "중복 줄", "그룹 기준"],
)
print(compare)
