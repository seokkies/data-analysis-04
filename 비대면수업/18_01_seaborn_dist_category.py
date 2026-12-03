# ============================================
# 18-1. Seaborn 기초 - 분포와 범주 시각화
#   PART 1  histplot 으로 분포 읽기 (bins · kde · hue)
#   PART 2  boxplot 으로 이상치, countplot · barplot 으로 범주 비교
# ============================================
# 강의 자료는 equipment_sensor.csv(온도·압력·진동·전류·습도 / 설비라인 / 판정)를 쓰는데
# 그 파일이 없어서 data/18_열처리.csv 로 바꿔서 따라 했음.
#   숫자형 5개: 소입로온도, 제어출력, 건조출력, 세정기, CP값
#   범주형 2개: 라인(주간·야간·특근), 판정(정상·이상)
# 그래서 주석에 적은 수치는 강의 자료 수치가 아니라 이 파일에서 직접 나온 값.

import os
import warnings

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
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "18_01")
os.makedirs(OUT, exist_ok=True)


def fin(name):
    """그림 저장 -> 화면에 띄우기 -> 닫기. 저장은 반드시 show 보다 먼저 (18-2 에서 다룸)"""
    plt.savefig(os.path.join(OUT, name), dpi=150, bbox_inches="tight")
    plt.show()
    plt.close()


# ============================================
# 0. 환경 준비 - import, set_theme, 한글 폰트
# ============================================
# pd · plt · sns 는 다들 쓰는 별명이라 마음대로 바꾸지 않음.
# sns.set_theme(style="whitegrid")  그날 작업 맨 처음에 한 번만. 그래프마다 반복 안 함
#   context="talk"                  발표용으로 글자를 키우는 옵션
#
# ★ 한글 제목이 네모로 깨지는 건 고장이 아니라 기본 글꼴에 한글 모양이 없어서임.
#   한글이 든 글꼴을 쓰라고 지정하면 끝. 윈도우는 Malgun Gothic, 맥은 AppleGothic
#   axes.unicode_minus=False 는 마이너스 부호가 네모로 나오는 걸 막는 줄
# ★ set_theme 가 글꼴 설정을 기본값으로 되돌림. 그래서 폰트 두 줄은 set_theme "뒤에" 둬야 함
#   (koreanize_matplotlib 을 깔았으면 import koreanize_matplotlib 한 줄로 대체 가능)
sns.set_theme(style="whitegrid")
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

print("=" * 60)
print("[0] 글꼴:", plt.rcParams["font.family"])

# ============================================
# 1. 왜 그림으로 보나, 왜 Seaborn 인가 + 데이터 구조 확인
# ============================================
# 사람은 숫자 비교에는 약하고 모양·색 차이에는 강함.
# 평균·표준편차만 보고 정상이라 했는데 그려 보니 일부 구간이 튀는 일이 흔함
# -> 시각화는 꾸미기가 아니라 신호를 빨리 찾는 분석 도구. 정상 모양을 알아야 이상이 보임
#
# Matplotlib = 다 되지만 색·축을 일일이 정해야 해서 손이 많이 감
# Seaborn    = 그 위에서 도는 도구. 장점은
#   코드가 짧음(함수 하나로 통계 그래프) / DataFrame 을 그대로 넣음 /
#   분포·박스플롯·heatmap 같은 통계 그래프가 기본으로 들어 있음
# ★ 둘은 같이 씀. 오늘 모든 그래프의 공통 패턴 -
#   sns.함수(...)  본체 그리기  ->  plt.title/xlabel  제목·축 이름  ->  plt.show()
#
# 데이터를 열면 shape · head · columns 부터 보고 숫자형/범주형을 나눔.
# ★ 어떤 그래프를 쓸지는 컬럼 유형에서 정해짐. 숫자형 -> 분포, 범주형 -> 개수·그룹별 값
df = pd.read_csv(HEAT, encoding="utf-8-sig")
num_cols = df.select_dtypes("number").columns.tolist()
cat_cols = [c for c in df.columns if c not in num_cols]

print("=" * 60)
print("[1] shape:", df.shape)
print(df.head(3))
print("    숫자형:", num_cols)
print("    범주형:", cat_cols)
print("    결측 합계:", int(df.isna().sum().sum()), "<- 강의 자료 파일은 압력 9 · 습도 18 결측")

