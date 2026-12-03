# ============================================
# 17-2. Matplotlib 기초 - 분포·범주·관계 시각화
# ============================================
# 선 그래프가 흐름이었다면 이번엔 막대(비교) · 히스토그램(분포) · 산점도(관계)
# 마지막엔 subplot 으로 한 화면에 모아 리포트 한 장으로 저장
# 강의 예제 파일(설비센서_샘플.csv, secom_샘플.csv)이 없어서
# data/17_열처리.csv 와 data/17_열처리_공정.csv 로 바꿔서 그렸음

import os

import pandas as pd
import matplotlib.pyplot as plt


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


LOT = dp("17_열처리.csv")  # 측정시각, 배치, 온도, OP값, CP값, 상태 / 44행
PROC = dp("17_열처리_공정.csv")  # 빈칸 있는 파일 / 120행
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "17_02")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "Malgun Gothic"  # 맥은 'AppleGothic'
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(LOT)

# ============================================
# 1. 막대 그래프 - plt.bar(항목, 값)
# ============================================
# 선 그래프   이어지는 변화 (날짜별 평균 온도)
# 막대 그래프 서로 떨어진 항목끼리 크기 비교 (설비별 평균 온도, 구역별 점검 건수)
# 쓰는 법은 plot 과 거의 같음. 첫 자리에 항목 이름(글자), 둘째 자리에 막대 높이
# ★ 두 목록 개수는 같아야 함
print("=" * 60)
print("[1] 막대 3개")
plt.bar(["A호기", "B호기", "C호기"], [64, 70, 77])
plt.savefig(os.path.join(OUT, "01_bar.png"))  # savefig 는 show 보다 먼저
plt.show()
plt.close()

# ============================================
# 2. 막대 색과 너비 - color · width
# ============================================
#   color  색 하나면 전부 같은 색, 리스트로 주면 막대마다 다른 색
#          정상은 파랑, 점검은 빨강처럼 쓰면 어느 게 문제인지까지 보임
#          ★ 색 리스트 개수도 막대 개수와 같아야 함
#   width  막대 굵기. 기본 0.8. 줄이면 가늘어지고 간격이 넓어짐
#          막대가 많아 빽빽하면 줄이고, 적어서 휑하면 키움
print("=" * 60)
print("[2] C호기만 빨강, 너비 0.5")
plt.bar(
    ["A호기", "B호기", "C호기"],
    [64, 70, 77],
    color=["blue", "blue", "red"],
    width=0.5,
)
plt.savefig(os.path.join(OUT, "02_bar_색_너비.png"))
plt.show()
plt.close()

# ============================================
# 3. 가로 막대 - plt.barh(항목, 값)
# ============================================
# h 는 horizontal. 쓰는 법은 bar 와 같음
# 항목 이름이 길거나 많을 때, 순위표 그릴 때. 세로 막대에선 겹치는 긴 이름이 또렷하게 읽힘
# ★ 값이 가로로 늘어나니까 단위는 xlabel 에 넣음. 세로 막대와 반대
print("=" * 60)
print("[3] 가로 막대")
long_names = ["1구역 3번 라인 A설비", "1구역 3번 라인 B설비", "2구역 1번 라인 C설비"]
plt.barh(long_names, [64, 70, 77])
plt.xlabel("온도(℃)")
plt.tight_layout()  # 긴 이름이 잘리지 않게 여백 정리(16번에서 나옴)
plt.savefig(os.path.join(OUT, "03_barh.png"))
plt.show()
plt.close()

# ============================================
# 4. 항목 이름 기울이기와 막대 위에 값 쓰기
# ============================================
# plt.xticks(rotation=45)  항목 이름이 겹치면 45도 기울임. 날짜나 긴 설비명에 씀
# plt.text(x, y, 글자)     막대 위에 정확한 값을 적음. 보고용일 때 씀
#                          (지금은 이런 게 된다는 정도만 알고 넘어감)
print("=" * 60)
print("[4] rotation 과 text")
names = ["A호기", "B호기", "C호기"]
values = [64, 70, 77]
plt.bar(names, values)
plt.xticks(rotation=45)
for i in range(len(names)):
    plt.text(i, values[i] + 1, str(values[i]), ha="center")  # 막대 i 의 꼭대기 조금 위
