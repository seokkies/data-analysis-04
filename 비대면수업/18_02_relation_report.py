# ============================================
# 18-2. Seaborn 기초 - 관계 분석과 시각화 리포트
#   PART 1  scatterplot 으로 두 변수의 관계 보기
#   PART 2  상관계수와 heatmap
#   PART 3  그래프를 모아 리포트로 (subplots · savefig · 문장 정리)
# ============================================
# 18-1 과 같은 이유로 equipment_sensor.csv 대신 data/18_열처리.csv 를 씀.
# 강의 자료의 온도-전류(+0.51), 온도-진동(+0.31), 온도-압력(-0.24) 자리에
# 이 파일의 소입로온도-제어출력 같은 쌍을 넣었고, 주석의 수치는 전부 이 파일에서 나온 값.

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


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


HEAT = dp("18_열처리.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "18_02")
os.makedirs(OUT, exist_ok=True)


def fin(name):
    """그림 저장 -> 화면에 띄우기 -> 닫기. 순서를 바꾸면 안 되는 이유는 11번"""
    plt.savefig(os.path.join(OUT, name), dpi=150, bbox_inches="tight")
    plt.show()
    plt.close()


# set_theme 가 글꼴을 기본값으로 되돌리니 폰트 두 줄은 그 뒤에.
# (koreanize_matplotlib 을 깔았으면 import koreanize_matplotlib 한 줄로 대체 가능)
sns.set_theme(style="whitegrid")
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(HEAT, encoding="utf-8-sig")
print("=" * 60)
print("[0] shape:", df.shape, "/ 열:", df.columns.tolist())

# ============================================
# 1. 두 변수의 관계와 산점도 - scatterplot 기본
# ============================================
# 관계 = 한 값이 변할 때 다른 값도 함께 변하는지.
#   18-1 은 온도면 온도 하나씩(단변량), 여기부터는 둘을 같이(이변량) 봄
# 관계를 알면 좋은 점
#   한 센서로 다른 센서 상태를 짐작할 수 있음
#   ★ 평소 같이 움직이던 값이 따로 놀기 시작하면 그 자체가 이상 신호
#   어떤 조건이 겹칠 때 고장이 잘 나는지 찾는 출발점
#
# 산점도 = 가로축에 한 변수, 세로축에 다른 변수를 두고 측정값 하나를 점 하나로 찍은 것
#   온도 860, 출력 80 이면 (860, 80) 자리에 점. 297줄이면 점도 297개
#   ★ 점 하나가 아니라 점들이 만드는 전체 모양을 읽음. 점이 많을수록 모양이 또렷함
#
# 모양 세 가지
#   오른쪽 위로 올라감   양의 관계. 한쪽이 커지면 다른 쪽도 커짐
#   오른쪽 아래로 내려감 음의 관계. 한쪽이 커지면 다른 쪽은 작아짐
#   방향 없이 동그랗게   뚜렷한 관계 없음
#
# sns.scatterplot(data=df, x="소입로온도", y="제어출력")
#   x, y  둘 다 숫자형 컬럼. histplot 은 x 하나면 됐지만 여기는 두 축이 다 필요
print("=" * 60)
print("[1] 소입로온도-제어출력: 온도가 높을수록 출력이 낮아지는 우하향")
print("    온도 하위 5줄의 평균 출력:", round(df.nsmallest(5, "소입로온도")["제어출력"].mean(), 1))
print("    온도 상위 5줄의 평균 출력:", round(df.nlargest(5, "소입로온도")["제어출력"].mean(), 1))

sns.scatterplot(data=df, x="소입로온도", y="제어출력")
plt.title("소입로온도와 제어출력의 관계")
plt.xlabel("소입로온도(℃)")
fin("01_scatter_기본.png")

# ============================================
# 2. 산점도 쓸 때 챙길 것 - 축 배치, 축 이름, alpha, 범주형 자리
# ============================================
# 축 배치  원인이 될 변수를 x, 결과가 될 변수를 y 에 두는 게 관행
#          축을 바꿔도 관계 자체는 그대로고 읽는 관점만 달라짐
# 축 이름  두 축이 다 의미가 있어서 어느 축이 무엇인지 헷갈리면 그래프를 잘못 읽음. 단위까지
# alpha=0.5  점이 겹칠 때 반투명으로. 몰린 곳은 진하게, 흩어진 곳은 연하게 -> 밀도까지 보임
# ★ 범주형은 x·y 가 아니라 hue 자리에. 라인을 x 에 넣으면 세로줄 몇 개로만 늘어서서 관계를 못 읽음

# 실습 1 - alpha 로 겹친 점 처리, 제목과 축 이름
sns.scatterplot(data=df, x="소입로온도", y="세정기", alpha=0.5)
plt.title("소입로온도와 세정기의 관계")
plt.xlabel("소입로온도(℃)")
plt.ylabel("세정기")
fin("02_scatter_alpha.png")

# 범주형을 x 에 넣으면 이렇게 됨 (세로줄 3개)
sns.scatterplot(data=df, x="라인", y="제어출력")
plt.title("범주형을 x 에 넣은 산점도 - 세로줄만 생김")
fin("02_scatter_범주x.png")
print("=" * 60)
print("[2] x 에 라인을 넣으면 가로 위치가", df["라인"].nunique(), "곳뿐 -> 관계를 읽을 수 없음")

# ============================================
# 3. hue 로 위험 영역 찾기, 방향과 강도 읽기
# ============================================
# hue="판정"  점마다 판정별로 색을 입힘
#   불량 점이 한 영역에 몰려 있으면 그 조건에서 불량이 잘 생긴다는 패턴 = 위험 구간
#   센서값이 그 영역에 들어갈 때 미리 경고할 수 있음 -> 고장 예측의 첫 단서
#
# 방향만 보지 말고 강도도 같이
#   강한 관계  점들이 한 줄로 빽빽하게 모임
#   약한 관계  점들이 넓게 퍼짐
#
# 이 파일에서 보이는 것
#   소입로온도-제어출력  또렷한 우하향이라 강한 음의 관계 (-0.74)
#   건조출력-CP값        살짝 내려가지만 거의 퍼져 있음 (-0.10)
#   소입로온도-세정기    방향 없이 흩어짐 (+0.03)
#   양의 관계가 뚜렷한 쌍은 이 파일에 없음. 제일 큰 게 제어출력-건조출력 +0.09
#   이상 점은 가운데가 아니라 양쪽 끝에 몰림 - 온도가 낮고 출력이 100 근처인 쪽, 온도가 높고 출력이 0 근처인 쪽
print("=" * 60)
print("[3] 판정별 소입로온도·제어출력 범위")
print(df.groupby("판정")[["소입로온도", "제어출력"]].agg(["min", "max"]))
edge = df[(df["소입로온도"] < 855) | (df["소입로온도"] > 866)]
print("    온도 855 미만 또는 866 초과:", len(edge), "건 / 판정", edge["판정"].value_counts().to_dict())

sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정")
plt.title("판정별 소입로온도-제어출력 관계")
plt.xlabel("소입로온도(℃)")
fin("03_scatter_hue.png")

# 실습 2 - 다른 쌍에서도 이상 점이 어디 몰리는지
sns.scatterplot(data=df, x="소입로온도", y="CP값", hue="판정")
plt.title("판정별 소입로온도-CP값 관계")
plt.xlabel("소입로온도(℃)")
fin("03_scatter_hue_cp.png")

# ============================================
# 4. 상관계수 - 관계를 숫자 하나로
# ============================================
# 상관계수 = 두 변수의 관계를 -1 ~ +1 사이 숫자 하나로 나타낸 것
#   부호 = 방향. + 면 같이 오름, - 면 반대로 움직임
#   크기 = 강도. 1 에 가까울수록 강하고 0 에 가까울수록 약함
# 강의 자료 기준(절댓값) - 0.7 이상 강함 / 0.4~0.7 중간 / 0.2~0.4 약함
# ★ 상관계수가 높다고 한 변수가 다른 변수의 "원인" 이라는 뜻은 아님. 같이 움직인다는 것까지만
#
# df["a"].corr(df["b"])  두 열 사이 상관계수 하나


def grade(r):
    """절댓값으로 강도를 말로 바꿈. 0.2 미만은 강의 자료에 구간이 없어서 그대로 적음"""
    a = abs(r)
    if a >= 0.7:
        return "강함"
    if a >= 0.4:
        return "중간"
    if a >= 0.2:
        return "약함"
    return "0.2 미만"


print("=" * 60)
print("[4] 쌍별 상관계수")
for a, b in [("소입로온도", "제어출력"), ("건조출력", "CP값"), ("소입로온도", "세정기")]:
    r = df[a].corr(df[b])
    print(f"    {a}-{b}: {r:+.2f} ({'양' if r > 0 else '음'}, {grade(r)})")

# ============================================
# 5. df.corr() - 상관행렬
# ============================================
# corr = df.corr(numeric_only=True)
#   숫자 컬럼끼리 모든 쌍의 상관계수를 한 번에 계산한 표 = 상관행렬
#   numeric_only=True  글자형 컬럼(라인·판정)은 자동으로 빼라
#   변수가 5개면 쌍은 10개
# 규칙 두 가지
#   대각선은 항상 1.00 (자기 자신과는 완벽하게 같이 움직임)
#   대각선 기준 위아래가 대칭 (온도-출력 = 출력-온도) -> 절반만 봐도 됨
corr = df.corr(numeric_only=True)
n = len(corr)
print("=" * 60)
print("[5] 상관행렬")
print(corr.round(2))
print("    대각선이 전부 1 인가:", bool(np.allclose(np.diag(corr), 1)))
print("    위아래 대칭인가    :", bool(np.allclose(corr, corr.T)))
print("    변수", n, "개 -> 쌍", n * (n - 1) // 2, "개")

# ============================================
# 6. heatmap 기본 - 상관행렬을 색으로
# ============================================
# 변수가 10개면 100칸. 숫자 표를 일일이 비교하는 건 사람이 못함 -> 칸을 값에 따라 색칠
# 상관행렬을 색칠한 그래프가 heatmap(열 지도)
#   진한 빨강 = 강한 양 / 연한 색(흰색 근처) = 0 근처, 약함 / 진한 파랑 = 강한 음
#   (이 색은 7번의 cmap="coolwarm" 을 줬을 때. 옵션 없이 그리면 기본 색이라 밝을수록 큰 값)
#
# ★ sns.heatmap(corr) - 원본 df 가 아니라 corr 결과를 통째로 넣음. 제일 많이 헷갈리는 부분
# 주의
#   figsize 를 넉넉히. 변수가 많으면 칸이 작아지니 (8,6), (10,8) 식으로 키움
#   행·열 이름이 한글 컬럼명이라 한글 폰트 설정이 꼭 돼 있어야 함
print("=" * 60)
print("[6] heatmap 에 원본 df 를 넣으면")
try:
    sns.heatmap(df)
except ValueError as e:
    print("    ValueError:", e)
plt.close()

plt.figure(figsize=(8, 6))
sns.heatmap(corr)
plt.title("센서 상관관계 (옵션 없음)")
fin("06_heatmap_기본.png")

# ============================================
# 7. annot · fmt · cmap · center - 상관 heatmap 완성형
# ============================================
# annot=True       각 칸에 숫자 표시
# fmt=".2f"        소수 둘째 자리까지. 빼면 -0.0072, 0.088 처럼 칸마다 자릿수가 들쭉날쭉함 (annot 과 한 세트)
# cmap="coolwarm"  빨강 = 양, 파랑 = 음
# center=0         0 을 색의 한가운데(흰색)로. ★빠지면 약한 음도 진하게 보여서 오해함
# 색으로 전체를 훑고, 관심 있는 칸은 숫자로 정확히 확인
plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f")
plt.title("센서 상관관계 (annot, fmt 만)")
fin("07_heatmap_annot.png")

# 실습 3 - 완성형으로 그리고 강한 쌍을 정리
plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("센서 상관관계")
fin("07_heatmap_완성.png")

pairs = []
for i in range(n):
    for j in range(i + 1, n):  # 대칭이라 대각선 위쪽 절반만
        pairs.append((corr.index[i], corr.columns[j], corr.iloc[i, j]))
pairs.sort(key=lambda t: -abs(t[2]))
print("=" * 60)
print("[7] 대각선을 뺀 쌍을 절댓값 큰 순으로")
for a, b, r in pairs[:4]:
    print(f"    {a}-{b}: {r:+.2f} ({grade(r)})")
print("    절댓값 0.2 이상인 쌍:", sum(abs(r) >= 0.2 for _, _, r in pairs), "개 / 전체", len(pairs))

# ============================================
# 8. 어떤 그래프를 언제 쓰나
# ============================================
# 두 가지만 따지면 정해짐 - 무엇을 보려는가(분포·비교·관계) / 어떤 데이터인가(숫자형·범주형)
#   분포 모양        숫자 1개        histplot
#   요약 · 이상치    숫자 1개        boxplot
#   범주별 개수      범주            countplot
#   범주별 평균      범주 + 숫자     barplot
#   두 변수 관계     숫자 2개        scatterplot
#   여러 변수 관계   숫자 여러 개    heatmap
chart = {
    "분포 모양": "histplot",
    "요약 · 이상치": "boxplot",
    "범주별 개수": "countplot",
    "범주별 평균": "barplot",
    "두 변수 관계": "scatterplot",
    "여러 변수 관계": "heatmap",
}
print("=" * 60)
print("[8] 보려는 것 -> 그래프")
for want, func in chart.items():
    print(f"    {want:<10} -> sns.{func}")

# ============================================
# 9. EDA 와 시각화 리포트 - 구성 순서, 제목 · 축 · 단위
# ============================================
# EDA(Exploratory Data Analysis) = 데이터를 그래프로 탐색하는 과정. 분포·이상치·관계로 패턴 찾기
# 시각화 리포트 = 발견한 것을 그래프와 함께 정리한 보고서
# ★ 그래프는 수단이고 발견과 전달이 목적. 좋은 리포트는 그래프가 많은 게 아니라 핵심 발견이 분명한 것
#
# 구성 순서 (큰 그림에서 점점 자세하게. 보는 사람이 길을 안 잃음)
#   전체 파악        데이터 규모, 범주별 개수        countplot
#   한 변수씩 분포   정상 범위와 이상치              histplot · boxplot
#   범주별 비교      라인·판정별 차이                boxplot(hue) · barplot
#   변수 간 관계     같이 움직이는 센서              scatterplot · heatmap
#
# 그래프마다 빠짐없이
#   plt.title()               무엇을 보여 주는지. 여러 장이 모이면 제목 없이는 구분이 안 됨
#   plt.xlabel() / ylabel()   각 축이 무슨 값인지
#   단위                      온도(℃), 개수. 없으면 값 크기를 오해함
#   제목에 목적까지 - "온도 분포" 보다 "온도 분포 - 정상 범위 확인" 이 긴 설명을 대신함
#   컬럼명이 한글이라 폰트 설정이 안 돼 있으면 라벨이 깨져서 전달 실패
sns.histplot(data=df, x="소입로온도", bins=20, kde=True)
plt.title("소입로온도 분포 - 정상 범위 확인")
plt.xlabel("소입로온도(℃)")
plt.ylabel("개수")
fin("09_제목_축_단위.png")
print("=" * 60)
print("[9] 제목에 목적, 축 이름에 단위까지 넣은 그래프 저장")

# ============================================
# 10. subplots - 여러 그래프를 한 화면에
# ============================================
# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
#   1, 2      행 수, 열 수 -> 가로로 2칸
#   ax1, ax2  각 칸. sns 함수에 ax=ax1 처럼 줘서 그릴 자리를 정함 (★ax 지정이 핵심)
# ax1.set_title("...")   칸별 제목
# plt.tight_layout()     칸 사이 간격 자동 조정. 빼면 제목끼리 겹침 -> 습관처럼 마지막에
#
# ★ 강의 자료에는 전체 제목을 plt.title 로 단다고 돼 있는데, 돌려 보면 plt.title 은
#   마지막 칸(ax2)의 제목으로 들어감. 그림 전체에 거는 제목은 fig.suptitle
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
plt.title("plt.title 로 단 제목")
print("=" * 60)
print("[10] plt.title 이 들어간 곳 - ax1:", repr(ax1.get_title()), "/ ax2:", repr(ax2.get_title()))

sns.histplot(data=df, x="소입로온도", ax=ax1)
sns.boxplot(data=df, x="라인", y="세정기", ax=ax2)
ax1.set_title("소입로온도 분포")
ax2.set_title("라인별 세정기")
fig.suptitle("열처리 데이터 한눈에 보기")
plt.tight_layout()
fin("10_subplots.png")

# ============================================
# 11. savefig - 파일로 저장 (show 보다 먼저)
# ============================================
# plt.savefig("리포트.png", dpi=150, bbox_inches="tight")
#   dpi=150               선명도. 150 이나 300
#   bbox_inches="tight"   바깥 여백 잘라내기
# ★ 순서: 그래프 그리기 -> savefig -> show.
#   show 를 하면 그림이 메모리에서 비워져서, 그 뒤에 savefig 하면 빈 이미지가 저장됨
# 형식은 확장자로 정함
#   .png  글자가 또렷함. 리포트용은 보통 이것
#   .jpg  용량이 작음. 사진 같은 이미지에 맞음
#   .pdf  벡터 형식이라 인쇄할 때 깔끔함
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("센서 상관관계")
path = os.path.join(OUT, "11_리포트.png")
plt.savefig(path, dpi=150, bbox_inches="tight")
plt.show()
plt.close()
print("=" * 60)
print("[11] 저장:", os.path.basename(path), "/", os.path.getsize(path), "바이트")

# ============================================
# 12. 리포트에 넣을 그래프 고르기, 발견을 문장으로
# ============================================
# 다 넣지 말기  EDA 때 그린 수십 장을 다 넣으면 뭐가 핵심인지 안 보임. 발견이 담긴 것만
# 보는 사람    같은 데이터라도 누가 보느냐에 따라 중요한 그래프가 다름
#   설비 담당자  이상치·위험 구간 -> boxplot, 산점도
#   경영진       라인별 비교 같은 큰 그림 -> barplot, countplot
#
# 그래프만 있으면 반쪽. 그래프마다 알아낸 것을 글로 적어야 리포트가 됨
#   사실  그래프에서 직접 읽히는 것      "진동에 이상치 6개"
#   의미  그 사실이 뜻하는 것            "일부 설비에서 비정상 진동"
#   행동  다음에 할 일 제안              "해당 설비 우선 점검"
#
# ★ 단정하지 않기 - 그래프가 실제로 보여 준 것만 적음
#   "온도가 전류의 원인이다"         -> "온도와 전류는 함께 높아지는 경향"
#   "이 설비는 고장이다"             -> "이 설비의 진동이 정상 범위 밖"
#   "고온은 반드시 불량을 만든다"    -> "고온 영역에 불량이 몰림"
#   heatmap 이 보여 준 건 같이 움직인다는 것뿐. 원인은 알려 주지 않음
bad = df[df["판정"] == "이상"]
ok = df[df["판정"] == "정상"]
r = df["소입로온도"].corr(df["제어출력"])
print("=" * 60)
print("[12] 이 파일에서 읽은 것을 사실 -> 의미 -> 행동으로")
print(
    f"    사실: 이상 {len(bad)}건의 소입로온도는 전부 {bad['소입로온도'][bad['소입로온도'] < 860].max()} 이하"
    f" 또는 {bad['소입로온도'][bad['소입로온도'] > 860].min()} 이상."
    f" 정상은 {ok['소입로온도'].min()}~{ok['소입로온도'].max()}"
)
print("    의미: 온도가 평소 범위를 벗어난 구간과 이상 판정이 겹침")
print("    행동: 온도가 그 범위 밖으로 나간 구간부터 확인")
print(f"    사실: 소입로온도와 제어출력의 상관계수 {r:.2f}")
print("    의미: 온도가 높을수록 제어출력이 낮은 경향 (어느 쪽이 원인인지는 이 그래프로 알 수 없음)")

# ============================================
# 13. 실습 4 · 5 · 6 - 종합 리포트
# ============================================
# 실습 4 - 개수 · 분포 · 박스플롯을 가로 3칸에. 여러 칸이면 axes[0], axes[1] 처럼 번호로
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False, ax=axes[0])
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[1])
sns.boxplot(data=df, y="세정기", ax=axes[2])
axes[0].set_title("라인별 데이터 개수")
axes[1].set_title("소입로온도 분포")
axes[2].set_title("세정기 박스플롯")
plt.tight_layout()
fin("13_리포트_분포.png")

# 실습 5 - 판정별 산점도와 상관 heatmap 을 가로 2칸에
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[0])
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1])
axes[0].set_title("판정별 소입로온도-제어출력")
axes[1].set_title("센서 상관관계")
plt.tight_layout()
fin("13_리포트_관계.png")

# 실습 6 - 분포 · 박스 · 관계 · 상관을 2x2 로 모아 저장. 2줄 이상이면 axes[행][열]
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[0][0])
sns.boxplot(data=df, x="라인", y="세정기", ax=axes[0][1])
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[1][0])
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1][1])
axes[0][0].set_title("소입로온도 분포 - 정상 범위 확인")
axes[0][1].set_title("라인별 세정기 - 이상치 위치")
axes[1][0].set_title("판정별 소입로온도-제어출력 - 이상이 몰린 영역")
axes[1][1].set_title("센서 상관관계")
plt.tight_layout()
report = os.path.join(OUT, "시각화_리포트.png")
plt.savefig(report, dpi=150, bbox_inches="tight")  # show 보다 먼저
plt.show()
plt.close()
print("=" * 60)
print("[13] 리포트 저장:", os.path.basename(report), "/", os.path.getsize(report), "바이트")
