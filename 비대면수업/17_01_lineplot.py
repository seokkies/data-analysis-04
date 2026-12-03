# ============================================
# 17-1. Matplotlib 기초 - 선 그래프와 그래프 완성
# ============================================
# 목표: 선 그래프 그리기 -> 제목·축·범례 붙이기 -> 파일로 저장까지 한 흐름
# 강의 예제는 설비센서_샘플.csv(A·B·C호기, 일자별 온도)인데 그 파일이 없어서
# data/17_열처리.csv 의 로트A·B·C, 측정시각별 온도로 바꿔서 그렸음

import os

import pandas as pd
import matplotlib.pyplot as plt  # matplotlib 안의 pyplot 을 plt 라는 별명으로 부름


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
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "17_01")
os.makedirs(OUT, exist_ok=True)

# ============================================
# 0. 준비 - pyplot 불러오기와 한글 글꼴
# ============================================
# matplotlib = 파이썬 그래프 도구 전체(큰 공구 창고)
# pyplot     = 그 안에서 자주 쓰는 공구함. 선 그리기·제목·화면 표시가 다 여기 있음
# numpy 는 np, pandas 는 pd, pyplot 은 plt - 전 세계가 같이 쓰는 별명
# ★ import 줄에서 자주 틀리는 곳: 가운데 점 빠뜨리기 / matplotlib 철자 / as 빠뜨리기
#
# 한글이 네모(□)로 깨지는 건 코드 오류가 아니라 글꼴 문제.
# 기본 글꼴이 영어용이라 한글 모양이 없어서 그럼. 아래 두 줄을 파일 맨 위에 붙이면 끝
#   윈도우·코랩 'Malgun Gothic' / 맥 'AppleGothic'
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
# ★ 둘째 줄을 빼면 한글 글꼴에서 음수의 마이너스 기호가 깨짐 ("어제보다 -3도" 같은 값)

print("=" * 60)
print("[0] 글꼴:", plt.rcParams["font.family"], "/ 그림 저장 폴더:", OUT)

# ============================================
# 1. 왜 그래프로 보는가
# ============================================
# 사람 눈은 숫자 비교에 약하고 모양 인식에 강함.
# 숫자표는 개별 값만 보이고, 선 그래프는 "계속 오르네" 가 바로 보임
# 시각화는 혼자 분석할 때도 쓰고 남한테 보여줄 때도 씀. 예쁜 그림보다 빨리 읽히는 게 목적
print("=" * 60)
temp7 = [62, 63, 64, 66, 69, 73, 78]  # 7일치 온도
print("[1] 숫자표로 보면:", temp7)

plt.plot(temp7)  # 오른쪽 위로 올라가는 선 한 줄
plt.savefig(os.path.join(OUT, "01_7일온도.png"))  # 저장은 14번에서 정리. 남겨두려고 처음부터 씀
plt.show()
plt.close()  # 다음 그림에 섞이지 않게 정리

# ============================================
# 2. 그래프 그리는 4단계와 plt.show()
# ============================================
# 준비(import·데이터) -> 그리기(plot) -> 꾸미기(title·xlabel·legend) -> 보여주기(show)
# 선이든 막대든 산점도든 흐름은 같고 "그리기" 명령만 바뀜
# plot 을 불러도 화면엔 아직 아무것도 없음. 머릿속에 그려두고 있다가 show 에서 한꺼번에 띄움
# ★ show 는 맨 마지막에 한 번만. 중간에 쓰면 그 뒤에 꾸민 내용이 반영 안 되고
#   (제목 없는 그래프가 먼저 나옴) 그림이 여러 장으로 쪼개짐
print("=" * 60)
print("[2] 실습1 - 요일·온도 리스트로 첫 선 그래프")
day = [1, 2, 3, 4, 5]
temp = [58, 60, 63, 61, 66]
plt.plot(day, temp)
plt.savefig(os.path.join(OUT, "02_첫그래프.png"))
plt.show()
plt.close()