plt.savefig(os.path.join(OUT, "04_bar_text.png"))
plt.show()
plt.close()

# ============================================
# 5. 막대 그래프 점검표
# ============================================
#   세로축 시작   반드시 0부터. 60부터 시작하면 3% 차이가 두 배로 보임
#   항목 순서     값 크기 순으로 정렬. 맨 앞 막대가 제일 문제인 항목
#   범주 비교     선이 아니라 막대
#   항목·값 개수  같아야 함
# ★ 세로축을 0에서 안 시작해서 차이를 부풀리는 건 흔한 속임수
print("=" * 60)
temp_mean = df.groupby("배치")["온도"].mean()
print("[5] 배치별 평균 온도:", temp_mean.round(2).to_dict())
gap = (temp_mean.max() - temp_mean.min()) / temp_mean.min() * 100
print("    최대와 최소의 차이: %.2f%%" % gap)
plt.bar(temp_mean.index, temp_mean.values)
plt.title("배치별 평균 온도")
plt.ylabel("온도(℃)")
plt.savefig(os.path.join(OUT, "05_bar_평균온도.png"))
plt.show()
plt.close()
# 0부터 그리면 세 막대가 거의 똑같이 보임. 차이가 0.23% 뿐이라 그게 맞는 그림
# 그래서 아래 실습은 배치끼리 차이가 나는 OP값으로 그렸음

# ============================================
# 6. 실습1·2 - 집계해서 막대로
# ============================================
print("=" * 60)
op_mean = df.groupby("배치")["OP값"].mean()
print("[6] 실습1 - 배치별 평균 OP값:", op_mean.round(2).to_dict())
plt.bar(op_mean.index, op_mean.values)
plt.savefig(os.path.join(OUT, "06_실습1_기본.png"))
plt.show()
plt.close()

plt.bar(op_mean.index, op_mean.values, color=["red", "blue", "blue"], width=0.5)
plt.title("배치별 평균 OP값")  # 제일 높은 로트A 만 빨강
plt.ylabel("OP값")
plt.savefig(os.path.join(OUT, "06_실습1_색.png"))
plt.show()
plt.close()

plt.barh(op_mean.index, op_mean.values)  # 가로 막대
plt.title("배치별 평균 OP값")
plt.xlabel("OP값")  # 가로 막대라 xlabel
plt.savefig(os.path.join(OUT, "06_실습1_가로.png"))
plt.show()
plt.close()

state = df["상태"].value_counts()  # 개수 세기. 큰 순서로 나옴
print("[6-1] 실습2 - 상태별 개수:", state.to_dict())
plt.bar(state.index, state.values)
plt.title("상태별 개수")
plt.ylabel("개수")
plt.savefig(os.path.join(OUT, "06_실습2_상태.png"))
plt.show()
plt.close()

cp_mean = df.groupby("배치")["CP값"].mean().sort_values(ascending=False)  # 큰 순 정렬
print("    배치별 평균 CP값:", cp_mean.round(3).to_dict())
plt.bar(cp_mean.index, cp_mean.values)
plt.title("배치별 평균 CP값")
plt.ylabel("CP값")
plt.savefig(os.path.join(OUT, "06_실습2_CP.png"))
plt.show()
plt.close()

# ============================================
# 7. 히스토그램 - plt.hist(숫자 목록)
# ============================================
# 막대 그래프와 생김새는 비슷한데 목적이 다름
#   막대        정해진 항목별 크기 비교 / 가로축은 항목 이름 / 입력은 항목·값 두 개 / bar
#   히스토그램  숫자가 어느 구간에 몰려 있나 / 가로축은 자동으로 나뉜 숫자 구간 / 입력은 숫자 목록 하나 / hist
# ★ 세로축은 값이 아니라 개수. 막대가 높다 = 그 구간에 값이 많다
print("=" * 60)
n, edges, _ = plt.hist(df["온도"])  # 구간 수를 안 주면 10개
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.savefig(os.path.join(OUT, "07_hist.png"))
plt.show()
plt.close()
print("[7] 구간별 개수:", n.astype(int), "/ 합", int(n.sum()))
print("    구간 경계 앞 3개:", edges[:3].round(2))