# ============================================
# 2. 분포와 히스토그램 - histplot 기본
# ============================================
# 분포 = 값들이 어느 구간에 얼마나 모여 있는지.
#   "평소엔 이 근처에 모인다" 를 알아야 드문 값이 나왔을 때 이상하다고 말할 수 있음
#   -> 분포가 정상/이상을 가르는 잣대. 분석은 거의 다 분포 보기에서 시작
#
# 히스토그램이 만들어지는 순서
#   전체 범위를 같은 너비 구간으로 나눔 -> 구간마다 개수를 셈 -> 개수만큼 막대 높이
#
# ★ 히스토그램 vs 막대그래프 (가로축 뜻이 다름)
#   히스토그램  숫자 하나의 분포 / 가로축 = 연속 구간 / 막대가 붙어 있음
#   막대그래프  떨어진 범주의 크기 / 가로축 = 독립 범주 / 막대가 떨어져 있음
#
# sns.histplot(data=df, x="소입로온도")
#   data   DataFrame
#   x      볼 컬럼. ★숫자형만. 라인 같은 범주형은 다른 그래프로
# ★ 자주 틀리는 것 - 컬럼 이름 따옴표 빼먹기, 데이터에 없는 이름 쓰기 -> df.columns 로 확인
# 축 이름에는 단위까지 넣어야 값 크기를 안 헷갈림 (이 파일은 온도 말고는 단위를 몰라 이름만 씀)
print("=" * 60)
print("[2] 같은 일을 표로 - 소입로온도를 5구간으로 나눠 개수 세기")
print(df["소입로온도"].value_counts(bins=5, sort=False))

sns.histplot(data=df, x="소입로온도")
plt.title("소입로온도 분포")
plt.xlabel("소입로온도(℃)")
fin("02_hist_온도.png")

# 실습 1 - 다른 센서 하나를 그리고 제목·가로축·세로축까지
sns.histplot(data=df, x="건조출력")
plt.title("건조출력 분포")
plt.xlabel("건조출력")
plt.ylabel("개수")
fin("02_hist_건조출력.png")

# ============================================
# 3. bins - 구간(막대) 수 조절
# ============================================
# bins = 막대 개수. 작으면 뭉뚱그려지고 크면 잘게 쪼개짐
#   bins=5   봉우리 위치만 대략 보임
#   bins=20  봉우리와 꼬리가 다 보임
#   bins=50  막대가 띄엄띄엄, 빈 구간이 생김
# ★ 정답인 bins 는 없음. 300개쯤이면 15~30 이 무난하고, 바꿔 가며 잘 보이는 값을 찾는 게 정상
print("=" * 60)
print("[3] bins 5 / 20 / 50 을 나란히 그려 비교")
for b in [5, 20, 50]:
    sns.histplot(data=df, x="소입로온도", bins=b)
    plt.title(f"소입로온도 분포 bins={b}")
    plt.xlabel("소입로온도(℃)")
    fin(f"03_bins_{b}.png")

# ============================================
# 4. kde - 막대 위에 분포 곡선
# ============================================
# kde=True  각 값 위에 작은 언덕을 올려서 합친 부드러운 곡선
#   봉우리 위치로 전체 흐름을 봄. 봉우리가 둘이면 서로 다른 두 집단이 섞였을 수 있음
# ★ 곡선은 추정이라 실제로 값이 없는 구간에도 이어져 그려짐. 정확한 개수는 막대로 확인
#   -> 곡선(모양)과 막대(개수)를 같이 봐야 서로 약점이 메워짐
sns.histplot(data=df, x="소입로온도", bins=20, kde=True)
plt.title("소입로온도 분포 (곡선 포함)")
plt.xlabel("소입로온도(℃)")
fin("04_kde_온도.png")

# 실습 2 - bins 를 바꿔 가며 kde 까지
print("=" * 60)
print("[4] 실습 2: 건조출력 bins 10 / 20 / 40 + kde")
for b in [10, 20, 40]:
    sns.histplot(data=df, x="건조출력", bins=b, kde=True)
    plt.title(f"건조출력 분포 bins={b}")
    fin(f"04_kde_건조출력_{b}.png")