# ============================================
# 3. plt.plot(x, y) - 점을 선으로 잇기
# ============================================
# x 와 y 를 같은 순서끼리 짝지어 점을 만들고 그 점을 순서대로 이음
#   x=[1,2,3], y=[10,20,15] -> (1,10) (2,20) (3,15)
# 선 그래프는 시간처럼 이어지는 변화에 어울림. 순서 없는 항목(A호기·B호기)은 막대로(17-2)
# ★ x 와 y 개수가 다르면 짝이 안 맞아서 오류
print("=" * 60)
print("[3] x 와 y 개수가 다르면")
try:
    plt.plot([1, 2, 3], [10, 20])
except ValueError as e:
    print("    ValueError:", e)
plt.close()

# x 를 생략하면 가로축은 0부터 자동 번호(리스트 첫 값이 0번인 것과 같음)
# 가로축에 의미가 있으면 x 를 직접 넣고, 측정 순서만 보면 될 땐 y 만 넣어 빨리 확인
y = [62, 63, 65, 68, 72]
line = plt.plot(y)
print("[3-1] y 만 넣었을 때 x:", line[0].get_xdata())
plt.savefig(os.path.join(OUT, "03_x생략.png"))
plt.show()
plt.close()

# ============================================
# 4. 선 꾸미기 - color · linestyle · marker
# ============================================
# 옵션은 데이터 뒤에 쉼표로 계속 이어 붙이면 한꺼번에 적용됨
#   color      선 색. 'red' 'blue' 'green' 'orange' 'black' 'gray' (따옴표 필수)
#              빨강은 위험, 파랑은 안정처럼 의미를 담아서. 색이 많으면 오히려 정신없음
#   linestyle  '-' 실선(기본) / '--' 점선. 흑백으로 뽑아도 선이 구분됨
#   marker     'o' 동그라미 / 's' 네모. 실제 측정값이 찍힌 자리를 보여줌
print("=" * 60)
print("[4] 빨간 점선 + 동그라미 마커")
plt.plot([1, 2, 3, 4, 5], y, color="red", linestyle="--", marker="o")
plt.savefig(os.path.join(OUT, "04_색_점선_마커.png"))
plt.show()
plt.close()

# ============================================
# 5. 여러 선 겹쳐 그리기 - label 과 legend
# ============================================
# plot 을 여러 번 쓰면 show 전까지 그린 선이 전부 한 그래프에 겹침
# 색은 안 정해주면 자동으로 다르게 골라줌
# label = 선에 이름 적어두기 / legend = 그 이름을 범례로 보여주기
# ★ label 만 쓰고 plt.legend() 를 빠뜨리면 범례가 안 나옴. 제일 흔한 실수
# ★ 단위가 비슷한 것끼리만 겹치기. 온도(60~80)와 가동시간(6~9)을 같이 그리면
#   가동시간 선이 바닥에 깔려서 안 보임
print("=" * 60)
print("[5] 두 선 겹치기")
x = [1, 2, 3, 4, 5]
a_temp = [62, 63, 65, 68, 72]
b_temp = [61, 62, 62, 63, 63]
plt.plot(x, a_temp, label="A호기")
plt.plot(x, b_temp, label="B호기")
plt.legend()
plt.savefig(os.path.join(OUT, "05_두선_범례.png"))
plt.show()
plt.close()

# ============================================
# 6. 데이터 준비 - 리스트 또는 CSV 열
# ============================================
# 직접 만든 리스트도, read_csv 로 읽은 데이터프레임 열도 plot 에 그대로 들어감
# 그리기 전에 볼 것
#   숫자인지      문자열이면 안 됨 -> dtypes
#   결측치        isna 로 세고 dropna 로 정리
#   시간 순서     sort_values 로 정렬해야 선이 제대로 이어짐
print("=" * 60)
df = pd.read_csv(LOT)
print("[6] 열 자료형")
print(df.dtypes)
print("    결측 개수:", int(df.isna().sum().sum()))
print("    배치별 행 수:", df["배치"].value_counts().to_dict())

a = df[df["배치"] == "로트A"].sort_values("측정시각")
b = df[df["배치"] == "로트B"].sort_values("측정시각")
c = df[df["배치"] == "로트C"].sort_values("측정시각")  # 로트C 는 09:10 부터라 14행