# ============================================
# 8. bins - 구간을 몇 개로 나눌까
# ============================================
# plt.hist(데이터, bins=10)  10개 구간. 20이면 잘게, 5면 크게
# 분포 모양은 bins 에 따라 달라지고 정답은 없음
#   너무 작으면(3)   세부가 사라짐
#   너무 크면(50)    막대가 듬성듬성해서 분포가 안 보임. 20개짜리 데이터에 30 주면 빈 구간투성이
# 출발점은 데이터 개수의 제곱근(100개면 10). 44개면 6~7
# ★ 한 가지 설정만 믿으면 우연히 생긴 모양에 속음.
#   여러 bins 로 그려 보고 어느 설정에서도 똑같이 보이는 특징만 믿기
print("=" * 60)
print("[8] 실습3 - bins 5 와 20, 데이터 개수의 제곱근: %.1f" % (len(df) ** 0.5))
for b in (5, 20):
    n, edges, _ = plt.hist(df["온도"], bins=b)
    plt.title("온도 분포 (bins=%d)" % b)
    plt.xlabel("온도(℃)")
    plt.ylabel("개수")
    plt.savefig(os.path.join(OUT, "08_hist_bins%d.png" % b))
    plt.show()
    plt.close()
    print("    bins=%-2d 구간별 개수: %s" % (b, n.astype(int)))
# bins 를 바꿔도 859~860 근처가 제일 높고 양 끝에 1~2개짜리 막대가 따로 있는 건 그대로

# ============================================
# 9. 히스토그램 읽는 순서
# ============================================
#   중심  봉우리가 어디인가. 값이 가장 몰린 구간 = 평소 작동 범위      (평균과 비슷)
#   퍼짐  좁게 모였나 넓게 흩어졌나. 좁으면 고르게 관리되는 상태        (표준편차와 비슷)
#   이상  봉우리에서 멀리 떨어진 작은 막대 = 점검해 볼 후보
# 예) 봉우리 65도가 평소 기준, 60~70 좁은 범위면 관리 양호, 88도 작은 막대가 점검 대상
# 평소 모양을 알아야 이상을 찾을 수 있음

# ============================================
# 10. 실습4 - 분포를 평균·표준편차·필터로 확인
# ============================================
print("=" * 60)
plt.hist(df["온도"], bins=8)
plt.title("온도 분포")
plt.xlabel("온도(℃)")
plt.ylabel("개수")
plt.savefig(os.path.join(OUT, "10_실습4_hist.png"))
plt.show()
plt.close()
print("[10] 평균 / 표준편차:", round(df["온도"].mean(), 1), round(df["온도"].std(), 1))
# 859.5 / 2.1. 봉우리(859~860)가 평균과 같은 자리
far = df[(df["온도"] < 855) | (df["온도"] > 864)]  # 그림에서 봉우리와 떨어져 보인 양 끝
print("    봉우리에서 떨어진 줄:", len(far), "개")
print(far)
# 3개. 아래쪽 2개는 상태가 '승온', 위쪽 865.6 은 상태가 '정상' 으로 적혀 있음

# ============================================
# 11. 산점도 - plt.scatter(x, y)
# ============================================
#   선 그래프   값 하나의 변화  plot
#   히스토그램  값 하나의 분포  hist
#   산점도      두 값의 관계    scatter
# 한 줄마다 가로에 한 값, 세로에 다른 값을 두고 점을 찍음. 100줄이면 점 100개
# ★ 점만 찍고 잇지 않음. 순서는 상관없고 점들이 흩어진 전체 모양을 봄
#
# 옵션
#   color  점 색. 정상 파랑·점검 빨강처럼 그룹 구분
#   s      점 크기. 작아서 안 보이면 키우고 뭉치면 줄임
#   alpha  투명도. 0 에 가까우면 투명, 1 에 가까우면 진함
#          0.3 정도로 낮추면 많이 겹친 곳만 진해져서 밀도가 보임
print("=" * 60)
print("[11] 온도와 OP값 산점도")
plt.scatter(df["온도"], df["OP값"], color="blue", s=60, alpha=0.5)
plt.xlabel("온도(℃)")
plt.ylabel("OP값")
plt.savefig(os.path.join(OUT, "11_scatter.png"))
plt.show()
plt.close()