# ============================================
# 5. hue - 그룹별 분포를 색으로 겹쳐 보기
# ============================================
# hue="판정"  이 컬럼 값별로 색을 나눠 겹쳐 그림. 색과 범례는 자동
# ★ hue 에는 몇 가지로 딱 나뉘는 범주형만(판정·라인).
#   온도 같은 연속 숫자를 넣으면 색이 수백 가지가 돼서 못 봄
# 읽는 법 - 불량 분포가 양품보다 한쪽으로 치우쳐 있으면 그 센서가 고장 신호일 단서
#
# 이 파일에서는 이상이 12건뿐이라 막대가 아주 낮게 깔림(정상 285건).
# 그래도 위치는 보임 - 이상은 가운데가 아니라 양쪽 끝(855 아래, 866 위)에만 있음
print("=" * 60)
print("[5] 판정별 개수:", df["판정"].value_counts().to_dict())
print(df.groupby("판정")["소입로온도"].agg(["min", "max", "median"]))

sns.histplot(data=df, x="소입로온도", hue="판정", kde=True)
plt.title("판정별 소입로온도 분포")
plt.xlabel("소입로온도(℃)")
fin("05_hue_온도.png")

# 실습 3 - 다른 센서로 정상·이상 분포 비교
sns.histplot(data=df, x="제어출력", hue="판정", kde=True)
plt.title("판정별 제어출력 분포")
fin("05_hue_제어출력.png")

# ============================================
# 6. 분포 읽는 법 - 중심 · 퍼짐 · 치우침
# ============================================
# 어떤 분포 그래프든 이 셋을 체크리스트처럼 봄
#   중심    막대가 가장 높은 곳 = 값이 가장 많이 모인 위치
#   퍼짐    좁게 모임 = 일정하게 작동 / 넓음 = 들쭉날쭉 (설비 안정성 신호)
#   치우침  한쪽 꼬리가 김 = 드문 극단값이 있다는 신호
#
# 이 파일에 대 보면
#   소입로온도  평균 859.42, 860 근처가 가장 높음. 표준편차 2.00 으로 좁게 모임
#   제어출력    왜도 -1.85. 가운데 절반이 72.9~90.4 에 있고 0 근처까지 왼쪽 꼬리가 김
#   CP값        거의 다 0.45 인데 0.607 하나가 오른쪽 멀리 떨어져 있음
# 이렇게 멀리 떨어진 값이 이상치 후보이고, 박스플롯에서 더 또렷하게 보임 (7번부터)
print("=" * 60)
print("[6] 중심 · 퍼짐 · 치우침을 숫자로")
for col in num_cols:
    s = df[col]
    print(
        f"    {col:<6} 평균 {s.mean():8.3f} / 표준편차 {s.std():7.3f} / 왜도 {s.skew():6.2f}"
        f" / 최소 {s.min():7.3f} / 최대 {s.max():7.3f}"
    )

# 실습 4 - (컬럼, 단위) 목록을 돌면서 여러 센서 분포를 차례로
for col, unit in [("소입로온도", "(℃)"), ("제어출력", ""), ("세정기", "")]:
    sns.histplot(data=df, x=col, bins=20, kde=True)
    plt.title(f"{col} 분포")
    plt.xlabel(f"{col}{unit}")
    fin(f"06_hist_{col}.png")

# ============================================
# 7. 박스플롯을 읽기 위한 통계 - 중앙값, 사분위수, IQR
# ============================================
# 히스토그램은 분포는 보여 줘도 "어디까지가 정상" 을 딱 자르기 애매함.
# 박스플롯 = 분포 요약 + 이상치 표시를 한 장에. 정상은 상자 안, 이상은 바깥 점.
#   이상치를 자동으로 점으로 찍어 주고, 여러 그룹을 나란히 놓고 비교할 수 있음
#
# 중앙값 = 크기순으로 줄 세웠을 때 정확히 가운데 값. 이상치 하나에 안 흔들림
#   2.0 2.1 2.2 2.3 8.0 -> 평균 3.32, 중앙값 2.2. 이상치가 섞이기 쉬운 설비 데이터는 중앙값이 더 믿을 만함
# Q1 = 25% 지점, Q3 = 75% 지점. 이 사이에 가운데 절반이 모이고 그 폭이 IQR (이상치 처리 때 배운 것)
#
# 박스플롯의 네 부분
#   상자        Q1 ~ Q3. 길면 넓게 퍼짐, 짧으면 좁게 모임
#   중앙값선    상자 안 가로선. 위로 치우치면 데이터가 위쪽에 몰린 것
#   수염        정상값의 끝. 수염 끝까지는 정상으로 봄
#   이상치 점   수염 밖 점. 점검할 때 가장 먼저 볼 것
# 이상치 기준은 IQR 방식 그대로(Q1 - 1.5*IQR, Q3 + 1.5*IQR)이고 박스플롯이 알아서 계산함
print("=" * 60)
ex = pd.Series([2.0, 2.1, 2.2, 2.3, 8.0])
print("[7] 예시 평균", round(ex.mean(), 2), "/ 중앙값", ex.median())