# ============================================
# 7. 그래프가 이상할 때 점검 순서
# ============================================
#   증상                원인                      볼 곳
#   안 보임             show 누락                 마지막 줄
#   길이 오류           x·y 개수 다름             두 리스트 길이
#   한글 깨짐           글꼴 설정 누락            파일 맨 위
#   여러 장으로 쪼개짐  show 를 중간에 여러 번
# 오류 메시지는 마지막 줄만 읽어도 어디가 문제인지 대부분 나옴

# ============================================
# 8. 실습2·3 - 한 로트 추세, 두 로트 비교
# ============================================
print("=" * 60)
print("[8] 실습2 - 로트A 온도: 기본 -> 색 -> 점선·마커")
plt.plot(a["측정시각"], a["온도"])  # 기본
plt.xticks(rotation=45)  # 시각 글자가 겹쳐서 기울임(10번에서 나옴)
plt.savefig(os.path.join(OUT, "08_로트A_기본.png"))
plt.show()
plt.close()

plt.plot(a["측정시각"], a["온도"], color="green")  # 색
plt.xticks(rotation=45)
plt.savefig(os.path.join(OUT, "08_로트A_색.png"))
plt.show()
plt.close()

plt.plot(a["측정시각"], a["온도"], color="red", linestyle="--", marker="o")
plt.xticks(rotation=45)
plt.savefig(os.path.join(OUT, "08_로트A_점선마커.png"))
plt.show()
plt.close()
print("    로트A 최저:", a["온도"].min(), "/ 그 시각:", a.loc[a["온도"].idxmin(), "측정시각"])
# 10:10 에 852.1 로 푹 꺼지는 게 그래프에서 바로 보임 (상태 열이 '승온' 인 줄)

print("[8-1] 실습3 - 로트C 추세, 로트A·C 겹쳐 비교")
plt.plot(c["측정시각"], c["온도"], marker="o")  # 로트C 추세
plt.xticks(rotation=45)
plt.savefig(os.path.join(OUT, "08_로트C_추세.png"))
plt.show()
plt.close()

plt.plot(a["측정시각"], a["온도"], label="로트A")
plt.plot(c["측정시각"], c["온도"], label="로트C")  # 겹쳐 비교
plt.xticks(rotation=45)
plt.legend()
plt.savefig(os.path.join(OUT, "08_로트A_C_비교.png"))
plt.show()
plt.close()
print("    로트C 최고:", c["온도"].max(), "/ 그 시각:", c.loc[c["온도"].idxmax(), "측정시각"])

# ============================================
# 9. 제목과 축 이름 - title · xlabel · ylabel
# ============================================
# 제목·축 이름·범례가 없는 그래프는 미완성
#   제목이 없으면      그린 본인도 며칠 뒤 무슨 그래프인지 모름
#   축 이름이 없으면   가로축 숫자가 날짜인지 순서인지 알 수 없음
#   범례가 없으면      선이 여럿일 때 어느 선이 어느 설비인지 구분 불가
# plt.title('제목')  그래프 위 가운데. 한 장에 하나
#   나쁜 제목 '온도' / 좋은 제목 'C호기 일자별 온도 변화' (설비명 + 값 + 기준)
# plt.xlabel / plt.ylabel  가로축·세로축 이름표
# ★ 축 이름엔 단위까지. 없으면 70이 70도인지 70%인지 모름
#   온도(℃) · 진동(mm/s) · 가동시간(시간)
print("=" * 60)
print("[9] 제목 + 두 축 이름")
plt.plot([1, 2, 3, 4, 5], [75, 76, 78, 80, 83])
plt.title("C호기 일자별 온도 변화")
plt.xlabel("일자")
plt.ylabel("온도(℃)")
plt.savefig(os.path.join(OUT, "09_제목_축이름.png"))
plt.show()
plt.close()