# ============================================
# 12. 점들의 모양으로 관계 읽기
# ============================================
#   오른쪽 위로 줄지음    양의 관계  함께 커짐 (온도가 높을수록 진동도 큼)
#   오른쪽 아래로 줄지음  음의 관계  하나가 크면 하나는 작음 (관리 점수가 높을수록 고장이 적음)
#   둥글게 흩어짐         관계 없음  따로 움직임
# ★ 상관과 인과는 다름. 같이 변한다고 한쪽이 원인은 아님
#   (아이스크림 판매와 익사 사고는 같이 늘지만 둘 다 여름 때문)
print("=" * 60)
print("[12] 온도-OP값 상관계수: %.2f" % df["온도"].corr(df["OP값"]))
print("     온도-CP값 상관계수: %.2f" % df["온도"].corr(df["CP값"]))
# -0.78 과 0.02. 위 산점도가 오른쪽 아래로 줄지은 것과 맞음(14-2 에서 배운 corr 로 검산)

# ============================================
# 13. 기준선 - axhline · axvline
# ============================================
# plt.axhline(y=값)  가로 기준선. ax=축, h=가로(horizontal), line=선. 임계값 표시에 씀
# plt.axvline(x=값)  세로 기준선. v=vertical
# color, linestyle 옵션은 plot 과 같음
# 강의는 진동 임계값 4.0 에 그었는데 이 데이터는 받은 기준값이 없어서 평균 자리에 그었음
print("=" * 60)
print("[13] 평균 자리에 기준선")
plt.scatter(df["온도"], df["OP값"])
plt.axhline(y=df["OP값"].mean(), color="red", linestyle="--")
plt.axvline(x=df["온도"].mean(), color="gray", linestyle="--")
plt.savefig(os.path.join(OUT, "13_기준선.png"))
plt.show()
plt.close()

# ============================================
# 14. 어떤 그래프를 고를까
# ============================================
# 데이터 생김새가 아니라 "내가 뭘 알고 싶은가" 로 고름
#   시간 변화   선 그래프    온도가 어떻게 변했나
#   항목 비교   막대 그래프  어느 설비가 큰가
#   값의 분포   히스토그램   어디에 몰렸나
#   두 값 관계  산점도       함께 변하나
# 같은 온도 데이터도 질문이 바뀌면 그래프가 달라짐

# ============================================
# 15. 실습5·6 - 상태별 색, 기준선, 다른 두 열
# ============================================
print("=" * 60)
print("[15] 실습5 - 상태를 색으로")
colors = df["상태"].map({"정상": "blue", "승온": "red"})  # 줄마다 색 이름으로 바꿈
print("    색 개수:", colors.value_counts().to_dict())
plt.scatter(df["온도"], df["OP값"], color=colors, alpha=0.6)
plt.axhline(y=df["OP값"].mean(), color="red", linestyle="--")
plt.title("온도와 OP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("OP값")
plt.savefig(os.path.join(OUT, "15_실습5_상태색.png"))
plt.show()
plt.close()
# 빨간 점(승온) 2개는 왼쪽 위에 따로 있음. 온도가 낮고 OP값은 높은 자리

print("[15-1] 실습6 - 온도와 CP값")
plt.scatter(df["온도"], df["CP값"], alpha=0.6)
plt.title("온도와 CP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("CP값")
plt.savefig(os.path.join(OUT, "15_실습6_온도_CP.png"))
plt.show()
plt.close()
print("    CP값 최대:", df["CP값"].max(), "/ 0.5 넘는 줄:", int((df["CP값"] > 0.5).sum()), "개")
# 점들이 0.45 근처에 가로로 깔려 있어서 온도가 변해도 CP값은 안 따라감(관계 없음)
# 혼자 위로 튄 점 하나가 0.607

# ============================================
# 16. 한 화면에 여러 그래프 - subplot
# ============================================
# plt.subplot(행, 열, 칸번호)  칸 번호는 1부터. 책 읽는 순서(왼쪽->오른쪽, 위->아래)
#   subplot 으로 칸을 고른 뒤에 부르는 plot·bar·title·xlabel 은 그 칸에 붙음
# plt.title()         지금 고른 칸의 제목
# plt.suptitle()      화면 전체 제목
# plt.tight_layout()  칸끼리 글자가 겹치는 걸 정리. show 직전에 습관처럼 한 줄
print("=" * 60)
print("[16] 1행 2열")
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
plt.plot([1, 2, 3, 4, 5], [62, 63, 65, 68, 72])
plt.title("일자별 온도")
plt.subplot(1, 2, 2)
plt.bar(["A호기", "B호기", "C호기"], [64, 70, 77])
plt.title("설비별 평균 온도")
plt.suptitle("선과 막대를 한 화면에")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "16_subplot.png"))
plt.show()
plt.close()