q1, q3 = df["세정기"].quantile([0.25, 0.75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(f"    세정기 Q1 {q1:.2f} / Q3 {q3:.2f} / IQR {iqr:.2f}")
print(f"    하한 {low:.2f} / 상한 {high:.2f}")
print("    상한 위:", int((df["세정기"] > high).sum()), "개 / 하한 아래:", int((df["세정기"] < low).sum()), "개")

# ============================================
# 8. boxplot 기본 - 센서 하나
# ============================================
# sns.boxplot(data=df, y="세정기")
#   y   분포를 볼 숫자 컬럼. 상자·중앙값선·수염·이상치 점까지 전부 자동
# ★ histplot 은 x 에 숫자, boxplot 은 센서 하나만 볼 때 y 에 숫자. 넣는 자리만 다름
# ★ 범주형(라인·판정)을 y 에 혼자 넣으면 의미 있는 상자가 안 나옴. 범주형은 그룹 나누는 용도
# ★ 결측치는 자동으로 빼고 남은 값만으로 그림. 오류 안 남
sns.boxplot(data=df, y="세정기")
plt.title("세정기 박스플롯")
plt.ylabel("세정기")
fin("08_box_세정기.png")

# 이 파일엔 결측이 없어서, 복사본에 빈 칸 9개를 만들어 오류 없이 그려지는지만 확인
hole = df.copy()
hole.loc[:8, "세정기"] = np.nan
sns.boxplot(data=hole, y="세정기")
plt.title("세정기 박스플롯 (결측 9개 넣은 복사본)")
fin("08_box_결측.png")
print("=" * 60)
print("[8] 결측", int(hole["세정기"].isna().sum()), "개가 있어도 boxplot 은 그대로 그려짐")

# 실습 5 - 다른 센서 하나
sns.boxplot(data=df, y="건조출력")
plt.title("건조출력 박스플롯")
plt.ylabel("건조출력")
fin("08_box_건조출력.png")

# ============================================
# 9. 범주별 박스플롯 - x 에 범주, hue 로 기준 하나 더
# ============================================
# sns.boxplot(data=df, x="라인", y="세정기")               라인별 상자가 나란히
# sns.boxplot(data=df, x="라인", y="세정기", hue="판정")   라인마다 정상·이상 상자가 두 개씩
# ★ histplot 은 x 에 숫자, 범주별 boxplot 은 x 에 범주. 헷갈리기 쉬움
#
# 읽는 법
#   중앙값이 비슷해도 이상치 점은 라인마다 따로 찍힘 -> 점이 많은 라인부터 점검 (우선순위)
#   한두 군데서만 보이는 패턴은 우연일 수 있고, 모든 그룹에서 반복되면 믿을 만한 신호
#   hue 까지 넣으면 상자가 많아져 복잡함. 비교 기준이 분명할 때만
print("=" * 60)
print("[9] 라인별 세정기 중앙값")
print(df.groupby("라인", sort=False)["세정기"].median())

sns.boxplot(data=df, x="라인", y="세정기")
plt.title("라인별 세정기 분포")
fin("09_box_라인.png")

sns.boxplot(data=df, x="라인", y="세정기", hue="판정")
plt.title("라인별 · 판정별 세정기")
fin("09_box_라인_판정.png")

# 실습 6 - 라인별, 그리고 라인 x 판정
sns.boxplot(data=df, x="라인", y="소입로온도")
plt.title("라인별 소입로온도 분포")
plt.ylabel("소입로온도(℃)")
fin("09_box_온도_라인.png")

sns.boxplot(data=df, x="라인", y="소입로온도", hue="판정")
plt.title("라인별 · 판정별 소입로온도 비교")
plt.ylabel("소입로온도(℃)")
fin("09_box_온도_라인_판정.png")
# 이상은 주간 7 · 야간 3 · 특근 2건뿐이라 이상 쪽 상자는 점 몇 개로 그린 것. 모양을 그대로 믿으면 안 됨

# ============================================
# 10. countplot - 범주별 개수
# ============================================
# "주간이 야간보다 크다" 는 말이 안 됨. 범주형에는 분포라는 말이 안 어울림
#   숫자형 -> 분포 / 범주형 -> 개수(countplot) 또는 그룹별 평균(barplot)
#
# sns.countplot(data=df, x="라인")
#   x 에 범주만 넣으면 개수를 알아서 세어 막대로. y 는 안 줌
#   hue="판정" 을 더하면 라인 안에서 정상·이상 개수까지 색으로 나뉨
# 쓰임새 - 데이터 불균형 확인. 한쪽으로 치우친 게 바로 보임
print("=" * 60)
print("[10] 라인별 개수:", df["라인"].value_counts().to_dict())
print("     판정별 개수:", df["판정"].value_counts().to_dict(), "<- 이상이 4% 뿐인 불균형")

sns.countplot(data=df, x="라인")
plt.title("라인별 데이터 개수")
fin("10_count_라인.png")

sns.countplot(data=df, x="판정")
plt.title("판정별 데이터 개수")
fin("10_count_판정.png")

# ============================================
# 11. barplot - 범주별 평균, countplot 과의 차이
# ============================================
# sns.barplot(data=df, x="라인", y="건조출력")
#   x 범주, y 숫자 둘 다 줌. 막대 높이 = 범주별 "평균" (합계·중앙값 아님)
#   막대 위 가는 세로선 = 오차 범위. 길면 평균이 덜 확실, 짧으면 꽤 믿을 만함
#
# ★ countplot vs barplot - 둘 다 막대라 결과만 봐서는 구분이 안 됨
#   countplot  범주별 개수 / x 만    / 질문이 "몇 개인가"
#   barplot    범주별 평균 / x 와 y  / 질문이 "평균이 얼마인가"
#   "라인별 건조출력" 을 본다면서 countplot 을 쓰면 건조출력 값은 무시되고 개수만 세어짐
print("=" * 60)
print("[11] 라인별 평균 건조출력 (barplot 막대 높이)")
print(df.groupby("라인", sort=False)["건조출력"].mean().round(2))

sns.barplot(data=df, x="라인", y="건조출력")
plt.title("라인별 평균 건조출력")
fin("11_bar_건조출력.png")

# ============================================
# 12. palette 는 hue 와 같이 - 색만 바꾸기 / 기준으로 색 나누기
# ============================================
# 예전에는 palette 만 써도 됐는데, 무엇을 기준으로 색을 나누는지 모호해서 규칙이 바뀜.
# 지금은 palette 만 쓰면 경고가 뜨고 0.14 에서 없어질 예정 -> 처음부터 새 방식으로
#
#   색만 바꾸기       hue=x 와 같은 컬럼 + legend=False (가로축이 이미 이름을 알려 주니 범례는 끔)
#   기준으로 색 나누기  hue=다른 컬럼(판정) + 범례 유지 (어떤 색이 뭔지 범례가 알려 줌)
print("=" * 60)
print("[12] palette 만 쓰면 나오는 경고")
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    sns.countplot(data=df, x="라인", palette="Set2")
    plt.close()
for w in caught:
    print("    ", w.category.__name__, "-", str(w.message).strip().splitlines()[0])

sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False)
plt.title("라인별 데이터 개수 (색만 바꿈)")
fin("12_palette_색만.png")

# ============================================
# 13. 실습 7 · 8 - 개수와 평균, 라인별 이상 비율
# ============================================
# 실습 7 - 개수는 countplot, 평균은 barplot. 색은 hue + palette, 범례는 끔
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False)
plt.title("라인별 데이터 개수")
fin("13_count_라인.png")

sns.barplot(data=df, x="라인", y="세정기", hue="라인", palette="pastel", legend=False)
plt.title("라인별 평균 세정기")
fin("13_bar_세정기.png")

# 실습 8 - 그래프로 한 번, 표로 한 번
#   groupby([...]).size()   라인 x 판정 조합별 개수
#   .unstack(fill_value=0)  판정을 열로 올려 표 모양으로. 없는 조합은 0
sns.countplot(data=df, x="라인", hue="판정")
plt.title("라인별 정상 · 이상 개수")
fin("13_count_라인_판정.png")

table = df.groupby(["라인", "판정"], observed=True).size().unstack(fill_value=0)
table["이상비율(%)"] = (table["이상"] / table.sum(axis=1) * 100).round(1)
print("=" * 60)
print("[13] 라인 x 판정 개수")
print(table)
print("    평균 세정기:", df.groupby("라인", sort=False)["세정기"].mean().round(2).to_dict())