# ============================================
# 10. 축 눈금 바꾸기 - xticks
# ============================================
# plt.xticks(위치, 글자)  가로축 눈금에 보이는 글자만 교체. 데이터는 그대로
#   위치 리스트와 글자 리스트는 순서대로 짝이라 길이가 같아야 함(plot 의 x·y 와 같은 규칙)
#   긴 글자는 rotation 옵션으로 기울임
print("=" * 60)
print("[10] 1~5 자리에 월~금")
plt.plot([1, 2, 3, 4, 5], [62, 63, 65, 68, 72])
plt.xticks([1, 2, 3, 4, 5], ["월", "화", "수", "목", "금"])
plt.savefig(os.path.join(OUT, "10_xticks.png"))
plt.show()
plt.close()

# ============================================
# 11. 범례 위치 - legend(loc=...)
# ============================================
# label 은 plot 안에, legend 는 맨 마지막에 한 번
# loc(location) = upper·lower + left·right 조합
#   'upper left' 왼쪽 위 / 'upper right' 오른쪽 위
#   'lower left' 왼쪽 아래 / 'lower right' 오른쪽 아래
# 안 쓰면 'best' - matplotlib 이 덜 가리는 곳을 알아서 고름. 마음에 안 들 때만 직접 옮김
# 요령: 데이터가 비어 있는 쪽으로. 오르는 선이면 보통 왼쪽 위가 비어 있음
print("=" * 60)
print("[11] 범례를 왼쪽 위로")
plt.plot(x, a_temp, label="A호기")
plt.plot(x, b_temp, label="B호기")
plt.legend(loc="upper left")
plt.savefig(os.path.join(OUT, "11_범례위치.png"))
plt.show()
plt.close()

# ============================================
# 12. 그래프 크기 - figure(figsize=(가로, 세로))
# ============================================
# 단위는 인치. 도화지를 먼저 잡고 그 위에 그리는 것
# ★ figure 는 plot 보다 먼저. plot 다음에 쓰면 적용 안 됨
#   "크기가 안 먹혀요" 는 거의 다 이 순서가 뒤바뀐 경우
# 시간에 따라 길게 이어지는 데이터는 가로를 길게(10, 4). 빽빽하면 가로를 늘림
print("=" * 60)
plt.figure(figsize=(10, 4))
plt.plot([1, 2, 3, 4, 5, 6, 7], [62, 63, 65, 68, 72, 75, 78])
print("[12] 그림 크기(인치):", plt.gcf().get_size_inches())
plt.savefig(os.path.join(OUT, "12_figsize.png"))
plt.show()
plt.close()

# ============================================
# 13. 격자 - grid
# ============================================
# plt.grid(True)             배경에 가로세로 격자선. 값 읽기가 쉬워짐
# plt.grid(True, alpha=0.3)  alpha 로 흐리게. 진하면 격자가 데이터보다 튐
# 점검 기준이 75도면 75 격자선을 따라가서 언제 넘었는지 바로 확인
print("=" * 60)
print("[13] 흐린 격자")
plt.plot([1, 2, 3, 4, 5, 6, 7], [62, 63, 65, 68, 72, 75, 78], marker="o")
plt.grid(True, alpha=0.3)
plt.savefig(os.path.join(OUT, "13_grid.png"))
plt.show()
plt.close()

# ============================================
# 14. 이미지로 저장 - savefig
# ============================================
# plt.savefig('파일명.png')  경로를 안 쓰면 작업 폴더에 생김
# ★ savefig 는 반드시 show 보다 먼저.
#   show 로 화면에 띄우고 나면 matplotlib 이 그림을 비워버려서
#   그 뒤에 savefig 하면 빈 그림이 저장됨
# 더 선명하게 하려면 dpi=150 이나 dpi=200
# 저장됐는지는 os.path.exists 로 확인
print("=" * 60)
path = os.path.join(OUT, "14_C호기_온도.png")
plt.plot([1, 2, 3], [62, 65, 72])
plt.title("C호기 온도 변화")
plt.savefig(path, dpi=150)
plt.show()
plt.close()
print("[14] 저장됐나:", os.path.exists(path))