# ============================================
# 17. 리포트 순서와 전처리 검증
# ============================================
# 그래프도 큰 그림에서 세부로 가는 순서가 있음
#   전체 현황(막대) -> 분포(히스토그램) -> 관계(산점도) -> 결론 한두 문장
# 분석 전체 흐름
#   불러오기(read_csv) -> 구조 확인(info) -> 전처리(결측은 평균으로 채우고 이상치는 제거)
#   -> 시각화 검증(채우기·제거 전후 분포를 그래프로 확인) -> 리포트
# 전처리는 한 번 하고 끝이 아니라 결과를 보고 다시 조정하는 반복. 그 확인을 그래프로 함
print("=" * 60)
print("[17] 실습7 - 공정 파일 불러와서 결측 확인하고 채우기")
proc = pd.read_csv(PROC)
proc.info()
print("    크기:", proc.shape, "/ 결측 개수:", int(proc.isna().sum().sum()))
print("    열별 결측:", proc.isna().sum()[proc.isna().sum() > 0].to_dict())
proc2 = proc.fillna(proc.mean(numeric_only=True))  # 숫자 열만 각자 평균으로 채움
print("    채운 뒤 결측:", int(proc2.isna().sum().sum()))

# 채우기 전후 분포 비교. 결측이 8개로 제일 많은 소입로온도2존
print("[17-1] 채우기 전후 표준편차: %.3f -> %.3f"
      % (proc["소입로온도2존"].std(), proc2["소입로온도2존"].std()))
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
plt.hist(proc["소입로온도2존"].dropna(), bins=10)  # 빈칸은 빼고, 채우기 전 112개만 그림
plt.title("채우기 전 (112개)")
plt.xlabel("소입로온도2존(℃)")
plt.subplot(1, 2, 2)
plt.hist(proc2["소입로온도2존"], bins=10)
plt.title("채운 뒤 (120개)")
plt.xlabel("소입로온도2존(℃)")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "17_채우기_전후.png"))
plt.show()
plt.close()
# 평균(860.01)이 들어간 구간 막대만 8개 높아지고 전체 모양은 그대로

# ============================================
# 18. 실습8 - 2x2 리포트 한 장으로 저장
# ============================================
print("=" * 60)
print("[18] 2x2 리포트")
vc = proc2["라인"].value_counts()
rc = proc2["result"].value_counts()
colors = proc2["result"].map({"정상": "blue", "이상": "red"})
path = os.path.join(OUT, "18_시각화리포트.png")

plt.figure(figsize=(12, 8))
plt.subplot(2, 2, 1)
plt.hist(proc2["소입로온도1존"], bins=15)
plt.title("소입로온도1존 분포")
plt.xlabel("온도(℃)")
plt.subplot(2, 2, 2)
plt.bar(vc.index, vc.values)
plt.title("라인별 개수")
plt.subplot(2, 2, 3)
plt.scatter(proc2["소입로온도1존"], proc2["OP값"], color=colors, alpha=0.5)
plt.title("1존 온도와 OP값 (빨강 = 이상)")
plt.xlabel("온도(℃)")
plt.ylabel("OP값")
plt.subplot(2, 2, 4)
plt.bar(rc.index, rc.values, color=["blue", "red"])
plt.title("판정 결과")
plt.suptitle("열처리 공정 시각화 리포트")
plt.tight_layout()
plt.savefig(path)
plt.show()
plt.close()

bad = proc2[proc2["result"] == "이상"]
print("    라인별 개수:", vc.to_dict(), "/ 판정:", rc.to_dict())
print("    1존 온도-OP값 상관계수: %.2f" % proc2["소입로온도1존"].corr(proc2["OP값"]))
print("    이상 줄의 1존 온도:", sorted(bad["소입로온도1존"].tolist()))
print("    저장됐나:", os.path.exists(path))
# 결론: 120줄 중 이상은 11줄. 전부 1존 온도가 855 아래(9줄)이거나 870 위(2줄)인
#       분포의 양 끝에 있고, 그때 OP값은 100 근처이거나 0 근처
