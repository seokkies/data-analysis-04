import os
import pandas as pd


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


df = pd.read_csv(dp("14_hydraulic_qc.csv"))

# ============================================
# 1. 검사결과가 몇 건씩인지
# ============================================
# value_counts() 는 Series 를 돌려준다 (index = 검사결과, 값 = 건수)

print("=" * 60)
print(" [1] 검사결과별 건수")
counts = df["검사결과"].value_counts()
print(type(counts))
print(counts)

# 불합격 비율. Series 에서 값 하나를 꺼내면 숫자(int)가 된다
total = len(df)
fail = total - counts.get("합격", 0)
print(f"전체 {total}건 중 합격이 아닌 건수: {fail}건 ({fail / total:.1%})")

# ============================================
# 2. 검사결과별 센서 평균
# ============================================
# groupby(...).mean() 은 DataFrame 을 돌려준다 (행 = 검사결과, 열 = 센서)

print("=" * 60)
print(" [2] 검사결과별 평균")
means = df.groupby("검사결과").mean(numeric_only=True)
print(type(means))
print(means.round(2))

# ============================================
# 3. 합격과 가장 차이가 큰 센서 찾기
# ============================================
# 단위가 서로 달라서 평균 차이를 전체 표준편차로 나눠 비교한다

print("=" * 60)
print(" [3] 합격 평균과 차이가 큰 센서")
if "합격" in means.index and len(means) > 1:
    std = df.std(numeric_only=True)
    for label in means.index:
        if label == "합격":
            continue
        gap = ((means.loc[label] - means.loc["합격"]) / std).abs()
        gap = gap.sort_values(ascending=False)
        print(f"- {label}: {gap.index[0]} (표준편차의 {gap.iloc[0]:.2f}배)")
        print(gap.head(3).round(2))