# ============================================
# 15. 색 이름과 16진수 색상 코드
# ============================================
#   색 이름   'red', 'blue'   쉽지만 종류가 한정
#   16진수    '#FF5733'       #RRGGBB. 앞 두 자리 빨강, 가운데 초록, 뒤 파랑의 세기
# 코드는 외우지 말고 color picker 에서 골라 복사
# 보고서에 들어가는 그래프는 같은 16진수를 계속 써서 색을 통일
print("=" * 60)
print("[15] 16진수 색")
plt.plot([1, 2, 3, 4, 5], y, color="#FF5733", marker="o")
plt.savefig(os.path.join(OUT, "15_16진수색.png"))
plt.show()
plt.close()

# ============================================
# 16. 코드 순서 정리와 점검표
# ============================================
# figure(크기) -> plot(그리기) -> title·xlabel·ylabel·legend(꾸미기) -> savefig -> show
# "펴고 -> 그리고 -> 달고 -> 찍고 -> 보여준다"
# ★ 지킬 위치: figure 맨 앞 / show 맨 뒤 / savefig 는 show 바로 앞
#   꾸미기 명령끼리는 서로 다른 곳을 건드려서 순서를 바꿔도 결과가 같음
#
# 다 그리고 나서 확인
#   제목     무슨 그래프인지 한눈에 알 수 있나
#   축 이름  두 축의 의미와 단위가 적혀 있나
#   범례     선이 여럿일 때 어느 선이 누구인지 구분되나
#   크기     빽빽하거나 너무 작아 안 보이는 곳이 없나
# 화려하게 꾸미는 것보다 제목·두 축·범례를 안 빠뜨리는 게 먼저.
# 같은 데이터라도 이게 빠지면 분석 자체를 의심받음

# ============================================
# 17. 실습4·5·6 - 완성형 그래프
# ============================================
print("=" * 60)
print("[17] 실습4 - 로트A vs 로트C, 제목·축·범례까지")
plt.figure(figsize=(10, 4))
plt.plot(a["측정시각"], a["온도"], label="로트A", color="blue", marker="o")
plt.plot(c["측정시각"], c["온도"], label="로트C", color="red", marker="s")
plt.title("로트A vs 로트C 온도 변화")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend(loc="upper left")
plt.savefig(os.path.join(OUT, "17_실습4_로트A_C.png"))
plt.show()
plt.close()

print("[17-1] 실습5 - 반복문으로 세 로트 겹치고 저장")
path = os.path.join(OUT, "17_실습5_배치별_온도.png")
plt.figure(figsize=(10, 4))
for name, color in [("로트A", "blue"), ("로트B", "green"), ("로트C", "red")]:
    sub = df[df["배치"] == name]
    plt.plot(sub["측정시각"], sub["온도"], label=name, color=color, marker="o")
    print("    %s 평균 온도 %.2f" % (name, sub["온도"].mean()))
plt.title("배치별 온도 비교")
plt.xlabel("측정시각")
plt.ylabel("온도(℃)")
plt.legend()
plt.savefig(path)  # show 보다 먼저
plt.show()
plt.close()
print("    저장됐나:", os.path.exists(path))

# 실습6 은 한 설비의 센서 여러 개를 한 그래프에 모으는 것.
# 단위가 다른 값은 배수를 곱해서 눈에 보이게 맞춤(강의는 진동 * 20)
# 여기선 로트C 의 OP값(7.7~94.6)과 CP값(0.45 근처)을 겹침. CP값은 200배
# 온도는 860 근처라 같이 넣으면 나머지 선이 바닥에 깔려서 뺐음
print("[17-2] 실습6 - 로트C 의 OP값과 CP값(200배)")
print("    OP값 범위:", c["OP값"].min(), "~", c["OP값"].max())
print("    CP값 범위:", c["CP값"].min(), "~", c["CP값"].max())
plt.figure(figsize=(10, 4))
plt.plot(c["측정시각"], c["OP값"], label="OP값", marker="o")
plt.plot(c["측정시각"], c["CP값"] * 200, label="CP값(200배)", marker="s")
plt.title("로트C 센서 종합")
plt.xlabel("측정시각")
plt.ylabel("측정값")
plt.legend()
plt.savefig(os.path.join(OUT, "17_실습6_로트C_종합.png"))
plt.show()
plt.close()
# 09:30 에 OP값이 7.7 로 뚝 떨어짐. 같은 시각 온도는 865.6 으로 로트C 최고
