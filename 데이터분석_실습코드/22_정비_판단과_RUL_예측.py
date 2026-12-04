# =====================================================================
#  22단원. 정비 판단과 RUL 예측  (교재 29단원)
# =====================================================================
#  18~21 파일에서 모델을 만들고 채점하는 법을 배웠습니다.
#    18·19 파일  Z-score · IsolationForest 로 '평소와 다른가' 를 찾았고 (이상탐지)
#    20·21 파일  RandomForest 로 '곧 고장 나나' 를 맞히고 혼동행렬로 채점했습니다 (고장 분류)
#  이 파일에서 새로 배우는 알고리즘은 선형회귀 하나뿐입니다. 나머지는 이미 가진 도구입니다.
#  대신 이 파일은 그 도구가 낸 숫자를 '정비팀이 움직일 수 있는 문장' 으로 옮기는 연습을 합니다.
#
#  기억할 문장 하나: "모델 출력은 숫자일 뿐이다. 사람이 움직이려면 판단 문장으로 옮겨야 한다."
#    "이상 40건, F1 0.88" 이라고만 보고하면 팀장은 무엇을 할지 모릅니다.
#    "11호기는 소리 세기가 정상의 1.8배라 이상, 주말 전 베어링 점검 권장" 이라고 해야 움직입니다.
#    판단 문장에는 네 가지가 꼭 들어갑니다 - 대상 · 근거 · 판단 · 조치 ([2]번).
#
#  헷갈리는 세 가지를 구별하세요.
#    이상탐지  "지금 평소와 다른가"    정답 없이 배움(비지도)   IsolationForest      답: 0 / 1
#    고장 분류  "곧 고장 나나"          정답 보고 배움(지도)     RandomForest         답: 0 / 1
#    RUL 회귀  "언제 고장 나나"         정답 보고 배움(지도)     LinearRegression     답: 숫자(cycle)
#  '이상' 과 '고장 임박' 은 다른 말입니다. 이상이라고 다 고장으로 가지 않습니다.
#
#  주의: 이 파일에서 조심할 것은 에러가 아니라 '에러 없이 틀린 결론' 입니다.
#    - 정답 열(label · RUL)을 X 에 넣어도 에러 없이 학습이 끝난다          ([함정 1]·[함정 2])
#    - '전부 정상' 이라고만 찍는 엉터리 모델도 정확도가 86% 다              ([10])
#    - 소리 데이터의 설비와 엔진 데이터의 엔진을 한 표에 붙여도 에러가 안 난다  ([함정 3])
#    - 남은 수명을 길게 잘못 본 것(과대예측)은 MAE 에 안 드러난다         ([함정 4])
#
#  공부하는 법: 위에서부터 코드를 따라 치고, "^^ 여기까지 치고 실행" 상자가 나오면
#    실행해서 [실제 화면] 과 내 화면을 비교하세요. 그다음 [읽는 법] 을 읽습니다.
#  18~21 파일을 먼저 하고 오세요. train_test_split · fit · predict · 혼동행렬을 거기서 배웁니다.
#
#  ── 이 파일에서 할 것 (오른쪽 숫자는 관련 파일) ─────────────────────
#   섹션                                  쓰는 도구                           관련 파일
#   1부 모델 결과를 정비 판단으로 (교재 29-1)
#   [1] 데이터 세 개 열기                  read_csv · head · info · shape         04
#   [2] 숫자 -> 판단 문장 4요소           f-string · 함수                        01
#   [3] 정상과 이상의 소리 평균 비교        groupby · mean · 배수                  06
#   [4] IsolationForest 로 이상 판정       IsolationForest · np.where            19
#   [5] 판정을 정답과 맞대기 · 그림         crosstab · scatter                     06·09·19
#   [6] 이상 설비 골라 판단 문장 쓰기       idxmax · loc · f-string                05
#   [함정 1] label 을 X 에 넣으면           IsolationForest                        18·19
#   실습 ① 세 소리가 모두 높은 설비
#   [7] RUL 과 failure_soon 만들기         groupby · transform · astype           20
#   [8] X · y 와 학습/평가 나누기          train_test_split(stratify)             18·20
#   [함정 2] RUL 을 X 에 넣으면            RandomForestClassifier                 20
#   [9] 랜덤 포레스트 학습과 중요 센서      fit · predict · feature_importances_   20
#   [10] 정확도만 보면 속는다             accuracy_score                         21
#   [11] 혼동행렬을 정비 말로              confusion_matrix · ravel               21
#   [12] 정밀도 · 재현율 · F1             classification_report                  21
#   [13] 임계값을 움직이면                 predict_proba                          21
#   [14] 같은 엔진에 두 모델을 함께         IsolationForest + RandomForest         19·20
#   [함정 3] 다른 설비의 표를 옆으로 붙이면  pd.concat(axis=1)                      05
#   [15] 두 모델 비교표 남기기             DataFrame · to_csv                     07
#   2부 RUL 예측과 통합 분석 (교재 29-2)
#   [16] 분류는 '곧', RUL 은 '언제'        RUL 이 줄어드는 모양                   20
#   [17] MAE · MSE · RMSE 를 손으로        np.abs · mean · sqrt                   02
#   [18] r2_score 는 무엇과 비교한 점수인가  r2_score                               -
#   [19] 선형회귀로 RUL 예측              LinearRegression · coef_               (새로)
#   [20] 예측 RUL 채점과 그림             mean_absolute_error · 그림              09
#   [함정 4] 과대예측은 MAE 에 숨는다       불리언 · sum                            05
#   [21] 스케일링 - fit 은 학습 데이터에만   StandardScaler                         18
#   [22] 음수 0 처리와 등급 정책           clip · pd.cut                          06·08
#   실습 ② 평가 데이터에 등급 매기고 맞대기
#   [23] RUL 예측의 한계                  엔진 통째로 빼고 평가                  -
#   [24] 정비 분석 다섯 단계              -                                      01·11
#   [25] D-1·D-2 통합 - 탐지와 분류 결과    앞의 변수 재사용                       -
#   [26] D-3 스냅샷 30대의 RUL 예측        predict · clip · pd.cut · 그림          -
#   [27] D-4 세 결과 종합과 안전 여유       sort_values · 조건 열                   05
#   실습 ③ D-5 최종 정비 판단 리포트
#   [28] 오늘 쓴 것 정리
#  ───────────────────────────────────────────────────────────────────
#
#  ── 쓰는 데이터 세 개 ──────────────────────────────────────────────
#   data/25_mimii_features.csv    220행 4열 · 빈 칸 0개   (1부 이상탐지용. 18·19 파일과 같은 파일)
#     설비 소리를 숫자 세 개로 줄인 것(특징, feature). 녹음 원본이 아니라 요약값입니다.
#     rms                 소리 세기. 클수록 큰 소리
#     spectral_centroid   소리 높이(스펙트럼 무게중심, Hz). 클수록 높은 소리
#     zero_crossing_rate  소리 거칠기(파형이 0 을 지나는 비율). 클수록 거친 소리
#     label               0=정상 180줄 · 1=이상 40줄. 사람이 붙인 정답
#     주의: 교재 원본 MIMII 특징 파일이 없어, 교재에 적힌 열 이름·행 수·정상/이상 비율에 맞춰
#       만든 연습용 데이터입니다. 실제 녹음에서 뽑은 값이 아닙니다.
#     교재 29단원 화면에는 설비 이름 열(M03 같은)이 있는 220행 5열이고 소리 거칠기 열 이름이
#       zcr 로 나옵니다. 우리 파일에는 설비 이름 열이 없어서 [1]번에서 줄 번호로 이름표를 붙입니다.
#     교재 29단원 표의 값(rms 정상 0.30 -> 이상 0.58 등)과 이 파일의 값은 크기가 다릅니다.
#       이 파일은 25·26단원 수치에 맞춰 만든 파일(정상 rms 평균 0.05)을 그대로 씁니다.
#
#   data/20_cmapss_fd001_sample.csv  1116행 26열 · 빈 칸 0개   (1부 분류, 2부 RUL 회귀용)
#     NASA 가 컴퓨터로 만든 항공기 엔진 열화 시뮬레이션(C-MAPSS) FD001 의 엔진 5대 분량.
#     unit_nr        엔진 번호 1~5          (교재 이름: unit_id)
#     time_cycles    작동 횟수(cycle). 1부터 그 엔진이 고장 난 cycle 까지  (교재 이름: cycle)
#                    엔진마다 192 · 287 · 179 · 189 · 269 cycle 에서 끝납니다
#     setting_1~3    운전 조건 3개 (이 파일에서는 안 씁니다)
#     s_1 ~ s_21     센서 21개. 이 파일은 s_2 · s_3 · s_4 · s_7 · s_11 · s_15 여섯 개만 씁니다
#                    (교재 이름: sensor_2 · sensor_3 ...). 교재가 고른 '변화가 뚜렷한 6개' 입니다.
#     단위·센서 이름(온도인지 압력인지)은 파일에 없습니다.
#     교재는 엔진을 더 많이 쓴 샘플(학습 약 3793줄 · 평가 약 1626줄)이라 교재 숫자와 이 파일의
#       숫자가 다릅니다. 숫자가 아니라 읽는 방법을 비교하세요.
#
#   data/29_rul_snapshot.csv      30행 8열 · 빈 칸 0개   (2부 통합 실습 D-3 용)
#     지금 가동 중인 엔진 30대를 한 시점에 찍은 표(스냅샷). 아직 고장 나지 않았으니 RUL 정답이 없습니다.
#     unit_nr        엔진 번호 101~130 (위 1~5 와 다른 엔진)
#     time_cycles    지금까지 작동한 횟수
#     s_2 · s_3 · s_4 · s_7 · s_11 · s_15   위와 같은 센서 6개의 지금 값
#     주의: 교재 원본 스냅샷이 없어, 20_cmapss 엔진 5대의 센서 흐름을 본떠 시드 고정 난수로
#       만든 연습용 데이터입니다. 실제 엔진에서 잰 값이 아닙니다.
#
#  ── 이 파일이 만드는 파일 ──────────────────────────────────────────
#   <이 파일이 있는 폴더>/outputs/22_정비판단/ 아래에 생깁니다.
#     MIMII_판정결과.csv        설비 220대의 이상 판정과 정답            ([5] 에서)
#     MIMII_산점도.png          rms x spectral_centroid 판정 그림         ([5] 에서)
#     모델비교표.csv            이상탐지 · 고장분류 결과 한 표            ([15] 에서)
#     RUL_실제_예측.png         실제 RUL x 예측 RUL 그림                 ([20] 에서)
#     스냅샷_등급.csv           엔진 30대의 예측 RUL 과 정비 등급          ([26] 에서)
#     스냅샷_예측RUL.png        엔진 30대 예측 RUL 막대그림               ([26] 에서)
#     정비판단_리포트.txt       최종 리포트 한 장                         (실습 ③ 에서)
#   data 폴더의 원본 CSV 는 읽기만 하고 바꾸지 않습니다.
#
#  ── 그래프 창과 실습 ────────────────────────────────────────────────
#   그래프 창이 뜨면 창을 닫아야 다음 줄로 넘어갑니다. 실행이 멈춘 것 같으면 열린 창부터 보세요.
#     plt.show() 마다 창이 하나씩, 이 파일에서는 모두 세 번 뜹니다([5]·[20]·[26]).
#     상자의 [그림] 은 그 창에 무엇이 보여야 하는지 적은 것입니다.
#   실습 ①②③ 은 [문제] 아래에 힌트와 정답 코드가 이어집니다.
#     정답 코드를 보기 전에 [문제] 와 힌트만 보고 먼저 혼자 풀어 보세요.
#   상자 끝에 「직접 해 볼 것」 이 있는 곳이 여섯 군데입니다: [4]·[8]·[13]·[19]·[22]·[27].
#     코드의 값을 하나 바꿔 돌려 보고, 숫자가 어떻게 달라지는지 적는 자리입니다. 답은 안 적었습니다.
#   주의: 실험이 끝나면 반드시 원래 코드로 되돌리세요. 원래 값은
#     CONTAM = 0.18 · random_state=SEED · THRESH = 0.3 · test_size=0.3 · CUTS = [30, 60] · margin = mae
#     안 되돌리면 뒤쪽 상자의 숫자가 내 화면과 어긋납니다.
#  ───────────────────────────────────────────────────────────────────
#
#  실행: 터미널에서 이 파일이 있는 폴더로 가서 python 22_정비_판단과_RUL_예측.py
#    (맥은 python3). VS Code 라면 오른쪽 위 삼각형(실행) 버튼을 눌러도 됩니다.
#    랜덤 포레스트를 여러 번 학습해서 끝까지 도는 데 몇 초 걸립니다.
#
#  변수 이름은 영어로 씁니다. 한글 변수는 편집기·터미널에 따라 깨질 수 있습니다.
#    데이터의 열 이름(rms · s_2 ...)은 파일에 적힌 그대로 쓰고,
#    우리가 새로 만드는 열(설비 · 예측RUL · 등급 ...)과 그림 글자는 한글로 씁니다.
# =====================================================================

import os  # 파일 경로를 다루는 파이썬 기본 모듈

import matplotlib.pyplot as plt  # 그림 도구 (09·10 파일)
import numpy as np  # 숫자 묶음 계산 (02·03 파일)
import pandas as pd  # 표를 다루는 라이브러리 (04 파일부터)
from matplotlib import font_manager  # 이 컴퓨터에 깔린 글꼴 목록을 알려 주는 도구
from sklearn.ensemble import IsolationForest, RandomForestClassifier  # 19·20 파일
from sklearn.linear_model import LinearRegression  # 이 파일에서 처음. [19]번
from sklearn.metrics import (  # 채점 도구 모음 (21 파일 + 이 파일의 회귀 채점)
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    root_mean_squared_error,
)
from sklearn.model_selection import train_test_split  # 18·20 파일
from sklearn.preprocessing import StandardScaler  # 18 파일. [21]번에서 다시

# 교재는 seaborn(sns)도 불러오지만 이 파일은 matplotlib 만으로 그립니다.
#   seaborn 이 없어도 끝까지 돕니다. 교재의 sns.scatterplot(hue=...) 은 [5]번에서
#   plt.scatter 를 두 번 부르는 모양으로 바꿔 썼습니다.
# scikit-learn 은 설치할 때 이름과 불러올 때 이름이 다릅니다(pip install scikit-learn / import sklearn).


def dp(name):
    """data 폴더 안의 파일 경로를 찾아 주는 작은 함수 (앞 파일들에서 쓴 것과 같은 일)

    "data/파일" 만 적으면 터미널이 이 파일과 같은 폴더에 있을 때만 찾습니다.
    그래서 세 곳을 차례로 봅니다. ① 지금 있는 폴더 아래의 data
    ② 이 파일 옆의 data ③ 한 칸 위 폴더의 data
    셋 다 없으면 "data/파일" 을 돌려줍니다. 그러면 FileNotFoundError 메시지에 그 경로가 찍힙니다.
    교재 말대로 FileNotFoundError 의 거의 전부는 경로 문제입니다.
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


MIMII_FILE = dp("25_mimii_features.csv")  # 220행 4열. 1부 이상탐지
CMAPSS_FILE = dp("20_cmapss_fd001_sample.csv")  # 1116행 26열. 1부 분류 · 2부 회귀
SNAP_FILE = dp("29_rul_snapshot.csv")  # 30행 8열. 2부 통합 실습

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "22_정비판단")
os.makedirs(OUT, exist_ok=True)  # exist_ok=True 가 없으면 두 번째 실행에서 FileExistsError
OUT_SHOW = "outputs/22_정비판단"  # 화면에 찍을 때만 쓰는 짧은 이름 (컴퓨터마다 전체 경로가 달라서)

# 한글 글꼴 설정 (09·10·11 파일과 같은 코드). 후보 중 이 컴퓨터에 있는 첫 글꼴을 씁니다.
#   윈도우는 Malgun Gothic, 맥은 AppleGothic 이 잡힙니다. 한글 글꼴이 없으면 글자가 □ 로 나옵니다.
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False  # 음수의 빼기 기호가 깨지는 것 방지
print("고른 글꼴:", plt.rcParams["font.family"])  # 윈도우는 Malgun Gothic, 맥은 AppleGothic

# 여러 번 쓰는 열 이름은 변수에 한 번 담아 둡니다. 오타 날 자리가 한 곳으로 줄어듭니다.
SOUND = ["rms", "spectral_centroid", "zero_crossing_rate"]  # 소리 특징 3개 (1부 X)
SENSORS = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]  # 엔진 센서 6개 (교재의 sensor_2 ...)
SEED = 42  # 무작위가 들어가는 곳(나누기·숲·고립 나무)에 모두 이 씨앗을 줍니다

# 비유: 이 파일 내내 '건강검진 결과지' 를 떠올리세요.
#       혈압 150, 콜레스테롤 240 같은 숫자만 받으면 무엇을 해야 할지 모릅니다.
#       의사가 "혈압이 기준보다 20 높아 고혈압 전 단계입니다. 3개월 뒤 재검하세요" 라고 말해 줘야
#       움직입니다. 모델의 숫자가 검사 수치, 이 파일에서 쓰는 판단 문장이 의사의 말입니다.
#       비유와 다른 점: 의사에게는 수십 년 쌓인 기준이 있지만, 설비의 기준(임계값)은
#       정비팀이 비용과 위험을 따져 '함께 정하는 약속' 입니다([13]·[22]번).
#
# 용어: 정비 판단 = 모델 결과를 보고 "어느 설비를 언제 어떻게 손볼지" 정한 것.
# 용어: RUL(Remaining Useful Life) = 남은 유효 수명. 지금부터 고장까지 남은 작동 횟수(cycle).


# =====================================================================
# 1. 데이터 세 개 열기 - head · info · shape 는 분석의 안전벨트
# =====================================================================
# 할 일: 세 표를 읽고 크기·앞 몇 줄·자료형·라벨 개수를 확인합니다.
#   불러오자마자 head · info · shape 세 가지를 보는 습관(04 파일)이 엉뚱한 분석을 막습니다.
mimii_raw = pd.read_csv(MIMII_FILE)  # 소리 특징 표 (raw = 아직 손대지 않은 원본)
cmapss_raw = pd.read_csv(CMAPSS_FILE)  # 엔진 센서 표
snap = pd.read_csv(SNAP_FILE)  # 엔진 30대 스냅샷 (2부 [26]번에서 씁니다)

print("=" * 60)
print("[1] 데이터 세 개를 읽었습니다")
print("    소리 표:", mimii_raw.shape, " 엔진 표:", cmapss_raw.shape, " 스냅샷:", snap.shape)
print()
print("    소리 표 앞 3줄")
print(mimii_raw.head(3).to_string())
print()
mimii_raw.info()  # info() 는 print 없이 부르면 스스로 화면에 찍습니다
print()
print("    label 값별 줄 수:", mimii_raw["label"].value_counts().to_dict(), " (0=정상 1=이상)")
print(
    "    이상 비율:",
    round(mimii_raw["label"].mean() * 100, 1),
    "%",
)
# label 이 0·1 이라서 평균(mean)이 곧 '1 의 비율' 입니다. 40 / 220 = 0.1818...

# 교재 표에는 설비 이름(M03 같은) 열이 있는데 우리 파일에는 없습니다.
#   판단 문장의 '대상' 을 말하려면 이름표가 필요해서 줄 번호로 붙입니다.
#   M001 은 0번 줄, M220 은 219번 줄입니다. 진짜 공장의 설비 이름이 아니라 줄 번호입니다.
mimii = mimii_raw.copy()  # 원본은 그대로 두고 복사본에 열을 붙입니다(08 파일의 습관)
mimii.insert(0, "설비", [f"M{i + 1:03d}" for i in range(len(mimii))])
# insert(0, 이름, 값) = 0번 자리(맨 왼쪽)에 열을 끼워 넣습니다. 맨 뒤에 붙이려면 mimii["설비"] = ...
# f"M{i + 1:03d}" = i+1 을 세 자리로, 빈자리는 0 으로 채워 적습니다. 1 -> M001, 220 -> M220
print("    이름표를 붙인 뒤:", mimii.shape, " 첫 설비:", mimii["설비"].iloc[0], " 끝 설비:", mimii["설비"].iloc[-1])

print()
print("    엔진 표 - 엔진별 줄 수:", cmapss_raw["unit_nr"].value_counts().sort_index().to_dict())
print("    엔진 표 - 쓸 센서 6개 앞 2줄")
print(cmapss_raw[["unit_nr", "time_cycles"] + SENSORS].head(2).to_string(index=False))
print("    빈 칸 - 소리:", int(mimii_raw.isna().sum().sum()), " 엔진:", int(cmapss_raw.isna().sum().sum()),
      " 스냅샷:", int(snap.isna().sum().sum()))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 220 · 1116 · 30, 그리고 180 대 40              |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   고른 글꼴: ['Malgun Gothic']
# |   ============================================================
# |   [1] 데이터 세 개를 읽었습니다
# |       소리 표: (220, 4)  엔진 표: (1116, 26)  스냅샷: (30, 8)
# |
# |       소리 표 앞 3줄
# |         rms  spectral_centroid  zero_crossing_rate  label
# |   0  0.0259             1825.4              0.1167      0
# |   1  0.0520             2058.9              0.0585      0
# |   2  0.0516             1874.6              0.0798      0
# |
# |   <class 'pandas.DataFrame'>
# |   RangeIndex: 220 entries, 0 to 219
# |   Data columns (total 4 columns):
# |    #   Column              Non-Null Count  Dtype
# |   ---  ------              --------------  -----
# |    0   rms                 220 non-null    float64
# |    1   spectral_centroid   220 non-null    float64
# |    2   zero_crossing_rate  220 non-null    float64
# |    3   label               220 non-null    int64
# |   dtypes: float64(3), int64(1)
# |   memory usage: 7.0 KB
# |
# |       label 값별 줄 수: {0: 180, 1: 40}  (0=정상 1=이상)
# |       이상 비율: 18.2 %
# |       이름표를 붙인 뒤: (220, 5)  첫 설비: M001  끝 설비: M220
# |
# |       엔진 표 - 엔진별 줄 수: {1: 192, 2: 287, 3: 179, 4: 189, 5: 269}
# |       엔진 표 - 쓸 센서 6개 앞 2줄
# |    unit_nr  time_cycles    s_2     s_3     s_4    s_7  s_11  s_15
# |          1            1 641.17 1589.63 1399.16 554.91 47.28 8.344
# |          1            2 640.66 1589.52 1399.28 553.06 47.06 8.385
# |       빈 칸 - 소리: 0  엔진: 0  스냅샷: 0
# |
# | [읽는 법] 숫자 넷을 적어 두세요 - 220 · 40 · 1116 · 30
# |   소리 표는 220대, 그중 label 1(이상)이 40대(18.2%)입니다. [4]번의 contamination 0.18 이 이 비율입니다.
# |   info() 의 Non-Null Count 가 네 열 모두 220 이고, 맨 아래 빈 칸 세 숫자도 0 입니다.
# |     07 파일의 결측 처리는 이 파일에서 할 일이 없습니다.
# |   이름표를 붙이자 (220, 4) 가 (220, 5) 가 됐습니다. 교재 화면의 (220, 5) 와 같은 모양입니다.
# |   엔진 표는 1116줄인데 엔진은 5대뿐입니다. 192 + 287 + 179 + 189 + 269 = 1116.
# |     가장 짧은 엔진 3(179)과 가장 긴 엔진 2(287)가 100 cycle 넘게 차이 납니다.
# |   주의: 소리 표의 한 줄은 '설비 한 대', 엔진 표의 한 줄은 '엔진 한 대의 한 cycle' 입니다.
# |     줄의 뜻이 다릅니다. [함정 3]에서 다시 나옵니다.
# |


# =====================================================================
# 2. 숫자를 판단 문장으로 - 대상 · 근거 · 판단 · 조치
# =====================================================================
# 할 일: 모델이 낸 그대로의 출력(BEFORE)과 판단 문장(AFTER)을 나란히 찍어 보고,
#   네 요소를 받아 한 문장을 만드는 함수를 하나 만들어 둡니다. 이 함수는 파일 끝까지 씁니다.
#
# 왜 필요한가: 정비 회의에서 두 분석가가 같은 데이터로 보고합니다.
#   분석가 A  "F1 0.88, 이상 40건 검출되었습니다"     -> 팀장은 무엇을 할지 모릅니다
#   분석가 B  "6·11호기를 점검 1순위로 제안합니다"    -> 팀장이 바로 점검 일정을 잡습니다
#   모델을 만드는 것이 절반, 그 결과를 판단으로 옮기는 것이 나머지 절반입니다.
#
# 용어: 4요소 - 판단 문장에 꼭 들어갈 네 가지
#   대상  어느 설비인가               예) M03, 11호기
#   근거  데이터 숫자로 뒷받침         예) rms 가 정상 평균의 1.8배
#   판단  설비 상태를 한마디로         예) 이상 상태, 고장 위험 높음
#   조치  무엇을 하라는가             예) 다음 정기 점검 때 베어링 확인
# 주의: 근거에 숫자가 없으면 설득력이 없습니다. "소리가 좀 큽니다" 는 근거가 아닙니다.


def judgment(target, evidence, verdict, action):
    """네 요소를 받아 판단 문장 한 줄을 돌려줍니다.

    문장을 매번 손으로 이어 붙이면 요소 하나를 빠뜨리기 쉽습니다. 함수로 만들면
    네 칸 중 하나라도 비우면 TypeError 가 나서 빠뜨린 걸 바로 압니다.
    """
    return f"[대상] {target} | [근거] {evidence} | [판단] {verdict} | [조치] {action}"


def show(sentence, indent=6):
    """판단 문장이 한 줄로는 길어서, 화면에 찍을 때만 ' | ' 자리에서 줄을 바꿔 보여 줍니다.

    문장 자체(문자열)는 그대로 한 줄입니다. 파일에 저장할 때는 한 줄로 저장됩니다.
    """
    print(" " * indent + sentence.replace(" | ", "\n" + " " * indent))


print("=" * 60)
print("[2] 모델 출력 그대로 vs 판단 문장")
print("    BEFORE (모델 출력):  M03 | anomaly_score = -0.12 | flag = 1")
print("    AFTER  (판단 문장):")
show(judgment("M03", "rms 가 정상 평균의 1.8배", "이상 상태", "다음 정기 점검 때 베어링 우선 확인"))
print()
print("    세 가지 모델이 답하는 질문")
questions = pd.DataFrame(
    {
        "질문": ["지금 평소와 다른가", "곧 고장 나나", "언제 고장 나나"],
        "학습": ["비지도(정답 불필요)", "지도(정답 필요)", "지도(정답 필요)"],
        "모델": ["IsolationForest", "RandomForestClassifier", "LinearRegression"],
        "답의 모양": ["0 / 1", "0 / 1", "숫자(cycle)"],
        "이 파일": ["1부 [3]~[6]", "1부 [7]~[13]", "2부 [16]~[23]"],
    },
    index=["이상탐지", "고장 분류", "RUL 회귀"],
)
print(questions.to_string())
print()
try:
    judgment("M03", "rms 1.8배", "이상")  # 조치를 빠뜨렸습니다
except TypeError as e:
    print("    요소 하나를 빠뜨리면 -> TypeError:", e)
# try / except = 해 보고 에러가 나면 멈추지 말고 except 아래를 하라(11 파일 [2]번).
#   여기서는 에러를 숨기려는 게 아니라 에러 문구를 일부러 보려고 씁니다.

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 네 칸 중 하나라도 비면 문장이 아닙니다         |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [2] 모델 출력 그대로 vs 판단 문장
# |       BEFORE (모델 출력):  M03 | anomaly_score = -0.12 | flag = 1
# |       AFTER  (판단 문장):
# |         [대상] M03
# |         [근거] rms 가 정상 평균의 1.8배
# |         [판단] 이상 상태
# |         [조치] 다음 정기 점검 때 베어링 우선 확인
# |
# |       세 가지 모델이 답하는 질문
# |                   질문           학습                      모델      답의 모양          이 파일
# |   이상탐지    지금 평소와 다른가  비지도(정답 불필요)         IsolationForest      0 / 1    1부 [3]~[6]
# |   고장 분류      곧 고장 나나    지도(정답 필요)  RandomForestClassifier      0 / 1   1부 [7]~[13]
# |   RUL 회귀    언제 고장 나나    지도(정답 필요)        LinearRegression  숫자(cycle)  2부 [16]~[23]
# |
# |       요소 하나를 빠뜨리면 -> TypeError: judgment() missing 1 required positional argument: 'action'
# |
# | [읽는 법] BEFORE 와 AFTER 를 비교하세요
# |   BEFORE 의 -0.12 와 1 은 맞는 숫자지만, 받는 사람이 할 일이 보이지 않습니다.
# |   AFTER 의 네 줄은 각각 '누구를 · 왜 · 어떤 상태라서 · 무엇을' 에 답합니다.
# |   표의 '답의 모양' 칸을 보세요. 위 두 모델은 0 / 1, RUL 회귀만 숫자(cycle)입니다.
# |     0 / 1 로는 '언제' 를 말할 수 없습니다. 2부가 필요한 이유입니다([16]번).
# |   맨 아래 TypeError 는 일부러 낸 것입니다.
# |     missing 1 required positional argument: 'action' = 꼭 받아야 할 값 action(조치)이 빠졌다.
# |     문장에서 조치를 빼먹는 실수를 함수가 막아 줍니다.
# |


# =====================================================================
# 3. 정상과 이상의 소리 평균 비교 - 아프면 더 크고 높고 거칠다   (교재 실습 A-1)
# =====================================================================
# 할 일: label 별로 소리 특징 세 개의 평균을 내고, 이상이 정상의 몇 배인지 계산합니다.
#   모델을 돌리기 전에 '정답으로 나눠 보면 정말 차이가 있나' 를 먼저 봅니다.
#
# 비유: 집에서 쓰는 세탁기가 고장 날 때를 떠올리세요. 평소보다 소리가 크고(rms),
#       끽끽 높은 소리가 나고(spectral_centroid), 드르륵 거칠어집니다(zero_crossing_rate).
#       사람이 귀로 하는 일을 숫자 세 개로 하는 것입니다.
#       비유와 다른 점: 숫자에는 '어디가' 아픈지가 안 담깁니다. 베어링인지 모터인지는
#       현장 사람이 열어 봐야 압니다. 그래서 조치 칸에는 '확인' 을 적습니다.

print("=" * 60)
print("[3] label 별 소리 특징 평균")
by_label = mimii.groupby("label")[SOUND].mean()
# groupby("label")[SOUND].mean() = label 이 같은 줄끼리 묶어서 세 열의 평균 (06 파일)
print(by_label.round(4).to_string())
print()
ratio = by_label.loc[1] / by_label.loc[0]
# by_label.loc[1] 은 '이상' 줄(평균 세 개), loc[0] 은 '정상' 줄. 나누면 열끼리 나눠집니다(02 파일 묶음 계산)
print("    이상 평균 / 정상 평균 (몇 배인가)")
print(ratio.round(2).to_string())
print()
print("    세 특징 모두 이상 쪽 평균이 더 큰가?", bool((ratio > 1).all()))
# (ratio > 1) 은 참거짓 세 개, .all() 은 '전부 참인가'. bool() 로 감싸 True/False 로 찍습니다
print()
print("    정상 줄의 분포 (판단 문장의 '정상 범위' 근거로 씁니다)")
normal = mimii[mimii["label"] == 0]
print(normal[SOUND].describe().loc[["mean", "std", "min", "max"]].round(4).to_string())

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 이상 쪽이 세 특징 모두 큽니다                  |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [3] label 별 소리 특징 평균
# |             rms  spectral_centroid  zero_crossing_rate
# |   label
# |   0      0.0500          1979.0994              0.0910
# |   1      0.0973          2354.5950              0.1182
# |
# |       이상 평균 / 정상 평균 (몇 배인가)
# |   rms                   1.95
# |   spectral_centroid     1.19
# |   zero_crossing_rate    1.30
# |
# |       세 특징 모두 이상 쪽 평균이 더 큰가? True
# |
# |       정상 줄의 분포 (판단 문장의 '정상 범위' 근거로 씁니다)
# |            rms  spectral_centroid  zero_crossing_rate
# |   mean  0.0500          1979.0994              0.0910
# |   std   0.0120           239.1762              0.0190
# |   min   0.0147          1301.8000              0.0395
# |   max   0.0753          2605.6000              0.1394
# |
# | [읽는 법] 위 표 두 줄을 위아래로 비교하세요
# |   rms 0.0500 -> 0.0973, 소리 높이 1979 -> 2355, 거칠기 0.0910 -> 0.1182. 세 특징 모두 이상 쪽이
# |     큽니다(True). 배수로 보면 rms 1.95배 · 소리 높이 1.19배 · 거칠기 1.30배입니다.
# |     정상과 이상을 가장 크게 가르는 특징은 rms 입니다.
# |   주의: 평균이 크다고 이상 40대가 모두 큰 것은 아닙니다. 평균은 '무리 전체' 의 이야기입니다.
# |     [5]번 그림에서 rms 는 평범한데 소리 높이만 높은 이상 설비들을 보게 됩니다.
# |
# | 아래 표가 판단 문장의 '정상 범위' 근거입니다
# |   정상 rms 는 평균 0.0500, 표준편차 0.0120, 가장 큰 값 0.0753 입니다.
# |   "rms 0.158" 이라고만 쓰면 큰지 작은지 모릅니다. "정상 평균의 3.2배, 정상 최댓값(0.075)의
# |     두 배" 라고 써야 읽는 사람이 크기를 압니다. [6]번에서 이렇게 씁니다.
# |


# =====================================================================
# 4. IsolationForest 로 이상 판정 - 정답 없이 '외톨이' 를 찾는다   (교재 실습 A-2)
# =====================================================================
# 할 일: label 을 빼고 소리 특징 세 개만으로 IsolationForest 를 학습시키고,
#   -1/1 로 나오는 결과를 우리가 쓰는 1(이상)/0(정상) 으로 바꿉니다.
#
# 비유: 운동장에 100명이 서 있는데 99명은 가운데 모여 있고 1명만 구석에 있습니다.
#       아무 데나 줄을 하나 그어 나누면 구석의 1명은 한두 번 만에 혼자 남습니다(고립).
#       가운데 사람은 여러 번 나눠야 혼자가 됩니다. 빨리 혼자 남는 점 = 이상.
#       비유와 다른 점: 줄을 무작위로 긋기 때문에 나무를 여러 그루(기본 100그루) 만들어
#       평균을 냅니다. 그래서 random_state 를 고정해야 매번 같은 답이 나옵니다(19 파일).
#
# 용어: contamination = "전체 중 몇 %를 이상으로 표시할까" 를 사람이 정해 주는 값.
#       0.18 이면 220대 중 가장 외톨이인 약 18%(40대)에 이상 표시를 붙입니다.
#       정답을 보고 고른 게 아니라 '이 정도 섞여 있을 것' 이라는 사람의 짐작입니다.
#       교재는 이상이 40/220 = 약 18% 라서 0.18 로 시작합니다.
CONTAM = 0.18  # 직접 해 볼 것에서 바꿀 값

X_sound = mimii[SOUND]  # label 은 넣지 않습니다! (넣으면 어떻게 되는지는 [함정 1])
iso = IsolationForest(contamination=CONTAM, random_state=SEED)
iso.fit(X_sound)  # 정답(y) 없이 X 만으로 배웁니다 - 비지도 학습
pred_raw = iso.predict(X_sound)  # 정상 1, 이상 -1 로 나옵니다 (뜻이 거꾸로라 헷갈리는 자리)
mimii["anomaly"] = np.where(pred_raw == -1, 1, 0)
# np.where(조건, 참일 때 값, 거짓일 때 값) = 칸마다 조건을 보고 둘 중 하나를 고릅니다(03 파일)
#   -1 -> 1(이상), 1 -> 0(정상). 이렇게 바꿔 두면 label 과 같은 말(1=이상)로 맞댈 수 있습니다.
mimii["score"] = iso.decision_function(X_sound)
# decision_function = 설비마다 이상 점수. 0 보다 작을수록 더 외톨이(이상 쪽)입니다.
#   교재의 "M03 | anomaly_score = -0.12" 가 이 값입니다. 판정(0/1)은 이 점수를 0 에서 자른 것입니다.

print("=" * 60)
print("[4] IsolationForest 판정 (contamination =", CONTAM, ")")
print("    predict 가 준 값의 종류:", sorted(set(pred_raw.tolist())))
print("    바꾼 anomaly 값별 줄 수:", mimii["anomaly"].value_counts().sort_index().to_dict(), " (0=정상 1=이상)")
print("    이상 점수 범위:", round(float(mimii["score"].min()), 4), "~", round(float(mimii["score"].max()), 4))
print("    점수 < 0 인 설비 수:", int((mimii["score"] < 0).sum()), " = anomaly 1 인 설비 수:", int(mimii["anomaly"].sum()))
print()
print("    contamination 을 바꾸면 이상 표시가 몇 대에 붙나")
for c in (0.05, 0.18, 0.40):
    m = IsolationForest(contamination=c, random_state=SEED).fit(X_sound)
    n_flag = int((m.predict(X_sound) == -1).sum())
    print(f"      contamination {c:.2f} -> 이상 {n_flag:3d}대 ({n_flag / len(mimii) * 100:4.1f}%)")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- -1 이 이상, 1 이 정상입니다                    |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [4] IsolationForest 판정 (contamination = 0.18 )
# |       predict 가 준 값의 종류: [-1, 1]
# |       바꾼 anomaly 값별 줄 수: {0: 180, 1: 40}  (0=정상 1=이상)
# |       이상 점수 범위: -0.1564 ~ 0.147
# |       점수 < 0 인 설비 수: 40  = anomaly 1 인 설비 수: 40
# |
# |       contamination 을 바꾸면 이상 표시가 몇 대에 붙나
# |         contamination 0.05 -> 이상  11대 ( 5.0%)
# |         contamination 0.18 -> 이상  40대 (18.2%)
# |         contamination 0.40 -> 이상  88대 (40.0%)
# |
# | [읽는 법] 위 네 줄
# |   predict 가 준 값은 -1 과 1 두 가지이고, -1 이 이상입니다. np.where 로 바꾼 뒤
# |     1(이상)이 40대, 0(정상)이 180대입니다. 220 x 0.18 = 39.6 이라 40대입니다.
# |   이상 점수는 -0.1564 ~ 0.147. 점수가 0 보다 작은 설비가 정확히 40대로 anomaly 1 과 같습니다.
# |     판정(0/1)은 점수를 0 에서 자른 결과이고, contamination 은 '어디서 자를지' 를 정하는 값입니다.
# |
# | 아래 세 줄 - contamination 은 사람이 정해 준 몫입니다
# |   0.05 면 11대, 0.18 이면 40대, 0.40 이면 88대. 모델이 '이상이 몇 대인지' 알아낸 게 아니라
# |     우리가 준 비율만큼 가장 외톨이부터 잘라 준 것입니다.
# |   너무 낮으면(0.05) 이상 40대 중 대부분을 놓치고, 너무 높으면(0.40) 88대 중 적어도 48대가
# |     정상 설비입니다(이상은 40대뿐이니까). 0.18 은 이상 비율을 안다는 전제에서 고른 값입니다.
# |     과거 기록이 없는 새 설비라면 이 비율도 짐작입니다.
# |
# | 직접 해 볼 것
# |   위의 CONTAM = 0.18 을 0.10 으로 바꾸고 파일 끝까지 돌려 보세요.
# |     [5]번의 거짓 경보 수와 놓침 수가 각각 어느 쪽으로 움직이는지 적어 두세요.
# |   다시 0.30 으로 바꿔 같은 두 숫자를 적으세요. 두 숫자가 함께 줄어드는 값이 있나요?
# |   주의: 실험이 끝나면 CONTAM = 0.18 로 되돌리세요. 뒤쪽 상자의 숫자가 전부 이 값을 씁니다.
# |


# =====================================================================
# 5. 판정을 정답과 맞대기 - 거짓 경보와 놓침은 무게가 다르다   (교재 실습 A-3)
# =====================================================================
# 할 일: 모델 판정(anomaly)과 사람의 정답(label)을 교차표로 맞대고, 일치율을 구하고,
#   rms x spectral_centroid 산점도에 판정 색을 입혀 그립니다.
#   이상탐지는 학습에 정답을 안 썼지만, 우리에겐 정답이 있으니 채점은 할 수 있습니다.
#
# 용어: 거짓 경보(False Alarm) = 모델은 이상, 실제는 정상. 멀쩡한 설비를 점검하러 가는 헛걸음.
# 용어: 놓침(Miss) = 모델은 정상, 실제는 이상. 진짜 문제를 지나쳐 큰 고장으로 이어질 수 있음.
#   두 실수의 무게가 다릅니다. 거짓 경보는 돈과 시간 낭비, 놓침은 사고입니다.

print("=" * 60)
print("[5] 판정(anomaly) x 정답(label)")
cross = pd.crosstab(mimii["label"], mimii["anomaly"])
# crosstab(행, 열) = 두 열의 값 조합마다 몇 줄인지 세는 표 (06 파일)
cross.index = ["실제 정상(0)", "실제 이상(1)"]
cross.columns = ["판정 정상(0)", "판정 이상(1)"]
print(cross.to_string())
print()
false_alarm = int(((mimii["anomaly"] == 1) & (mimii["label"] == 0)).sum())
miss = int(((mimii["anomaly"] == 0) & (mimii["label"] == 1)).sum())
agree = (mimii["anomaly"] == mimii["label"]).mean()
print("    거짓 경보 (판정 이상 · 실제 정상):", false_alarm, "대")
print("    놓침     (판정 정상 · 실제 이상):", miss, "대")
print("    일치율:", round(float(agree), 4), " = accuracy_score:", round(accuracy_score(mimii["label"], mimii["anomaly"]), 4))
caught = int(((mimii["anomaly"] == 1) & (mimii["label"] == 1)).sum())  # 잡은 이상
print("    이상", int(mimii["label"].sum()), "대 중 잡은 비율:", round(caught / int(mimii["label"].sum()) * 100, 1), "%")
mimii.to_csv(os.path.join(OUT, "MIMII_판정결과.csv"), index=False, encoding="utf-8-sig")
print("    저장:", OUT_SHOW + "/MIMII_판정결과.csv", mimii.shape)

# 그림: rms 를 가로, spectral_centroid 를 세로로. 판정 색으로 나누고, 놓친 설비는 X 로 덧그립니다.
fig, ax = plt.subplots(figsize=(7, 5))
for flag, color, name in ((0, "tab:blue", "판정 정상"), (1, "tab:red", "판정 이상")):
    part = mimii[mimii["anomaly"] == flag]
    ax.scatter(part["rms"], part["spectral_centroid"], s=18, color=color, alpha=0.6, label=name)
missed = mimii[(mimii["anomaly"] == 0) & (mimii["label"] == 1)]
ax.scatter(missed["rms"], missed["spectral_centroid"], s=80, marker="x", color="black", label="놓침(실제 이상)")
ax.set_xlabel("rms (소리 세기)")
ax.set_ylabel("spectral_centroid (소리 높이)")
ax.set_title("IsolationForest 판정 - 이상은 오른쪽(큰 소리)과 위쪽(높은 소리)에")
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "MIMII_산점도.png"), dpi=100)
print("    저장:", OUT_SHOW + "/MIMII_산점도.png")
plt.show()
plt.close(fig)
# 교재는 sns.scatterplot(data=df, x="rms", y="spectral_centroid", hue="anomaly") 한 줄로 그립니다.
#   seaborn 이 있으면 그렇게 써도 같은 그림이 나옵니다. hue = 이 열 값으로 색을 나눠라.

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 놓침 칸부터 읽습니다                           |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [5] 판정(anomaly) x 정답(label)
# |             판정 정상(0)  판정 이상(1)
# |   실제 정상(0)       167        13
# |   실제 이상(1)        13        27
# |
# |       거짓 경보 (판정 이상 · 실제 정상): 13 대
# |       놓침     (판정 정상 · 실제 이상): 13 대
# |       일치율: 0.8818  = accuracy_score: 0.8818
# |       이상 40 대 중 잡은 비율: 67.5 %
# |       저장: outputs/22_정비판단/MIMII_판정결과.csv (220, 7)
# |       저장: outputs/22_정비판단/MIMII_산점도.png
# |
# | [그림] 창이 하나 뜹니다
# |   점 220개. 가로가 rms, 세로가 spectral_centroid 입니다.
# |   파란 점(판정 정상)은 대부분 왼쪽 가운데(rms 0.02~0.075, 높이 1500~2400)에 뭉쳐 있습니다.
# |   빨간 점(판정 이상)은 세 곳에 있습니다. 오른쪽(rms 0.1 넘게), 왼쪽 위(높이 2700~2820 의 작은 무리),
# |     그리고 파란 무리의 가장자리(높이 1300~1440 쪽, rms 0.015~0.02 쪽)입니다.
# |   검은 X(놓침) 13개는 두 덩어리입니다. 왼쪽 위 높이 2740~2800 무리 안에 8개,
# |     rms 0.08~0.113 · 높이 2070~2170 쪽에 5개입니다. 범례는 오른쪽 아래에 있습니다.
# |
# | [읽는 법] 교차표의 놓침 칸(왼쪽 아래)부터 읽으세요
# |   실제 이상 40대 중 27대를 잡고 13대를 놓쳤습니다(67.5%). 거짓 경보도 13대입니다.
# |   일치율 0.8818 은 교재의 약 0.92 보다 낮습니다. 데이터가 다르기 때문입니다.
# |   주의: 일치율 88% 는 '220대 중 194대가 맞았다' 입니다. 정상이 180대라 정상만 잘 맞혀도
# |     높게 나옵니다. 이상 쪽만 보면 67.5% 입니다. [10]번에서 같은 함정을 다시 봅니다.
# |
# | 그림으로 놓침의 이유를 보세요
# |   놓친 13대 중 8대는 rms 는 평범하고 소리 높이가 2740~2800 으로 높은 설비입니다.
# |     이 자리에는 이상 설비 16대가 무리를 지어 있습니다. 무리를 지으면 '외톨이' 가 아니라서
# |     IsolationForest 가 잘 고립시키지 못합니다. 16대 중 8대만 잡혔고, 나머지 8대는 점수가
# |     0 을 살짝 넘어(0.001~0.026) 정상 쪽으로 잘렸습니다. 이 방법의 약점입니다.
# |   나머지 5대는 rms 가 0.081~0.113 으로 정상 평균의 1.6~2.3배인 설비입니다. 소리 높이
# |     (2070~2170)와 거칠기가 정상 무리 한가운데라, 세 특징을 함께 보면 덜 튑니다.
# |     같은 rms 대에서 잡힌 설비는 대부분 다른 특징도 한쪽으로 치우쳐 있습니다
# |     (M167 은 소리 높이 1401, M082 는 거칠기 0.136).
# |   거짓 경보 13대는 정상 무리의 가장자리(소리 높이 1300~1440, rms 0.015~0.02, 거칠기 0.04 쪽)에
# |     있는 정상 설비입니다. 외톨이이긴 하지만 고장은 아닙니다. '이상 = 고장' 이 아닌 예입니다.
# |   정비 관점: 놓침 13대는 사고 쪽 실수, 거짓 경보 13대는 비용 쪽 실수입니다.
# |     숫자는 같아도 무게가 다릅니다.
# |


# =====================================================================
# 6. 이상 설비를 골라 판단 문장 쓰기 - 근거에 숫자를 넣는다   (교재 실습 A-4 CASE 1)
# =====================================================================
# 할 일: 이상 판정을 받은 설비 중 소리가 가장 큰(rms 최대) 설비를 골라,
#   정상 평균의 몇 배인지 계산하고 [2]번 함수로 4요소 문장을 만듭니다.
#   이상 점수가 가장 낮은(가장 외톨이) 설비도 같이 봅니다. 둘이 같은 설비가 아닐 수 있습니다.

print("=" * 60)
print("[6] 이상 판정 설비 중 대표 설비 고르기")
flagged = mimii[mimii["anomaly"] == 1]  # 이상 판정만 남깁니다
loudest = flagged.loc[flagged["rms"].idxmax()]
# idxmax() = 가장 큰 값이 있는 줄 번호. loc[줄 번호] 로 그 줄 전체를 꺼냅니다(05 파일)
normal_mean = normal[SOUND].mean()  # [3]번의 정상 평균 세 개
times = loudest[SOUND] / normal_mean  # 세 특징이 각각 정상 평균의 몇 배인가
print("    rms 가 가장 큰 이상 설비:", loudest["설비"], " (label =", int(loudest["label"]), ")")
print("      값     :", {c: round(float(loudest[c]), 4) for c in SOUND})
print("      정상 대비:", {c: round(float(times[c]), 2) for c in SOUND}, "배")
print("      이상 점수:", round(float(loudest["score"]), 4))
print()
strangest = flagged.loc[flagged["score"].idxmin()]
# idxmin() = 가장 작은 값의 줄 번호. 점수는 작을수록 더 외톨이입니다
print("    이상 점수가 가장 낮은 설비:", strangest["설비"], " 점수", round(float(strangest["score"]), 4),
      " rms", round(float(strangest["rms"]), 4))
print("    두 설비가 같은가?", loudest["설비"] == strangest["설비"])
print()
print("    판단 문장 (CASE 1 - 가장 시끄러운 설비)")
sentence_1 = judgment(
    loudest["설비"],
    f"rms {loudest['rms']:.3f} 로 정상 평균({normal_mean['rms']:.3f})의 {times['rms']:.1f}배, "
    f"이상 점수 {loudest['score']:.3f}",
    "이상 상태 (IsolationForest 이상 판정)",
    "다음 정기 점검 때 베어링 · 회전부를 우선 확인",
)
show(sentence_1)
# f"{값:.3f}" = 소수 셋째 자리까지, f"{값:.1f}" = 첫째 자리까지 적습니다.
#   loudest['rms'] 처럼 f-string 안에서 열 이름을 쓸 때는 바깥 따옴표(")와 다른 따옴표(')를 씁니다.

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 근거 칸에 '몇 배' 가 들어갔습니다              |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [6] 이상 판정 설비 중 대표 설비 고르기
# |       rms 가 가장 큰 이상 설비: M068  (label = 1 )
# |         값     : {'rms': 0.158, 'spectral_centroid': 1598.0, 'zero_crossing_rate': 0.1148}
# |         정상 대비: {'rms': 3.16, 'spectral_centroid': 0.81, 'zero_crossing_rate': 1.26} 배
# |         이상 점수: -0.1467
# |
# |       이상 점수가 가장 낮은 설비: M063  점수 -0.1564  rms 0.1462
# |       두 설비가 같은가? False
# |
# |       판단 문장 (CASE 1 - 가장 시끄러운 설비)
# |         [대상] M068
# |         [근거] rms 0.158 로 정상 평균(0.050)의 3.2배, 이상 점수 -0.147
# |         [판단] 이상 상태 (IsolationForest 이상 판정)
# |         [조치] 다음 정기 점검 때 베어링 · 회전부를 우선 확인
# |
# | [읽는 법] 두 대표 설비가 다릅니다
# |   rms 가 가장 큰 이상 설비는 M068(0.158, 정상 평균의 3.16배)인데, 이상 점수가 가장 낮은
# |     (가장 외톨이인) 설비는 M063(-0.1564)입니다. M068 의 점수는 -0.1467 로 그다음입니다.
# |   IsolationForest 는 세 특징을 함께 봅니다. M063 은 rms 가 0.1462 로 크면서 소리 높이 1542 ·
# |     거칠기 0.0584 로 낮은 쪽이라, rms 가 큰 이상 설비 무리에서도 한 발 떨어져 있습니다.
# |   M068 의 소리 높이는 0.81배로 오히려 정상보다 낮고, 거칠기는 1.26배입니다. 그래서 근거에
# |     '소리도 높다' 라고 쓰면 거짓이 됩니다. 근거에는 실제로 큰 숫자만 씁니다.
# |
# | 판단 문장을 4요소로 점검하세요
# |   대상 M068 · 근거 rms 3.2배와 이상 점수 · 판단 이상 상태 · 조치 베어링·회전부 확인.
# |   주의: 조치의 '베어링' 은 소리가 크다는 데서 나온 짐작입니다. 데이터는 '어디가' 아픈지
# |     모릅니다. 그래서 '교체' 가 아니라 '확인' 이라고 씁니다.
# |


# =====================================================================
# 함정 1 - label 을 X 에 넣어도 에러가 안 난다
# =====================================================================
# 할 일: 실수로 label 까지 X 에 넣고 IsolationForest 를 돌려, 일치율이 어떻게 바뀌는지 봅니다.
#   비지도 학습은 '정답 없이' 패턴만 보는 방법입니다. 정답을 보여 주면 그건 커닝입니다.
#   그런데 컴퓨터는 열 이름이 label 인지 모릅니다. 숫자 열 하나가 더 들어왔을 뿐이라 에러가 없습니다.
#
# 비유: 시험지에 정답을 연필로 살짝 적어 두고 푼 것과 같습니다. 점수는 오르지만
#       실제 시험(정답 없는 새 설비)에서는 그 연필 자국이 없습니다.

print("=" * 60)
print("[함정 1] label 을 X 에 넣으면")
X_cheat = mimii[SOUND + ["label"]]  # 잘못된 X - label 이 섞였습니다
cheat = IsolationForest(contamination=CONTAM, random_state=SEED).fit(X_cheat)
cheat_flag = np.where(cheat.predict(X_cheat) == -1, 1, 0)
print("    X 의 열:", list(X_cheat.columns))
print("    에러 없이 끝났습니다. 이상 판정:", int(cheat_flag.sum()), "대")
print("    일치율 - 바른 X:", round(accuracy_score(mimii["label"], mimii["anomaly"]), 4),
      " / label 넣은 X:", round(accuracy_score(mimii["label"], cheat_flag), 4))
print("    label 넣은 X 의 놓침:", int(((cheat_flag == 0) & (mimii["label"] == 1)).sum()), "대",
      " (바른 X 는", miss, "대)")
print()
print("    새 설비에는 label 이 없습니다 - 새 설비 3대로 예측을 해 보면")
new_rows = mimii[SOUND].head(3)  # label 이 없는 새 설비라고 생각합니다
try:
    cheat.predict(new_rows)
except ValueError as e:
    print("    -> ValueError:", str(e).split("\n")[0])

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 학습 때는 되고, 현장에서 터집니다              |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [함정 1] label 을 X 에 넣으면
# |       X 의 열: ['rms', 'spectral_centroid', 'zero_crossing_rate', 'label']
# |       에러 없이 끝났습니다. 이상 판정: 40 대
# |       일치율 - 바른 X: 0.8818  / label 넣은 X: 0.9273
# |       label 넣은 X 의 놓침: 8 대  (바른 X 는 13 대)
# |
# |       새 설비에는 label 이 없습니다 - 새 설비 3대로 예측을 해 보면
# |       -> ValueError: The feature names should match those that were passed during fit.
# |
# | [읽는 법] 점수가 올랐습니다 - 그래서 더 위험합니다
# |   label 을 넣었더니 일치율이 0.8818 에서 0.9273 으로, 놓침이 13대에서 8대로 좋아졌습니다.
# |   에러도 경고도 없습니다. 컴퓨터에게 label 은 0 과 1 이 적힌 네 번째 숫자 열일 뿐입니다.
# |     이상 40대만 1 이라 그 방향으로 튀어 보이니 더 잘 고립됐습니다. 정답을 보고 푼 것입니다.
# |   그런데 현장의 새 설비에는 label 이 없습니다. 맨 아래 ValueError 가 그 장면입니다.
# |     The feature names should match those that were passed during fit
# |     = 학습(fit) 때 받은 열 이름과 지금 받은 열 이름이 다르다.
# |   예측 때 똑같이 줄 수 없는 열은 처음부터 X 에 넣으면 안 됩니다.
# |   점수가 갑자기 좋아지면 먼저 "X 에 정답이나 정답의 단서가 섞였나" 를 확인하세요.
# |     [함정 2]도 같은 이야기입니다.
# |


# =====================================================================
# 실습 ① - 세 소리가 모두 높은 설비 찾기   (교재 실습 A-4 CASE 2)
# =====================================================================
# 할 일: 아래 [문제] 를 먼저 혼자 풀어 보고, 그다음 정답 코드와 비교합니다.
# [문제] [6]번은 rms 하나만 보고 대표 설비를 골랐습니다. 이번에는 '세 특징이 모두 높은'
#        설비를 '강하게 의심되는 설비' 로 골라 판단 문장을 쓰세요.
#
#        ① '높다' 의 기준을 정합니다 - 정상(label 0) 줄의 90% 분위(quantile(0.9))를
#           특징마다 구해 high_cut 에 담습니다
#        ② 세 특징이 모두 high_cut 보다 큰 설비를 strong 으로 고릅니다
#        ③ strong 이 몇 대인지, 그중 anomaly 1 과 label 1 이 각각 몇 대인지 셉니다
#        ④ strong 을 score 가 작은 순(가장 외톨이부터)으로 정렬해 앞 5대를 찍습니다
#        ⑤ 맨 앞 설비로 judgment() 4요소 문장을 만듭니다. 근거에 '세 특징 모두 정상 90% 선 위'
#           와 rms 배수를 넣습니다
#
# [예상] 정상 90% 선은 rms 0.064 · spectral_centroid 2269.15 · zero_crossing_rate 0.1142.
#        세 특징 모두 높은 설비는 3대뿐입니다(& 세 번으로 골라도 3대).
#        그중 anomaly 1 이 3대, label 1 이 2대, 정상(label 0)이 1대입니다.
#        가장 외톨이인 설비는 M079 (score -0.0217), rms 는 정상 평균의 1.3배입니다.
#        숫자가 안 맞으면 기준선을 mimii 전체가 아니라 normal(정상 줄)에서 구했는지 확인하세요.
#
#   힌트: '모두' 는 & 로 묶습니다. (mimii[c] > high_cut[c]) 를 세 번 & 로 이으면 됩니다.
#         DataFrame 끼리 한 번에 비교해도 됩니다 - (mimii[SOUND] > high_cut).all(axis=1)
#         두 방법은 같은 답을 줍니다. 두 번째가 짧지만 axis=1(가로로 '모두') 을 잊으면 틀립니다.
#
#   한 걸음 더: 정상 줄의 90% 분위를 기준으로 했으니, 정상 설비도 특징 하나쯤은 10% 확률로
#              선을 넘습니다. 세 개가 동시에 넘는 정상 설비는 얼마나 될까요? ③에서 셉니다.

# [여기를 채우세요]
# 힌트는 세 단으로 나눠 뒀습니다. 1단만 보고 먼저 해 보세요.
#   1단 방향  [3]번에서 만든 normal(정상 줄만)에서 기준선을 구하고, 전체 mimii 에 그 선을 댑니다.
#   2단 단계  ① 기준선 -> ② 세 조건을 '모두' 로 묶어 고르기 -> ③ 개수 세기
#             -> ④ score 로 정렬 -> ⑤ 4요소 문장
#   3단 모양  아래 뼈대의 ??? 를 채우면 됩니다.
#
#   ① high_cut = normal[SOUND].quantile(???)
#   ② strong = mimii[(mimii[SOUND] > high_cut).all(axis=???)]
#   ③ print("    세 특징 모두 높은 설비:", len(strong), "대")
#      print("    그중 anomaly 1:", int(strong["???"].sum()), "대 / label 1:", int(strong["label"].sum()), "대")
#   ④ top = strong.sort_values("score", kind="stable").head(5)
#      print(top[["설비"] + SOUND + ["score", "anomaly", "label"]].round(4).to_string(index=False))
#   ⑤ first = top.iloc[0]
#      print(judgment(first["설비"], f"...{first['rms'] / normal_mean['rms']:.1f}배", "???", "???"))
#
# 바로 아래가 실습 ① 의 정답 코드입니다. 위 뼈대를 보고 먼저 직접 써 본 다음 비교하세요.
# 맨 위 print 두 줄은 화면의 제목 줄입니다. 그대로 따라 치세요.
print("=" * 60)
print("[실습 ①] 세 소리가 모두 높은 설비")
high_cut = normal[SOUND].quantile(0.9)  # ①
print("    정상 90% 선:", {c: round(float(high_cut[c]), 4) for c in SOUND})
strong = mimii[(mimii[SOUND] > high_cut).all(axis=1)]  # ②
check = mimii[
    (mimii["rms"] > high_cut["rms"])
    & (mimii["spectral_centroid"] > high_cut["spectral_centroid"])
    & (mimii["zero_crossing_rate"] > high_cut["zero_crossing_rate"])
]
print("    세 특징 모두 높은 설비:", len(strong), "대  (& 세 번으로 고른 것:", len(check), "대)")  # ③
print("    그중 anomaly 1:", int(strong["anomaly"].sum()), "대 / label 1:", int(strong["label"].sum()), "대")
print("    그중 정상(label 0):", int((strong["label"] == 0).sum()), "대")
print()
top = strong.sort_values("score", kind="stable").head(5)  # ④
print("    가장 외톨이부터 5대")
print(top[["설비"] + SOUND + ["score", "anomaly", "label"]].round(4).to_string(index=False))
print()
first = top.iloc[0]  # ⑤
sentence_2 = judgment(
    first["설비"],
    f"rms·소리 높이·거칠기 세 특징 모두 정상 90% 선 위, rms 는 정상 평균의 "
    f"{first['rms'] / normal_mean['rms']:.1f}배",
    "강한 이상 의심 (세 특징 동시 상승)",
    "이번 주 안에 현장 청음 점검, 베어링 · 체결부 확인",
)
show(sentence_2, 4)

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 실습 ① 정답을 돌린 화면                        |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [실습 ①] 세 소리가 모두 높은 설비
# |       정상 90% 선: {'rms': 0.064, 'spectral_centroid': 2269.15, 'zero_crossing_rate': 0.1142}
# |       세 특징 모두 높은 설비: 3 대  (& 세 번으로 고른 것: 3 대)
# |       그중 anomaly 1: 3 대 / label 1: 2 대
# |       그중 정상(label 0): 1 대
# |
# |       가장 외톨이부터 5대
# |     설비    rms  spectral_centroid  zero_crossing_rate   score  anomaly  label
# |   M079 0.0661             2752.0              0.1513 -0.0217        1      1
# |   M012 0.0727             2334.2              0.1193 -0.0117        1      0
# |   M134 0.0642             2773.8              0.1459 -0.0009        1      1
# |
# |       [대상] M079
# |       [근거] rms·소리 높이·거칠기 세 특징 모두 정상 90% 선 위, rms 는 정상 평균의 1.3배
# |       [판단] 강한 이상 의심 (세 특징 동시 상승)
# |       [조치] 이번 주 안에 현장 청음 점검, 베어링 · 체결부 확인
# |
# | [읽는 법] 3대뿐입니다
# |   '세 특징 모두' 는 생각보다 엄격합니다. 특징 하나는 정상 설비도 10% 확률로 선을 넘지만,
# |     셋이 동시에 넘는 일은 드뭅니다. 220대 중 3대가 남았습니다.
# |   그중 M012 는 label 0(정상)인데 anomaly 는 1 입니다. [5]번의 거짓 경보 13대 중 하나입니다.
# |     세 특징이 다 높은데도 정상인 설비가 있습니다. '모두 높다' 도 고장의 증거가 아니라 의심의 근거입니다.
# |   이상 40대 중 이 조건에 걸린 건 M079 · M134 두 대뿐입니다. 이상 설비 대부분은 세 특징 중
# |     한두 개만 큽니다. [5]번 그림의 오른쪽 무리는 rms 만, 왼쪽 위 무리는 소리 높이·거칠기만 컸습니다.
# |     M079 · M134 는 그 왼쪽 위 무리 중 rms 가 겨우 0.064 선을 넘은 두 대입니다.
# |   M079 의 rms 는 정상 평균의 1.3배로 크지 않습니다. 대신 세 방향이 모두 조금씩 높아
# |     이상 판정을 받았습니다(-0.0217). CASE 1(rms 3.2배인 M068)과 다른 종류의 근거입니다.
# |     리포트에는 두 종류를 나눠 적습니다.
# |


# =====================================================================
#  여기서부터 고장 분류 - 데이터가 소리 표에서 엔진 표로 바뀝니다
# =====================================================================
#  앞 [3]~[6]은 '지금 평소와 다른가' 를 정답 없이 물었습니다(이상탐지).
#  [7]~[13]은 '곧 고장 나나' 를 정답을 보여 주며 가르칩니다(고장 분류). 20·21 파일의 복습입니다.
#  새 설비라 과거 고장 기록이 없으면 정답을 만들 수 없으니 이상탐지부터 시작합니다.
#  고장까지 돌린 기록이 있으면 정답(RUL · failure_soon)을 만들 수 있어 분류와 회귀를 쓸 수 있습니다.
# =====================================================================


# =====================================================================
# 7. RUL 과 failure_soon 만들기 - 마지막 cycle 빼기 지금 cycle
# =====================================================================
# 할 일: 엔진마다 마지막 cycle 을 구해 RUL(남은 수명)을 계산하고,
#   RUL 이 30 이하면 1(고장 임박), 아니면 0 인 failure_soon 열을 만듭니다.
#
# 비유: 200쪽짜리 책의 50쪽을 읽고 있으면 남은 쪽은 150쪽입니다. 끝 쪽수를 알아야 뺄 수 있습니다.
#       이 표는 엔진을 고장 날 때까지 돌린 기록이라 '끝 쪽수'(마지막 cycle)를 압니다.
#       비유와 다른 점: 지금 돌고 있는 엔진은 끝을 모릅니다. 그래서 과거 기록으로 배우고,
#       새 엔진에는 예측을 씁니다(2부 [26]번).
#
# 용어: transform("max") = 묶음(엔진)마다 최댓값을 구해, 그 묶음의 모든 줄에 같은 값을 붙여 줍니다.
#       agg("max") 는 엔진 5개에 값 5개를 주지만, transform 은 1116줄에 1116개를 줍니다.
#       그래서 time_cycles 와 바로 뺄 수 있습니다(06 파일 groupby 의 사촌).

cmapss = cmapss_raw.copy()
last_cycle = cmapss.groupby("unit_nr")["time_cycles"].transform("max")
cmapss["RUL"] = last_cycle - cmapss["time_cycles"]
cmapss["failure_soon"] = (cmapss["RUL"] <= 30).astype(int)
# (RUL <= 30) 은 참거짓 열, astype(int) 로 True -> 1, False -> 0 으로 바꿉니다.
# 30 은 교육용 기준입니다. 현장에서는 부품 주문·정비 준비에 걸리는 시간을 보고 정합니다.

print("=" * 60)
print("[7] RUL 과 failure_soon")
print("    엔진별 마지막 cycle:", cmapss.groupby("unit_nr")["time_cycles"].max().to_dict())
print("    agg 로 구하면 값", len(cmapss.groupby("unit_nr")["time_cycles"].max()), "개 / transform 으로 구하면 값", len(last_cycle), "개")
print()
print("    엔진 1 의 처음 2줄과 끝 32줄 근처")
eng1 = cmapss[cmapss["unit_nr"] == 1][["unit_nr", "time_cycles", "RUL", "failure_soon"]]
print(eng1.iloc[[0, 1, 159, 160, 161, 162, 190, 191]].to_string())
print()
print("    failure_soon 값별 줄 수:", cmapss["failure_soon"].value_counts().to_dict())
print("    고장 임박 비율:", round(cmapss["failure_soon"].mean() * 100, 1), "%")
print("    엔진마다 임박 줄 수:", cmapss.groupby("unit_nr")["failure_soon"].sum().to_dict())

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- RUL 30 이하가 엔진마다 31줄씩                  |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [7] RUL 과 failure_soon
# |       엔진별 마지막 cycle: {1: 192, 2: 287, 3: 179, 4: 189, 5: 269}
# |       agg 로 구하면 값 5 개 / transform 으로 구하면 값 1116 개
# |
# |       엔진 1 의 처음 2줄과 끝 32줄 근처
# |        unit_nr  time_cycles  RUL  failure_soon
# |   0          1            1  191             0
# |   1          1            2  190             0
# |   159        1          160   32             0
# |   160        1          161   31             0
# |   161        1          162   30             1
# |   162        1          163   29             1
# |   190        1          191    1             1
# |   191        1          192    0             1
# |
# |       failure_soon 값별 줄 수: {0: 961, 1: 155}
# |       고장 임박 비율: 13.9 %
# |       엔진마다 임박 줄 수: {1: 31, 2: 31, 3: 31, 4: 31, 5: 31}
# |
# | [읽는 법] transform 이 1116개를 돌려준 것이 핵심입니다
# |   agg 로 구하면 엔진 5개에 값 5개, transform 으로 구하면 줄마다 하나씩 1116개입니다.
# |     그래서 last_cycle - time_cycles 를 줄끼리 바로 뺄 수 있습니다.
# |   엔진 1 은 192 cycle 에서 끝났습니다. 1 cycle 째 RUL 은 191, 마지막 192 cycle 째는 0 입니다.
# |   RUL 31(161 cycle)까지는 0, RUL 30(162 cycle)부터 1 입니다. 30 '이하' 라서 30 이 1 쪽입니다.
# |   엔진마다 임박 줄이 31줄씩(RUL 30, 29, ..., 0 -> 31개), 5대라 155줄입니다.
# |     155 / 1116 = 13.9%. 교재(약 17%)보다 적은 것은 이 샘플의 엔진들이 평균 223 cycle 로
# |     오래 버텨서 임박 31줄이 차지하는 몫이 작기 때문입니다.
# |   주의: RUL 은 '고장까지 돌린 기록' 이라서 계산할 수 있습니다. 지금 돌고 있는 엔진은 마지막
# |     cycle 을 모르니 RUL 도 모릅니다. 그래서 과거 기록으로 배워 새 엔진에 예측합니다.
# |


# =====================================================================
# 8. X · y 와 학습/평가 나누기 - stratify 로 임박 비율을 양쪽에 똑같이   (교재 실습 B-1)
# =====================================================================
# 할 일: 센서 6개를 X, failure_soon 을 y 로 두고 학습용 70% · 평가용 30% 로 나눕니다.
#   임박이 13.9% 뿐이라 그냥 나누면 한쪽에 임박이 몰릴 수 있습니다. stratify=y 로 비율을 맞춥니다.
#
# 용어: stratify = '층을 맞춰 나눠라'. y 의 0·1 비율이 학습·평가 양쪽에서 같도록 나눕니다.
#       반 학생을 두 모둠으로 나눌 때 남녀 비율을 양쪽에 똑같이 맞추는 것과 같습니다.
# 주의: X 에 넣지 않는 열 - unit_nr(이름표) · time_cycles(나이) · RUL(정답 그 자체).
#   RUL 을 넣으면 어떻게 되는지는 바로 아래 [함정 2]에서 봅니다.

X = cmapss[SENSORS]
y = cmapss["failure_soon"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=SEED, stratify=y)
# 돌려받는 순서가 X 학습 · X 평가 · y 학습 · y 평가 입니다. 순서를 바꿔 받으면 에러 없이 틀립니다.

print("=" * 60)
print("[8] 학습/평가 나누기 (test_size=0.3, stratify=y)")
print("    X:", X.shape, " y:", y.shape)
print("    X 에 든 열:", list(X.columns))
print("    학습:", X_tr.shape, " 평가:", X_te.shape)
print("    임박 비율 - 전체", round(y.mean() * 100, 2), "% / 학습", round(y_tr.mean() * 100, 2), "% / 평가",
      round(y_te.mean() * 100, 2), "%")
print("    평가용 임박:", int(y_te.sum()), "줄 / 평가용 정상:", int((y_te == 0).sum()), "줄")
print()
_, _, _, y_te_plain = train_test_split(X, y, test_size=0.3, random_state=SEED)
# 비교용으로 stratify 없이 한 번 더 나눠 봅니다. 앞의 셋은 안 쓰니 _ 로 받습니다(버리는 이름)
print("    stratify 없이 나누면 평가용 임박 비율:", round(y_te_plain.mean() * 100, 2), "%",
      "(", int(y_te_plain.sum()), "줄)")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 781 대 335, 임박 비율이 양쪽 다 13.9%          |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [8] 학습/평가 나누기 (test_size=0.3, stratify=y)
# |       X: (1116, 6)  y: (1116,)
# |       X 에 든 열: ['s_2', 's_3', 's_4', 's_7', 's_11', 's_15']
# |       학습: (781, 6)  평가: (335, 6)
# |       임박 비율 - 전체 13.89 % / 학습 13.83 % / 평가 14.03 %
# |       평가용 임박: 47 줄 / 평가용 정상: 288 줄
# |
# |       stratify 없이 나누면 평가용 임박 비율: 10.75 % ( 36 줄)
# |
# | [읽는 법] 세 비율을 비교하세요 - 13.89 · 13.83 · 14.03
# |   stratify=y 로 나누니 전체 · 학습 · 평가의 임박 비율이 거의 같습니다. 평가용 335줄에 임박 47줄입니다.
# |   stratify 없이 같은 씨앗으로 나누면 평가용 임박이 36줄(10.75%)입니다. 11줄이 학습 쪽으로 쏠렸습니다.
# |     임박이 적은 데이터는 이렇게 한쪽이 비기 쉽습니다. 평가용 임박이 적으면 재현율이 크게 출렁입니다.
# |   781 + 335 = 1116. 1116 x 0.3 = 334.8 을 올려서 335줄이 평가용입니다.
# |   교재의 학습 약 3793 / 평가 약 1626 과 비율(7:3)은 같고 크기만 다릅니다.
# |
# | 직접 해 볼 것
# |   train_test_split 두 군데의 random_state=SEED 를 random_state=0 으로 바꿔 돌려 보세요.
# |     stratify 있는 쪽과 없는 쪽의 평가용 임박 비율이 각각 어떻게 바뀌나요?
# |   씨앗을 1, 2, 3 으로 바꿔 가며 stratify 없는 쪽의 비율만 적어 보세요. 얼마나 흔들리나요?
# |   주의: 실험이 끝나면 random_state=SEED (42) 로 되돌리세요. 뒤쪽 숫자가 전부 이 나눔을 씁니다.
# |


# =====================================================================
# 함정 2 - RUL 을 X 에 넣으면 '완벽한' 모델이 나온다
# =====================================================================
# 할 일: 실수로 RUL 을 X 에 넣고 랜덤 포레스트를 돌려 봅니다. 점수가 얼마나 좋아지는지 봅니다.
#   failure_soon 은 RUL 로 만든 열입니다(RUL <= 30). X 에 RUL 이 있으면 모델은 센서를 볼 필요 없이
#   'RUL 이 30 이하인가' 하나만 배우면 됩니다. 정답을 베끼는 셈입니다(정답 누수, leakage).

print("=" * 60)
print("[함정 2] RUL 을 X 에 넣으면")
X_leak = cmapss[SENSORS + ["RUL"]]
Xl_tr, Xl_te, yl_tr, yl_te = train_test_split(X_leak, y, test_size=0.3, random_state=SEED, stratify=y)
leak_model = RandomForestClassifier(n_estimators=100, random_state=SEED).fit(Xl_tr, yl_tr)
leak_pred = leak_model.predict(Xl_te)
print("    정확도:", round(accuracy_score(yl_te, leak_pred), 4), " 임박 재현율:", round(recall_score(yl_te, leak_pred), 4))
print("    센서별 중요도:", {c: round(float(v), 3) for c, v in zip(X_leak.columns, leak_model.feature_importances_)})
# zip(이름들, 값들) = 두 목록을 한 칸씩 짝지어 줍니다. 이름-값 쌍을 사전으로 모았습니다.

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 1.0 이 나오면 기뻐하지 말고 의심하세요         |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [함정 2] RUL 을 X 에 넣으면
# |       정확도: 1.0  임박 재현율: 1.0
# |       센서별 중요도: {'s_2': 0.035, 's_3': 0.025, 's_4': 0.018, 's_7': 0.188, 's_11': 0.092, 's_15': 0.122, 'RUL': 0.52}
# |
# | [읽는 법] 1.0 은 축하할 숫자가 아니라 의심할 숫자입니다
# |   정확도 1.0, 임박 재현율 1.0. 평가용 335줄을 하나도 안 틀렸습니다.
# |   중요도를 보면 RUL 이 0.52 로, 센서 여섯 개를 합친 것(0.48)보다 큽니다. 모델이 센서 대신 RUL 을 보고
# |     'RUL 이 30 이하인가' 를 다시 계산했을 뿐입니다.
# |   현장의 엔진은 RUL 을 모릅니다(그걸 알려고 모델을 만듭니다). 이 모델은 현장에서 쓸 수 없습니다.
# |   교재가 X 에서 빼라고 한 열은 셋입니다. unit_nr(이름표) · time_cycles(나이) · RUL(정답 그 자체).
# |   [함정 1]과 같은 결론입니다. 점수가 너무 좋으면 X 에 정답이 새어 들었는지부터 봅니다.
# |


# =====================================================================
# 9. 랜덤 포레스트 학습과 중요 센서 - 숲의 다수결   (교재 실습 B-2)
# =====================================================================
# 할 일: 나무 100그루짜리 랜덤 포레스트를 학습 데이터로 fit, 평가 데이터로 predict 하고,
#   어느 센서를 판단에 많이 썼는지(feature_importances_) 봅니다.
#
# 비유: 한 사람에게 물으면 실수가 많지만, 100명에게 물어 다수결로 정하면 덜 흔들립니다.
#       나무 하나하나는 "s_7 이 이 값보다 큰가?" 같은 질문을 몇 번 하는 사람입니다(20 파일).

rf = RandomForestClassifier(n_estimators=100, random_state=SEED)
rf.fit(X_tr, y_tr)
y_pred = rf.predict(X_te)  # predict 에는 X 만 넣습니다. 정답(y)은 채점할 때만 씁니다

print("=" * 60)
print("[9] 랜덤 포레스트 (n_estimators=100)")
print("    예측값 종류:", sorted(set(y_pred.tolist())), " 예측 임박:", int(y_pred.sum()), "줄 / 실제 임박:", int(y_te.sum()), "줄")
importance = pd.Series(rf.feature_importances_, index=SENSORS).sort_values(ascending=False)
# feature_importances_ = 센서마다 '판단에 얼마나 많이 쓰였나'. 더하면 1 입니다.
print("    센서 중요도 (큰 순)")
print(importance.round(3).to_string())
print("    합계:", round(float(importance.sum()), 6))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 예측에 0 과 1 이 둘 다 나오면 학습 성공        |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [9] 랜덤 포레스트 (n_estimators=100)
# |       예측값 종류: [0, 1]  예측 임박: 42 줄 / 실제 임박: 47 줄
# |       센서 중요도 (큰 순)
# |   s_7     0.373
# |   s_15    0.223
# |   s_11    0.161
# |   s_2     0.099
# |   s_3     0.079
# |   s_4     0.064
# |       합계: 1.0
# |
# | [읽는 법] 예측에 0 과 1 이 둘 다 나왔으니 학습은 됐습니다
# |   예측 임박 42줄, 실제 임박 47줄. 개수가 비슷하다고 같은 줄을 맞힌 건 아닙니다.
# |     몇 줄이 겹치는지는 [11]번에서 셉니다.
# |   중요도 1위 s_7(0.373), 2위 s_15(0.223), 3위 s_11(0.161). 여섯 개를 더하면 1.0 입니다.
# |   교재는 sensor_7 0.29 · sensor_15 0.20 순입니다. 1·2위가 같은 센서이고 값은 데이터마다 다릅니다.
# |   주의: 중요도는 '모델이 많이 쓴 센서' 이지 '고장 원인인 센서' 가 아닙니다. 정비팀에 전할 때는
# |     "s_7 이 고장 원인" 이 아니라 "s_7 의 변화가 임박 판단에 가장 많이 쓰였다" 라고 씁니다.
# |


# =====================================================================
# 10. 정확도만 보면 속는다 - '전부 정상' 이라 찍기만 해도 86점
# =====================================================================
# 할 일: 아무것도 안 배우고 '전부 0(정상)' 이라고만 답하는 엉터리 모델의 정확도를 구해,
#   랜덤 포레스트의 정확도와 나란히 놓습니다. 그리고 둘이 임박을 몇 건 잡았는지 봅니다.
#   11 파일 [14]번(고장 6% 데이터에서 '전부 정상' 이 94점)과 같은 함정입니다.

dummy_pred = np.zeros(len(y_te), dtype=int)  # 평가용 335줄 모두 0
print("=" * 60)
print("[10] 정확도 비교")
print("    '전부 정상' 엉터리:", round(accuracy_score(y_te, dummy_pred), 4),
      " 임박 잡은 수:", int(((dummy_pred == 1) & (y_te == 1)).sum()), "/", int(y_te.sum()))
print("    랜덤 포레스트    :", round(accuracy_score(y_te, y_pred), 4),
      " 임박 잡은 수:", int(((y_pred == 1) & (y_te == 1)).sum()), "/", int(y_te.sum()))
print("    두 정확도의 차이:", round(accuracy_score(y_te, y_pred) - accuracy_score(y_te, dummy_pred), 4))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 86점짜리 엉터리는 임박을 0건 잡습니다          |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [10] 정확도 비교
# |       '전부 정상' 엉터리: 0.8597  임박 잡은 수: 0 / 47
# |       랜덤 포레스트    : 0.9254  임박 잡은 수: 32 / 47
# |       두 정확도의 차이: 0.0657
# |
# | [읽는 법] 0.8597 과 0.9254 - 차이는 0.0657 뿐입니다
# |   '전부 정상' 이라고만 답해도 정확도가 86% 입니다. 평가용 335줄 중 288줄이 정상이라서입니다(288/335).
# |   그런데 임박 47줄 중 잡은 건 0줄입니다. 정비에는 아무 쓸모가 없습니다.
# |   랜덤 포레스트는 92.5% 로 6.6%p 높을 뿐인데 임박을 32줄 잡습니다. 정확도의 작은 차이 뒤에
# |     '0 대 32' 가 숨어 있습니다.
# |   교재의 83% vs 96% 와 같은 이야기입니다. 소수인 임박을 잡고 싶으면 정확도가 아니라
# |     임박 줄을 따로 봅니다([11]·[12]번).
# |


# =====================================================================
# 11. 혼동행렬을 정비 말로 - 놓침 칸부터 읽는다
# =====================================================================
# 할 일: confusion_matrix 로 네 칸을 구하고, 칸마다 정비 현장의 이름을 붙여 다시 찍습니다.
#
#                    예측 정상(0)            예측 임박(1)
#   실제 정상(0)     잘 맞힘 TN               거짓 경보 FP  (헛걸음 비용)
#   실제 임박(1)     놓침 FN  (사고 위험)      잘 잡음 TP   (진짜 위험 포착)
#
# 용어: ravel() = 2x2 표를 한 줄로 펴서 [TN, FP, FN, TP] 순서로 꺼냅니다(21 파일).
#       순서는 '왼쪽 위부터 오른쪽으로, 그다음 아랫줄' 입니다.

cm = confusion_matrix(y_te, y_pred)
tn, fp, fn, tp = cm.ravel()
print("=" * 60)
print("[11] 혼동행렬 (행 = 실제, 열 = 예측)")
print(pd.DataFrame(cm, index=["실제 정상(0)", "실제 임박(1)"], columns=["예측 정상(0)", "예측 임박(1)"]).to_string())
print()
print("    잘 맞힘 TN:", int(tn), "  거짓 경보 FP:", int(fp))
print("    놓침   FN:", int(fn), "  잘 잡음   TP:", int(tp))
print("    -> 정비 말로: 임박", int(fn + tp), "줄 중", int(tp), "줄을 잡고", int(fn), "줄을 놓쳤다.",
      "헛걸음은", int(fp), "번")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 네 칸 중 정비가 가장 무서워하는 건 FN          |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [11] 혼동행렬 (행 = 실제, 열 = 예측)
# |             예측 정상(0)  예측 임박(1)
# |   실제 정상(0)       278        10
# |   실제 임박(1)        15        32
# |
# |       잘 맞힘 TN: 278   거짓 경보 FP: 10
# |       놓침   FN: 15   잘 잡음   TP: 32
# |       -> 정비 말로: 임박 47 줄 중 32 줄을 잡고 15 줄을 놓쳤다. 헛걸음은 10 번
# |
# | [읽는 법] 네 칸을 정비 말로 옮기세요
# |   TN 278 정상을 정상으로 / FP 10 멀쩡한 엔진에 헛걸음 / FN 15 임박을 놓침 / TP 32 진짜 위험을 잡음.
# |   더하면 335 입니다. 실제 임박은 FN + TP = 47, 예측 임박은 FP + TP = 42 입니다.
# |   정비는 왼쪽 아래 FN 15 부터 봅니다. 임박 47줄 중 15줄(약 3분의 1)을 놓쳤습니다.
# |     "곧 고장 나는데 정상이라고 본" 엔진입니다. 사고 쪽 실수입니다.
# |   FP 10 은 비용 쪽 실수입니다. 귀찮지만 위험하지는 않습니다.
# |   주의: confusion_matrix(y_te, y_pred) 의 순서는 (실제, 예측) 입니다. 거꾸로 넣으면 FP 와 FN 이
# |     뒤바뀌는데 에러는 나지 않습니다.
# |


# =====================================================================
# 12. 정밀도 · 재현율 · F1 - 정비는 보통 재현율을 먼저 본다   (교재 실습 B-3)
# =====================================================================
# 할 일: 세 지표를 하나씩 계산하고, classification_report 로 한 표에 모아 봅니다.
#
# 용어: 정밀도(precision) = 임박이라고 경보한 것 중 진짜 임박의 비율 = TP / (TP + FP)
#       낮으면 양치기 소년이 됩니다. 경보가 자꾸 틀리면 결국 아무도 안 믿습니다.
# 용어: 재현율(recall) = 실제 임박 중 모델이 잡아낸 비율 = TP / (TP + FN)
#       낮으면 진짜 위험이 그물을 빠져나갑니다. 설비가 멈추면 손해가 큰 공장은 이쪽을 먼저 봅니다.
# 용어: F1 = 정밀도와 재현율의 조화 평균. 둘 중 하나만 높으면 F1 은 낮게 나옵니다.

prec = precision_score(y_te, y_pred)
rec = recall_score(y_te, y_pred)
f1 = f1_score(y_te, y_pred)
print("=" * 60)
print("[12] 세 지표")
print("    정밀도:", round(prec, 4), " = TP / (TP + FP) =", int(tp), "/", int(tp + fp))
print("    재현율:", round(rec, 4), " = TP / (TP + FN) =", int(tp), "/", int(tp + fn))
print("    F1    :", round(f1, 4), " = 2 x P x R / (P + R) =", round(2 * prec * rec / (prec + rec), 4))
print()
print(classification_report(y_te, y_pred, target_names=["정상(0)", "임박(1)"], digits=3))
print("    재현율을 사람 말로: 실제 임박 100줄이 있으면 약", round(rec * 100), "줄을 잡고 약",
      round((1 - rec) * 100), "줄을 놓친다")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 정확도 말고 '임박(1)' 줄의 recall              |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [12] 세 지표
# |       정밀도: 0.7619  = TP / (TP + FP) = 32 / 42
# |       재현율: 0.6809  = TP / (TP + FN) = 32 / 47
# |       F1    : 0.7191  = 2 x P x R / (P + R) = 0.7191
# |
# |                 precision    recall  f1-score   support
# |
# |          정상(0)      0.949     0.965     0.957       288
# |          임박(1)      0.762     0.681     0.719        47
# |
# |       accuracy                          0.925       335
# |      macro avg      0.855     0.823     0.838       335
# |   weighted avg      0.923     0.925     0.924       335
# |
# |       재현율을 사람 말로: 실제 임박 100줄이 있으면 약 68 줄을 잡고 약 32 줄을 놓친다
# |
# | [읽는 법] 위 세 줄과 표의 '임박(1)' 줄이 같은 숫자입니다
# |   정밀도 0.762 = 32/42. 임박이라고 경보한 42번 중 32번이 진짜였습니다.
# |   재현율 0.681 = 32/47. 실제 임박 47줄 중 32줄을 잡았습니다.
# |   F1 0.719 는 둘 중 작은 쪽(0.681)에 가깝습니다. 조화 평균은 약한 쪽으로 끌려 내려갑니다.
# |   표의 accuracy 0.925 는 [10]번의 그 정확도입니다. 정상(0) 줄은 recall 이 0.965 로 아주 높습니다.
# |     정상이 많고 잘 맞히는 쪽이 전체 숫자를 끌어올립니다.
# |   교재는 임박 재현율이 약 0.86 입니다. 이 데이터에서는 0.681 로 낮아서 [13]번에서 임계값을 움직입니다.
# |   support = 그 줄의 실제 개수(정상 288, 임박 47). macro avg 는 두 줄의 단순 평균,
# |     weighted avg 는 줄 수만큼 무게를 준 평균입니다.
# |


# =====================================================================
# 13. 임계값을 움직이면 - 줄다리기와 두 공장   (교재 실습 B-4)
# =====================================================================
# 할 일: predict 대신 predict_proba 로 '임박일 확률' 을 받아, 자르는 기준(임계값)을
#   0.3 · 0.5 · 0.7 로 바꿔 가며 정밀도 · 재현율 · F1 · 놓침 · 헛걸음을 비교합니다.
#
# 용어: predict_proba = 줄마다 [정상일 확률, 임박일 확률] 두 숫자를 줍니다. [:, 1] 이 임박 쪽.
#       predict 는 이 확률을 0.5 에서 자른 것과 같습니다(랜덤 포레스트는 나무 100그루 중
#       임박에 표를 던진 비율이 확률입니다).
# 비유: 화재 경보기의 감도. 감도를 높이면(임계값을 낮추면) 토스트 굽는 연기에도 울리지만
#       진짜 불은 절대 안 놓칩니다. 감도를 낮추면 조용하지만 작은 불을 놓칩니다.

proba = rf.predict_proba(X_te)[:, 1]
print("=" * 60)
print("[13] 임계값별 결과 (평가용", len(y_te), "줄, 실제 임박", int(y_te.sum()), "줄)")
print("    predict 와 '확률 >= 0.5' 가 같은가?", bool(((proba >= 0.5).astype(int) == y_pred).all()))
print(f"    {'임계값':>6} {'정밀도':>7} {'재현율':>7} {'F1':>7} {'놓침':>5} {'헛걸음':>6}")
for t in (0.3, 0.5, 0.7):
    p_t = (proba >= t).astype(int)
    fn_t = int(((p_t == 0) & (y_te == 1)).sum())
    fp_t = int(((p_t == 1) & (y_te == 0)).sum())
    print(f"    {t:>9.1f} {precision_score(y_te, p_t):>10.3f} {recall_score(y_te, p_t):>10.3f}"
          f" {f1_score(y_te, p_t):>8.3f} {fn_t:>7d} {fp_t:>9d}")
# f"{값:>9.1f}" = 오른쪽 정렬로 9칸, 소수 첫째 자리. 한글 제목은 칸 폭이 달라 숫자 칸 폭을 따로 맞췄습니다
print()
THRESH = 0.3  # 24시간 라인이라고 보고 고른 임계값. 직접 해 볼 것에서 바꿀 값
p_line = (proba >= THRESH).astype(int)
print("    CASE 1 - 24시간 가동 라인 (멈추면 큰 손해 -> 놓침이 가장 비싸다)")
print("      임계값", THRESH, "-> 놓침", int(((p_line == 0) & (y_te == 1)).sum()), "줄, 헛걸음",
      int(((p_line == 1) & (y_te == 0)).sum()), "번")
print("    CASE 2 - 인력이 적은 소규모 공장 (헛걸음 비용이 크다 -> 확실할 때만 출동)")
print("      임계값 0.7 -> 정밀도", round(precision_score(y_te, (proba >= 0.7).astype(int)), 3))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 하나를 올리면 하나가 내려갑니다                |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [13] 임계값별 결과 (평가용 335 줄, 실제 임박 47 줄)
# |       predict 와 '확률 >= 0.5' 가 같은가? True
# |          임계값     정밀도     재현율      F1    놓침    헛걸음
# |             0.3      0.656      0.851    0.741       7        21
# |             0.5      0.762      0.681    0.719      15        10
# |             0.7      0.806      0.532    0.641      22         6
# |
# |       CASE 1 - 24시간 가동 라인 (멈추면 큰 손해 -> 놓침이 가장 비싸다)
# |         임계값 0.3 -> 놓침 7 줄, 헛걸음 21 번
# |       CASE 2 - 인력이 적은 소규모 공장 (헛걸음 비용이 크다 -> 확실할 때만 출동)
# |         임계값 0.7 -> 정밀도 0.806
# |
# | [읽는 법] 표를 위에서 아래로 읽으세요 - 줄다리기입니다
# |   임계값 0.3  재현율 0.851, 놓침  7줄, 헛걸음 21번
# |   임계값 0.5  재현율 0.681, 놓침 15줄, 헛걸음 10번  (= predict 그대로. 맨 위 True 가 그 확인)
# |   임계값 0.7  재현율 0.532, 놓침 22줄, 헛걸음  6번
# |   임계값을 낮추면 놓침이 줄고 헛걸음이 늘고, 높이면 반대입니다. 둘을 같이 줄이는 손잡이는 없습니다.
# |   F1 은 0.3 에서 0.741 로 가장 높습니다. 기본값 0.5 가 늘 균형점인 것은 아닙니다.
# |
# | 두 공장은 같은 모델에 다른 임계값을 씁니다
# |   CASE 1 24시간 라인은 놓침이 가장 비싸니 0.3. 놓침이 15 에서 7 로 줄고 헛걸음이 10 에서 21 로 늡니다.
# |   CASE 2 인력이 적은 공장은 0.7. 경보 31번 중 25번이 진짜(정밀도 0.806)라 헛걸음이 6번뿐입니다.
# |   임계값은 모델이 아니라 공장 사정이 정합니다. 이 파일은 뒤에서 THRESH = 0.3 을 씁니다.
# |
# | 직접 해 볼 것
# |   THRESH = 0.3 을 0.2 로, 다시 0.1 로 바꿔 돌려 보세요. 놓침과 헛걸음을 적어 두세요.
# |     놓침이 0 이 되는 임계값이 있나요? 그때 헛걸음은 몇 번인가요?
# |   그 헛걸음 수가 '하루 정비 인원 2명' 인 공장에서 감당할 만한 숫자인지 생각해 보세요.
# |   주의: 실험이 끝나면 THRESH = 0.3 으로 되돌리세요. [14]·[25]번이 이 값을 씁니다.
# |


# =====================================================================
# 14. 같은 엔진에 두 모델을 함께 - 한쪽만 경고해도 무시하지 않는다
# =====================================================================
# 할 일: 평가용 엔진 줄(335줄)에 이상탐지(IsolationForest)와 고장 분류(랜덤 포레스트)를 둘 다 돌리고,
#   두 결과를 묶어 정비 등급을 매깁니다. 등급마다 실제 임박이 몇 줄이었는지 확인합니다.
#
#   이상탐지   고장분류(임계값 0.3)   정비 판단
#   이상       임박                   최우선 점검
#   정상       임박                   점검 (분류 근거)
#   이상       정상                   관찰 대상
#   정상       정상                   정상 운영
#   교재 표는 세 줄(이상·임박 / 이상·정상 / 정상·정상)입니다. '정상·임박' 줄을 우리가 더했습니다.
#     분류가 임박이라 했는데 이상탐지가 조용하다고 넘기면 [12]번의 재현율을 버리는 셈이라서입니다.
#
# 이상탐지는 정답 없이 배우니, 학습용 X 로 fit 하고 평가용 X 에 predict 합니다.
#   contamination 은 이 표의 임박 비율(13.9%)에 가깝게 0.14 로 잡았습니다. 이것도 사람의 짐작입니다.

iso_engine = IsolationForest(contamination=0.14, random_state=SEED).fit(X_tr)
both = pd.DataFrame(
    {
        "이상탐지": np.where(iso_engine.predict(X_te) == -1, 1, 0),
        "고장분류": (proba >= THRESH).astype(int),
        "실제임박": y_te.to_numpy(),
    },
    index=X_te.index,
)
# to_numpy() = 줄 번호표를 떼고 값만 꺼냅니다. 같은 index 를 주었으니 그냥 넣어도 맞지만,
#   index 가 다른 표를 섞을 때 생기는 엇갈림([함정 3])을 미리 피하는 습관입니다.


def combine(row):
    """이상탐지 · 고장분류 두 결과(0/1)를 받아 정비 등급 이름을 돌려줍니다."""
    if row["이상탐지"] == 1 and row["고장분류"] == 1:
        return "1 최우선 점검"
    if row["고장분류"] == 1:
        return "2 점검(분류 근거)"
    if row["이상탐지"] == 1:
        return "3 관찰 대상"
    return "4 정상 운영"


both["정비판단"] = both.apply(combine, axis=1)
# apply(함수, axis=1) = 줄마다 함수를 부릅니다. 함수는 그 줄(row)을 받아 값 하나를 돌려줍니다.
#   if 를 위에서부터 보고 처음 맞는 곳에서 return 하므로 순서가 곧 우선순위입니다.
print("=" * 60)
print("[14] 평가용", len(both), "줄에 두 모델을 함께")
print(pd.crosstab(both["이상탐지"], both["고장분류"], margins=True, margins_name="합").to_string())
print()
summary14 = both.groupby("정비판단").agg(줄수=("실제임박", "size"), 실제임박=("실제임박", "sum"))
summary14["임박비율%"] = (summary14["실제임박"] / summary14["줄수"] * 100).round(1)
# agg(새이름=(열, 함수)) = 묶음마다 열 하나에 함수를 적용해 새 이름의 칸으로 (06 파일)
#   "size" 는 줄 수, "sum" 은 합. 실제임박이 0/1 이라 합이 곧 임박 줄 수입니다.
print(summary14.to_string())
print()
print("    실제 임박", int(both["실제임박"].sum()), "줄 중 '정상 운영' 으로 빠진 줄:",
      int(both.loc[both["정비판단"] == "4 정상 운영", "실제임박"].sum()), "줄")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 등급이 올라갈수록 실제 임박 비율이 높아지나    |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [14] 평가용 335 줄에 두 모델을 함께
# |   고장분류    0   1    합
# |   이상탐지
# |   0     253  45  298
# |   1      21  16   37
# |   합     274  61  335
# |
# |                 줄수  실제임박  임박비율%
# |   정비판단
# |   1 최우선 점검      16    14   87.5
# |   2 점검(분류 근거)   45    26   57.8
# |   3 관찰 대상       21     0    0.0
# |   4 정상 운영      253     7    2.8
# |
# |       실제 임박 47 줄 중 '정상 운영' 으로 빠진 줄: 7 줄
# |
# | [읽는 법] 아래 표의 '임박비율%' 를 위에서 아래로 읽으세요
# |   최우선 점검 87.5%(16줄 중 14) > 점검(분류 근거) 57.8%(45줄 중 26) > 정상 운영 2.8% > 관찰 대상 0.0%.
# |   두 모델이 같이 경고한 줄이 가장 위험했습니다. 근거가 둘이면 판단이 탄탄해집니다.
# |   교재 표에 없던 '정상·임박' 줄(점검, 분류 근거)에 실제 임박이 26줄 있습니다. 실제 임박 47줄의 절반이
# |     넘습니다. "이상탐지가 조용하니 넘어가자" 했다면 26줄을 놓쳤습니다. 한쪽만 경고해도 무시하지 않습니다.
# |   관찰 대상 21줄에는 실제 임박이 하나도 없습니다. 이상탐지만 경고한 엔진은 '평소와 다르지만 아직
# |     고장 쪽은 아닌' 엔진일 수 있습니다. 그래서 '점검' 이 아니라 '관찰' 입니다.
# |   그래도 정상 운영 253줄에 실제 임박 7줄이 남았습니다. 두 모델을 다 써도 놓침은 0 이 되지 않습니다.
# |     [13]번 임계값 0.3 의 놓침 7줄이 이 7줄입니다.
# |


# =====================================================================
# 함정 3 - 다른 설비의 표를 옆으로 붙여도 에러가 안 난다
# =====================================================================
# 할 일: 교재의 '두 모델 결과 종합' 을 소리 표(220대)와 엔진 표(1116줄)를 옆으로 붙여서 하려고 하면
#   무슨 일이 생기는지 봅니다. 두 표는 서로 다른 설비입니다. M001 과 엔진 1 은 아무 관계가 없습니다.
#   pd.concat(axis=1) 은 '줄 번호' 가 같은 줄끼리 붙입니다. 줄 번호 0 끼리, 1 끼리 ... 붙고,
#   한쪽에만 있는 줄 번호에는 NaN 이 채워집니다. 에러는 나지 않습니다.

wrong = pd.concat([mimii[["설비", "anomaly"]], cmapss[["unit_nr", "time_cycles", "failure_soon"]]], axis=1)
print("=" * 60)
print("[함정 3] 소리 표와 엔진 표를 옆으로 붙이면")
print("    붙인 표:", wrong.shape, " 빈 칸:", int(wrong.isna().sum().sum()), "개")
print(wrong.iloc[[0, 1, 219, 220]].to_string())
print("    설비 열이 비어 있는 줄:", int(wrong["설비"].isna().sum()), "줄")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- M001 옆에 엔진 1 이 붙었습니다                 |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [함정 3] 소리 표와 엔진 표를 옆으로 붙이면
# |       붙인 표: (1116, 5)  빈 칸: 1792 개
# |          설비  anomaly  unit_nr  time_cycles  failure_soon
# |   0    M001      0.0        1            1             0
# |   1    M002      0.0        1            2             0
# |   219  M220      0.0        2           28             0
# |   220   NaN      NaN        2           29             0
# |       설비 열이 비어 있는 줄: 896 줄
# |
# | [읽는 법] 에러 없이 1116줄짜리 엉터리 표가 생겼습니다
# |   (1116, 5) 에 빈 칸 1792개. 소리 표는 220줄뿐이라 줄 번호 220~1115 의 896줄은 설비 칸이 비었습니다.
# |     896줄 x 2열(설비 · anomaly) = 1792 입니다.
# |   0번 줄에 M001 과 엔진 1 의 1 cycle 이 나란히 붙었습니다. 같은 줄 번호(0)를 가졌을 뿐,
# |     아무 관계가 없는 짝입니다.
# |   anomaly 가 0.0 처럼 소수로 바뀐 것도 보세요. NaN 이 섞이면 정수 열이 실수 열이 됩니다(07 파일).
# |   교재의 '두 모델 결과 종합' 표는 '같은 설비' 에 두 결과가 있을 때 쓰는 규칙입니다.
# |     같은 설비에 두 모델을 돌린 것이 [14]번입니다. 설비가 다르면 [15]번처럼 모델별 요약표로
# |     나란히 놓기만 하고 줄끼리 붙이지 않습니다.
# |


# =====================================================================
# 15. 두 모델 비교표 남기기 - 모델 · 데이터 · 결과 · 시사점   (교재 실습 B-5)
# =====================================================================
# 할 일: 이상탐지와 고장 분류의 핵심 숫자를 네 칸짜리 표로 모으고 CSV 로 저장합니다.
#   숫자는 손으로 적지 않고 앞에서 계산한 변수에서 가져옵니다. 데이터가 바뀌면 표도 따라 바뀝니다.
#   마지막에 두 모델의 근거를 모두 인용한 4요소 종합 판단 문장을 씁니다.

compare = pd.DataFrame(
    {
        "모델": ["IsolationForest (이상탐지)", "RandomForest (고장 분류)"],
        "데이터": [f"소리 특징 {len(mimii)}대", f"엔진 평가용 {len(y_te)}줄"],
        "결과": [
            f"이상 {int(mimii['anomaly'].sum())}대, 놓침 {miss}대, 거짓 경보 {false_alarm}대",
            f"재현율 {rec:.3f}, 정밀도 {prec:.3f}, F1 {f1:.3f}, 놓침 {int(fn)}줄",
        ],
        "시사점": [
            "정답 없이도 이상 설비 후보를 좁힐 수 있다",
            f"임계값 {THRESH} 로 낮추면 놓침이 {int(((p_line == 0) & (y_te == 1)).sum())}줄로 준다",
        ],
    }
)
compare.to_csv(os.path.join(OUT, "모델비교표.csv"), index=False, encoding="utf-8-sig")
print("=" * 60)
print("[15] 두 모델 비교표")
for _, r in compare.iterrows():
    # iterrows() = 줄을 하나씩 (줄 번호, 줄) 로 꺼냅니다. 줄 번호는 안 써서 _ 로 받았습니다
    print("    " + r["모델"])
    print("      데이터:", r["데이터"], "/ 결과:", r["결과"])
    print("      시사점:", r["시사점"])
print("    저장:", OUT_SHOW + "/모델비교표.csv", compare.shape)
print()
top_engine_rows = both[both["정비판단"] == "1 최우선 점검"]
print("    종합 판단 문장")
show(judgment(
    f"평가용 엔진 줄 중 '최우선 점검' {len(top_engine_rows)}줄",
    f"이상탐지와 고장 분류가 둘 다 경고, 이 등급의 실제 임박 비율 {summary14.loc['1 최우선 점검', '임박비율%']}%",
    "고장 위험 높음",
    "해당 엔진을 이번 정비 주기의 1순위로 점검",
), 4)

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 숫자가 아니라 변수에서 표를 만들었습니다       |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [15] 두 모델 비교표
# |       IsolationForest (이상탐지)
# |         데이터: 소리 특징 220대 / 결과: 이상 40대, 놓침 13대, 거짓 경보 13대
# |         시사점: 정답 없이도 이상 설비 후보를 좁힐 수 있다
# |       RandomForest (고장 분류)
# |         데이터: 엔진 평가용 335줄 / 결과: 재현율 0.681, 정밀도 0.762, F1 0.719, 놓침 15줄
# |         시사점: 임계값 0.3 로 낮추면 놓침이 7줄로 준다
# |       저장: outputs/22_정비판단/모델비교표.csv (2, 4)
# |
# |       종합 판단 문장
# |       [대상] 평가용 엔진 줄 중 '최우선 점검' 16줄
# |       [근거] 이상탐지와 고장 분류가 둘 다 경고, 이 등급의 실제 임박 비율 87.5%
# |       [판단] 고장 위험 높음
# |       [조치] 해당 엔진을 이번 정비 주기의 1순위로 점검
# |
# | [읽는 법] 표의 두 모델은 따로 읽습니다 - 데이터가 다릅니다
# |   이상탐지는 소리 220대, 분류는 엔진 평가용 335줄의 결과입니다. [함정 3]처럼 줄끼리 섞지 않고
# |     모델별로 나란히 놓았습니다. 교재의 네 칸(모델 · 데이터 · 결과 · 시사점)입니다.
# |   결과 칸의 숫자(40 · 13 · 0.681 · 15 ...)는 하나도 손으로 적지 않았습니다. f-string 으로 변수를
# |     넣었습니다. [4]번 CONTAM 을 바꾸면 이 표도 저절로 바뀝니다. 손으로 옮겨 적으면 이때 어긋납니다.
# |   종합 판단 문장의 근거에는 두 모델이 모두 들어갔습니다. 교재가 말한 '근거가 두 배로 탄탄' 입니다.
# |   교재 분석가 A 의 "F1 0.88, 이상 40건" 은 이 표의 결과 칸만 읽은 보고입니다.
# |     분석가 B 는 마지막 문장까지 갑니다.
# |


# =====================================================================
#  2부 - RUL 예측과 통합 분석 (교재 29-2)
# =====================================================================
#  1부의 고장 분류는 '곧 고장 나나' 에 예/아니오로 답했습니다.
#  그런데 3 cycle 남은 엔진과 29 cycle 남은 엔진은 둘 다 1(임박)이지만 급한 정도가 전혀 다릅니다.
#    3 cycle -> 당장 세워야 합니다     29 cycle -> 부품을 주문할 여유가 있습니다
#  2부는 '언제' 에 숫자로 답하는 RUL 회귀를 배우고, 1부와 2부를 엮어 정비 리포트 한 장을 만듭니다.
# =====================================================================


# =====================================================================
# 16. 분류는 '곧', RUL 은 '언제' - 같은 1 안에 3 과 29 가 섞여 있다
# =====================================================================
# 할 일: RUL 이 cycle 마다 1씩 줄어드는 모양을 확인하고, 1부 분류 모델이 1(임박)이라 답한
#   평가용 줄 중 실제 RUL 이 가장 작은 줄과 가장 큰 줄을 꺼내 봅니다.
#
# 용어: 회귀(regression) = 정답이 연속된 숫자인 문제. 80, 25.3 처럼 '얼마' 를 맞힙니다.
#       분류(classification) = 정답이 정해진 갈래 중 하나인 문제. 0 아니면 1.
#       객관식(분류)과 숫자 주관식(회귀)의 차이입니다. 입력 센서는 같고 정답 열만 다릅니다.

print("=" * 60)
print("[16] RUL 은 cycle 이 갈수록 0 을 향해 줄어든다")
eng3 = cmapss[cmapss["unit_nr"] == 3]  # 179 cycle 에서 끝난 엔진
print("    엔진 3 (마지막 cycle", int(eng3["time_cycles"].max()), ")")
print(eng3[eng3["time_cycles"].isin([1, 50, 100, 149, 150, 179])][["time_cycles", "RUL", "failure_soon"]]
      .to_string(index=False))
# isin([...]) = 값이 목록 안에 있는 줄만 참 (05 파일)
print()
hit = X_te[(y_pred == 1) & (y_te == 1)].copy()  # 분류가 1 이라 했고 실제로도 임박인 줄
hit["RUL"] = cmapss.loc[hit.index, "RUL"]
# loc[hit.index, "RUL"] = cmapss 에서 hit 와 같은 줄 번호의 RUL 을 가져옵니다(줄 번호로 맞춰 붙이기)
print("    분류가 임박(1)이라 맞힌", len(hit), "줄의 실제 RUL")
print("      가장 작은 RUL:", int(hit["RUL"].min()), " 가장 큰 RUL:", int(hit["RUL"].max()),
      " 평균:", round(float(hit["RUL"].mean()), 1))
print("      분류 답은 전부 1 입니다. '언제' 는 분류 답에 없습니다")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 같은 1 인데 남은 cycle 이 0 부터 30 까지       |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [16] RUL 은 cycle 이 갈수록 0 을 향해 줄어든다
# |       엔진 3 (마지막 cycle 179 )
# |    time_cycles  RUL  failure_soon
# |              1  178             0
# |             50  129             0
# |            100   79             0
# |            149   30             1
# |            150   29             1
# |            179    0             1
# |
# |       분류가 임박(1)이라 맞힌 32 줄의 실제 RUL
# |         가장 작은 RUL: 0  가장 큰 RUL: 30  평균: 16.6
# |         분류 답은 전부 1 입니다. '언제' 는 분류 답에 없습니다
# |
# | [읽는 법] 위 표 - 엔진 3 의 RUL 은 cycle 마다 1씩 줄어 179 에서 0 이 됩니다
# |   1 cycle 째 178, 50 째 129, 100 째 79. 언제나 RUL + time_cycles = 179 입니다.
# |   149 cycle 째(RUL 30)부터 failure_soon 이 1 입니다.
# |   교재 예(200 cycle 엔진: 50 -> 150, 100 -> 100, 200 -> 0)와 같은 뺄셈입니다.
# |
# | 아래 - 분류가 맞힌 임박 32줄의 실제 RUL 은 0 부터 30 까지입니다
# |   분류 답은 32줄 모두 똑같이 1 입니다. 그 안에 RUL 0(지금 멈출 엔진)과 RUL 30 이 섞여 있습니다.
# |   정비팀이 32대를 한꺼번에 세울 수는 없습니다. 어느 엔진부터 할지는 분류 답으로 못 정합니다.
# |     회귀는 이것을 숫자로 줍니다. 교재 예에서 분류로는 둘 다 1 이던 B · C 가 회귀로는
# |     28.5 · 12.8 이라 C 가 훨씬 급합니다.
# |


# =====================================================================
# 17. MAE · MSE · RMSE 를 손으로 - 회귀는 '빗나간 거리' 로 채점한다
# =====================================================================
# 할 일: 교재 예시(실제 80·50·100, 예측 78·60·95)로 MAE 를 손으로 계산하고,
#   sklearn 함수와 같은지 확인합니다. 그다음 MAE 는 같은데 오차 하나가 큰 예측을 만들어
#   RMSE 가 어떻게 달라지는지 봅니다.
#
#   분류 채점은 맞음/틀림을 셉니다(정밀도·재현율). 회귀에는 정밀도·재현율이 없습니다.
#   정답 80 에 78 이면 거의 맞은 것, 30 이면 한참 빗나간 것. 그 '거리' 를 잽니다.
#
# 용어: MAE(평균 절대 오차) = |실제 - 예측| 의 평균. 단위가 cycle 그대로라 바로 와닿습니다.
#       "MAE 13" = 평균 13 cycle 빗나간다.
# 용어: MSE(평균 제곱 오차) = (실제 - 예측)^2 의 평균. 제곱해서 큰 오차를 더 무겁게 봅니다.
#       단위가 cycle^2 이라 읽기 어렵습니다.
# 용어: RMSE = MSE 의 제곱근. 큰 오차를 무겁게 보면서 단위는 다시 cycle 입니다.

actual = np.array([80, 50, 100])
guess = np.array([78, 60, 95])
diff = actual - guess
print("=" * 60)
print("[17] 손으로 계산")
print("    실제:", actual.tolist(), " 예측:", guess.tolist())
print("    차이(실제-예측):", diff.tolist(), " 절대값:", np.abs(diff).tolist(), " 제곱:", (diff**2).tolist())
print("    MAE  = (2 + 10 + 5) / 3 =", round(float(np.abs(diff).mean()), 4),
      " / sklearn:", round(mean_absolute_error(actual, guess), 4))
print("    MSE  = (4 + 100 + 25) / 3 =", round(float((diff**2).mean()), 4),
      " / sklearn:", round(mean_squared_error(actual, guess), 4))
print("    RMSE = MSE 의 제곱근 =", round(float(np.sqrt((diff**2).mean())), 4),
      " / sklearn:", round(root_mean_squared_error(actual, guess), 4))
print()
guess2 = np.array([80, 50, 83])  # 둘은 딱 맞히고 하나만 17 빗나간 예측
print("    예측 B:", guess2.tolist(), " 차이:", (actual - guess2).tolist())
print("    MAE  - A:", round(mean_absolute_error(actual, guess), 4), " B:", round(mean_absolute_error(actual, guess2), 4))
print("    RMSE - A:", round(root_mean_squared_error(actual, guess), 4), " B:", round(root_mean_squared_error(actual, guess2), 4))
# root_mean_squared_error 는 scikit-learn 1.4 부터 있습니다. 옛 교재의
#   mean_squared_error(..., squared=False) 는 지금 버전에서 없어졌습니다(TypeError).

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- MAE 는 같아도 RMSE 는 다릅니다                 |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [17] 손으로 계산
# |       실제: [80, 50, 100]  예측: [78, 60, 95]
# |       차이(실제-예측): [2, -10, 5]  절대값: [2, 10, 5]  제곱: [4, 100, 25]
# |       MAE  = (2 + 10 + 5) / 3 = 5.6667  / sklearn: 5.6667
# |       MSE  = (4 + 100 + 25) / 3 = 43.0  / sklearn: 43.0
# |       RMSE = MSE 의 제곱근 = 6.5574  / sklearn: 6.5574
# |
# |       예측 B: [80, 50, 83]  차이: [0, 0, 17]
# |       MAE  - A: 5.6667  B: 5.6667
# |       RMSE - A: 6.5574  B: 9.815
# |
# | [읽는 법] 위 다섯 줄 - 손 계산과 sklearn 이 같습니다
# |   차이 2 · -10 · 5 에서 부호를 떼면 2 · 10 · 5, 평균 5.6667. 평균 5.67 cycle 빗나갔다는 뜻입니다.
# |   MSE 43.0 은 단위가 cycle 의 제곱이라 그대로는 못 읽습니다. 제곱근을 씌운 RMSE 6.5574 가
# |     다시 cycle 단위입니다.
# |   주의: 차이를 그냥 평균하면 (2 - 10 + 5) / 3 = -1 입니다. 플러스와 마이너스가 서로 지워져서
# |     '거의 안 틀렸다' 처럼 보입니다. 그래서 절대값(MAE)이나 제곱(MSE)으로 부호를 뗍니다.
# |
# | 아래 세 줄 - MAE 는 같고 RMSE 는 다릅니다
# |   예측 B 는 둘은 딱 맞히고 하나만 17 빗나갔습니다. MAE 는 A·B 모두 5.6667 로 같습니다.
# |   RMSE 는 A 6.5574, B 9.815. 제곱하면 17 은 289 가 되어 혼자 크게 커집니다.
# |   가끔 크게 빗나가는 것이 위험한 일(정비)이면 MAE 와 RMSE 를 같이 봅니다.
# |     RMSE 가 MAE 보다 많이 크면 '큰 오차가 섞여 있다' 는 신호입니다.
# |


# =====================================================================
# 18. r2_score 는 무엇과 비교한 점수인가 - 기준은 '평균 찍기'
# =====================================================================
# 할 일: 완벽한 예측, 평균만 찍는 예측, 평균보다 못한 예측 세 가지의 r2 를 구해 봅니다.
#
# 용어: r2(결정계수) = 1 - (모델의 제곱 오차 합) / (평균만 찍었을 때의 제곱 오차 합)
#       1.0 이면 완벽, 0 이면 평균 찍기와 같고, 음수면 평균 찍기보다도 못합니다.
#       '0~1 점수' 라고 흔히 말하지만 음수도 나옵니다.
# 주의: r2 가 0.9 라도 설비 하나하나는 크게 빗나갈 수 있습니다. 반드시 MAE·RMSE 와 같이 봅니다.

print("=" * 60)
print("[18] r2_score 세 가지")
print("    완벽 예측   :", r2_score(actual, actual))
print("    평균만 찍기 :", r2_score(actual, np.full(3, actual.mean())),
      " (평균 =", round(float(actual.mean()), 4), ")")
# np.full(3, 값) = 같은 값 3개짜리 배열
print("    예측 A      :", round(r2_score(actual, guess), 4))
print("    거꾸로 예측 :", round(r2_score(actual, np.array([100, 80, 50])), 4))
sse = ((actual - guess) ** 2).sum()
sst = ((actual - actual.mean()) ** 2).sum()
print("    손으로 - 1 -", int(sse), "/", round(float(sst), 4), "=", round(float(1 - sse / sst), 4))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- r2 도 음수가 나옵니다                          |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [18] r2_score 세 가지
# |       완벽 예측   : 1.0
# |       평균만 찍기 : 0.0  (평균 = 76.6667 )
# |       예측 A      : 0.8982
# |       거꾸로 예측 : -2.0
# |       손으로 - 1 - 129 / 1266.6667 = 0.8982
# |
# | [읽는 법] 기준은 '평균 찍기' 입니다
# |   완벽하면 1.0, 평균(76.6667)만 찍으면 0.0, 순서를 거꾸로 맞히면 -2.0. r2 도 음수가 나옵니다.
# |   예측 A 는 0.8982. 손 계산 1 - 129 / 1266.6667 과 같습니다.
# |     129 는 A 의 제곱 오차 합(4 + 100 + 25), 1266.6667 은 평균만 찍었을 때의 제곱 오차 합입니다.
# |   교재의 "변화의 90% 를 설명" 이 이 뜻입니다. 평균 찍기보다 제곱 오차를 약 90% 줄였다.
# |   주의: 예측 A 도 두 번째 설비는 10 cycle 빗나갔습니다. r2 0.9 가 '설비마다 거의 맞는다' 는
# |     뜻은 아닙니다.
# |


# =====================================================================
# 19. 선형회귀로 RUL 예측 - 분류와 거의 같고 y 만 다르다   (교재 실습 C-1)
# =====================================================================
# 할 일: 센서 6개를 X, RUL 을 y 로 두고 학습/평가로 나눠 LinearRegression 을 학습합니다.
#   회귀는 정답이 0/1 이 아니라서 stratify 를 쓰지 않습니다.
#
# 비유: 키와 몸무게를 점으로 찍으면 오른쪽 위로 올라가는 흐름이 보입니다. 그 점들 사이를
#       가장 잘 지나는 직선 하나를 그으면, 키만 알아도 몸무게를 어림할 수 있습니다.
#       우리는 센서 6개로 RUL 을 어림합니다. 엔진이 닳으면서 센서가 한 방향으로 움직이는
#       추세(14 파일)가 직선을 그을 근거입니다.
#       비유와 다른 점: 엔진 열화는 끝 무렵에 급하게 꺾이는 곡선이라 직선이 완벽히 맞지는 않습니다.
#
# 용어: LinearRegression = 예측 = 절편 + 계수1 x s_2 + 계수2 x s_3 + ... + 계수6 x s_15
#       fit 이 계수 6개와 절편 하나를 찾습니다. coef_ 에 계수, intercept_ 에 절편이 들어갑니다.

y_rul = cmapss["RUL"]
Xr_tr, Xr_te, yr_tr, yr_te = train_test_split(X, y_rul, test_size=0.3, random_state=SEED)
lr = LinearRegression()
lr.fit(Xr_tr, yr_tr)
rul_pred = lr.predict(Xr_te)

print("=" * 60)
print("[19] LinearRegression (y = RUL)")
print("    학습:", Xr_tr.shape, " 평가:", Xr_te.shape)
print("    예측 앞 5개:", [round(float(v), 1) for v in rul_pred[:5]])
print("    실제 앞 5개:", yr_te.head(5).tolist())
print("    예측의 범위:", round(float(rul_pred.min()), 1), "~", round(float(rul_pred.max()), 1),
      " / 실제의 범위:", int(yr_te.min()), "~", int(yr_te.max()))
print("    음수로 나온 예측:", int((rul_pred < 0).sum()), "개")
print()
print("    계수 (센서 값이 1 오르면 예측 RUL 이 얼마나 바뀌나)")
print(pd.Series(lr.coef_, index=SENSORS).round(3).to_string())
print("    절편:", round(float(lr.intercept_), 1))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 예측이 소수 섞인 숫자로 나오면 성공            |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [19] LinearRegression (y = RUL)
# |       학습: (781, 6)  평가: (335, 6)
# |       예측 앞 5개: [90.9, 119.0, 213.5, 213.3, 36.1]
# |       실제 앞 5개: [122, 90, 171, 253, 40]
# |       예측의 범위: -8.3 ~ 243.6  / 실제의 범위: 0 ~ 286
# |       음수로 나온 예측: 6 개
# |
# |       계수 (센서 값이 1 오르면 예측 RUL 이 얼마나 바뀌나)
# |   s_2     -13.875
# |   s_3      -0.833
# |   s_4      -0.814
# |   s_7      12.468
# |   s_11    -34.723
# |   s_15   -193.052
# |       절편: 7937.8
# |
# | [읽는 법] 예측이 90.9 · 119.0 처럼 소수가 섞인 숫자로 나왔습니다 - 회귀입니다
# |   분류의 predict 는 0/1 을 줬지만 회귀의 predict 는 연속된 숫자를 줍니다. 코드 모양은 같고 y 만 RUL 입니다.
# |   앞 다섯 줄을 보면 실제 122 를 90.9 로, 253 을 213.3 으로 봤습니다. 많이 빗나간 줄도 있습니다.
# |     채점은 [20]번에서 합니다.
# |   예측 범위는 -8.3 ~ 243.6 이고 음수가 6개 나왔습니다. 직선은 0 에서 멈출 줄 모릅니다.
# |     [22]번에서 0 으로 바꿉니다.
# |   실제 최대 286 까지는 예측이 올라가지 못합니다. 아주 새 엔진은 센서가 거의 변하지 않아서
# |     150 cycle 남은 엔진과 280 cycle 남은 엔진을 잘 구별하지 못합니다.
# |
# | 계수 - 크기로 중요도를 비교하지 마세요
# |   s_15 의 계수 -193.052 가 가장 커 보이지만, s_15 는 8 근처에서 조금씩 움직이는 센서라 1 씩
# |     오르는 일이 없습니다. s_4 는 1400 근처라 계수가 -0.814 로 작아도 값이 수십씩 움직입니다.
# |   계수는 단위가 다른 센서끼리 비교할 수 없습니다. 비교하려면 [21]번처럼 잣대를 맞춘 뒤 봅니다.
# |   절편 7937.8 도 '센서가 모두 0 일 때' 라는 있을 수 없는 자리의 값이라 뜻을 읽지 않습니다.
# |
# | 직접 해 볼 것
# |   위 train_test_split 의 test_size=0.3 을 0.2 로 바꾸고 [20]번까지 돌려 보세요.
# |     학습 줄 수와 MAE 가 어떻게 바뀌나요? 0.5 로도 해 보세요.
# |   주의: 실험이 끝나면 test_size=0.3 으로 되돌리세요. [20]~[27]번이 전부 이 모델을 씁니다.
# |


# =====================================================================
# 20. 예측 RUL 채점과 그림 - 평균 몇 cycle 빗나갔나   (교재 실습 C-2)
# =====================================================================
# 할 일: 평가용 데이터로 MAE · RMSE · r2 를 구하고, 실제와 예측을 나란히 놓고,
#   예측이 실제보다 큰 줄(과대예측)과 작은 줄(과소예측)을 셉니다. 그리고 실제 x 예측 그림을 그립니다.
#
# 용어: 과대예측 = 실제보다 길게 봄. 실제 20 인데 35 로 예측 -> "아직 35 남았네" 하고 정비를 미룸 -> 위험
# 용어: 과소예측 = 실제보다 짧게 봄. 실제 35 인데 20 으로 예측 -> 일찍 정비 -> 돈은 더 들지만 안전
#   같은 15 cycle 오차라도 방향에 따라 위험이 완전히 다릅니다. MAE 는 방향을 지웁니다(절대값).

mae = mean_absolute_error(yr_te, rul_pred)
rmse = root_mean_squared_error(yr_te, rul_pred)
r2 = r2_score(yr_te, rul_pred)
side = pd.DataFrame({"실제RUL": yr_te, "예측RUL": rul_pred.round(1)})
side["오차"] = (side["예측RUL"] - side["실제RUL"]).round(1)  # + 면 과대예측, - 면 과소예측

print("=" * 60)
print("[20] RUL 회귀 채점 (평가용", len(yr_te), "줄)")
print("    MAE :", round(mae, 2), "cycle")
print("    RMSE:", round(rmse, 2), "cycle  (MAE 보다 큰가?", rmse > mae, ")")
print("    r2  :", round(r2, 3))
print()
print("    실제와 예측 나란히 (앞 6줄)")
print(side.head(6).to_string())
print()
over = int((rul_pred > yr_te).sum())
under = int((rul_pred < yr_te).sum())
print("    과대예측(예측 > 실제):", over, "줄 / 과소예측(예측 < 실제):", under, "줄")
print("    과대예측 평균 크기:", round(float(side.loc[side["오차"] > 0, "오차"].mean()), 1), "cycle")

fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(yr_te, rul_pred, s=12, alpha=0.5, color="tab:blue")
lim = [min(0, float(rul_pred.min())) - 5, 300]
ax.plot(lim, lim, color="black", linewidth=1, label="실제 = 예측")
ax.axhline(30, color="tab:red", linestyle="--", linewidth=1, label="RUL 30")
ax.axvline(30, color="tab:red", linestyle="--", linewidth=1)
ax.set_xlim(lim)
ax.set_ylim(lim)
ax.set_xlabel("실제 RUL (cycle)")
ax.set_ylabel("예측 RUL (cycle)")
ax.set_title(f"선형회귀 RUL 예측 - MAE {mae:.1f}")
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "RUL_실제_예측.png"), dpi=100)
print("    저장:", OUT_SHOW + "/RUL_실제_예측.png")
plt.show()
plt.close(fig)

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- RMSE 가 MAE 보다 큽니다                        |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [20] RUL 회귀 채점 (평가용 335 줄)
# |       MAE : 24.16 cycle
# |       RMSE: 28.37 cycle  (MAE 보다 큰가? True )
# |       r2  : 0.828
# |
# |       실제와 예측 나란히 (앞 6줄)
# |         실제RUL  예측RUL    오차
# |   993     122   90.9 -31.1
# |   101      90  119.0  29.0
# |   486     171  213.5  42.5
# |   862     253  213.3 -39.7
# |   1075     40   36.1  -3.9
# |   792      54   70.7  16.7
# |
# |       과대예측(예측 > 실제): 177 줄 / 과소예측(예측 < 실제): 158 줄
# |       과대예측 평균 크기: 23.2 cycle
# |       저장: outputs/22_정비판단/RUL_실제_예측.png
# |
# | [그림] 창이 하나 뜹니다
# |   정사각형 그림에 파란 점 335개. 가로는 실제 RUL, 세로는 예측 RUL 이고 둘 다 0 근처부터 300 까지입니다.
# |   검은 대각선(실제 = 예측) 위의 점은 과대예측, 아래의 점은 과소예측입니다.
# |   점들은 대각선을 따라 올라가지만 폭이 넓습니다. 왼쪽 아래(실제 0~100)는 대각선보다 위에
# |     많고, 오른쪽 위(실제 200 넘게)는 대각선보다 아래에 많습니다.
# |   빨간 점선이 30 자리에 가로·세로로 있습니다. 왼쪽 위 칸(실제 30 이하인데 예측은 30 넘게)에도
# |     점이 여럿 있습니다. 제목은 "선형회귀 RUL 예측 - MAE 24.2", 범례는 왼쪽 위입니다.
# |
# | [읽는 법] MAE 24.16 - 평균 24 cycle 빗나갑니다
# |   교재(MAE 약 12.87 · RMSE 약 16.73 · r2 약 0.909)보다 오차가 큽니다. 엔진이 5대뿐인 작은
# |     샘플이고 데이터가 다르기 때문입니다. 읽는 방법은 같습니다.
# |   RMSE 28.37 > MAE 24.16. 큰 오차가 섞여 있다는 신호입니다([17]번).
# |   r2 0.828. 평균 찍기보다는 훨씬 낫지만 엔진 하나하나는 30~40 cycle 씩 빗나가기도 합니다
# |     (앞 6줄의 -31.1 · 42.5 · -39.7).
# |
# | 과대예측 177줄, 과소예측 158줄
# |   절반 넘게(177/335) 실제보다 길게 봤습니다. 길게 본 줄들은 평균 23.2 cycle 늦게 본 것입니다.
# |   이 두 숫자로는 '어디서' 늦게 보는지 모릅니다. 수명이 많이 남은 엔진을 늦게 보는 것은 덜 위험하고,
# |     수명이 짧은 엔진을 늦게 보는 것이 위험합니다. 그림의 왼쪽 아래가 대각선 위로 떠 있었습니다.
# |     바로 아래 [함정 4]에서 구간별로 나눠 셉니다.
# |


# =====================================================================
# 함정 4 - 과대예측은 MAE 에 숨는다 - 진짜 급한 엔진에서 따로 센다
# =====================================================================
# 할 일: 실제 RUL 을 구간으로 나눠 구간마다 평균 오차(부호 있는)와 MAE 를 구합니다.
#   그리고 실제로는 30 이하(당장 정비)인데 예측이 30 을 넘은 줄, 곧 '급한데 안 급하다고 본' 줄을 셉니다.
#   전체 MAE 한 숫자로는 이 줄들이 보이지 않습니다.

side["실제구간"] = pd.cut(side["실제RUL"], bins=[-1, 30, 60, 120, 400], labels=["0~30", "31~60", "61~120", "121~"])
# pd.cut(값, bins=경계, labels=이름) = 값을 구간으로 나눕니다(06 파일). 경계 -1 은 0 을 첫 구간에 넣으려고
by_band = side.groupby("실제구간", observed=True).agg(
    줄수=("오차", "size"), 평균오차=("오차", "mean"), MAE=("오차", lambda e: e.abs().mean())
)
# observed=True = 실제로 있는 구간만 보여 달라(빈 구간 줄을 만들지 말라). pandas 3 에서 권장하는 쓰기입니다
# lambda e: e.abs().mean() = 이름 없는 짧은 함수. 구간마다 오차 묶음(e)을 받아 절대값 평균을 냅니다
print("=" * 60)
print("[함정 4] 실제 RUL 구간별 오차 (평균오차 + 면 과대예측 쪽)")
print(by_band.round(1).to_string())
print()
urgent = side[side["실제RUL"] <= 30]
late = urgent[urgent["예측RUL"] > 30]
print("    실제 RUL 30 이하:", len(urgent), "줄 중 예측이 30 을 넘은 줄:", len(late), "줄")
print("    그 줄들의 예측 - 실제 평균:", round(float(late["오차"].mean()), 1), "cycle")
print("    가장 늦게 본 줄: 실제", int(late.loc[late["오차"].idxmax(), "실제RUL"]), "-> 예측",
      float(late.loc[late["오차"].idxmax(), "예측RUL"]))

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 급한 구간일수록 늦게 봅니다                    |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [함정 4] 실제 RUL 구간별 오차 (평균오차 + 면 과대예측 쪽)
# |            줄수  평균오차   MAE
# |   실제구간
# |   0~30     36   5.1  11.5
# |   31~60    51   4.4  12.8
# |   61~120   88   8.9  19.8
# |   121~    160  -7.3  33.0
# |
# |       실제 RUL 30 이하: 36 줄 중 예측이 30 을 넘은 줄: 12 줄
# |       그 줄들의 예측 - 실제 평균: 19.1 cycle
# |       가장 늦게 본 줄: 실제 23 -> 예측 57.8
# |
# | [읽는 법] 평균오차 칸의 부호를 보세요
# |   0~30 구간 +5.1, 31~60 +4.4, 61~120 +8.9 -> 수명이 짧은 엔진들을 평균적으로 길게 봅니다(과대예측).
# |   121~ 구간 -7.3 -> 새 엔진은 짧게 봅니다(과소예측). 직선 하나로 곡선을 따라가다 생기는 버릇입니다.
# |   전체 과대·과소가 177 대 158 로 비슷해 보여도, 위험한 쪽(짧은 구간)에서는 과대예측 쪽으로 기웁니다.
# |   MAE 는 0~30 구간이 11.5 로 가장 작습니다. "급한 엔진은 잘 맞힌다" 처럼 보이지만, 30 을 기준으로
# |     등급을 매기는 정비에서는 '30 을 넘겨 봤나' 가 중요합니다.
# |   실제 30 이하 36줄 중 12줄(3분의 1)을 30 넘게 봤습니다. 평균 19.1 cycle 늦게, 가장 심하게는
# |     실제 23 을 57.8 로 봤습니다. "아직 57 남았네" 하고 정비를 미루면 그 사이에 고장 납니다.
# |   이 12줄은 전체 MAE 24.16 안에 섞여 보이지 않습니다. 그래서 MAE 옆에 '급한 구간에서 늦게 본 수'
# |     를 같이 적습니다(실습 ③ 리포트).
# |


# =====================================================================
# 21. 스케일링 - fit 은 학습 데이터에만, 평가 데이터는 transform 만
# =====================================================================
# 할 일: StandardScaler 로 센서 값을 같은 잣대(평균 0, 표준편차 1)로 바꾼 뒤 선형회귀를 다시 학습해
#   MAE 를 비교합니다. 그리고 평가 데이터에 fit 까지 해 버린 잘못된 경우도 봅니다.
#
#   센서마다 값의 크기가 다릅니다. s_4 는 1400 근처, s_15 는 8 근처입니다(18 파일의 표준화).
#   선형회귀는 스케일링을 해도 MAE 가 거의 같습니다(계수가 알아서 크기를 맞춥니다). 그래서 선택 사항입니다.
#   다만 더 복잡한 모델(거리를 재는 모델 등)에서는 꼭 필요하고, 그때 아래 순서를 지켜야 합니다.
# 주의: 평가 데이터로 fit 하면 '평가 데이터의 평균·표준편차' 를 미리 본 셈입니다. 시험 전에 시험지를
#   본 것과 같습니다. 현장에서는 새 데이터가 한 줄씩 들어와서 그 평균을 미리 알 수 없습니다.

scaler = StandardScaler()
Xs_tr = scaler.fit_transform(Xr_tr)  # 학습: 평균·표준편차를 구하고(fit) 바꾼다(transform)
Xs_te = scaler.transform(Xr_te)  # 평가: 학습 때 구한 평균·표준편차로 바꾸기만
lr_s = LinearRegression().fit(Xs_tr, yr_tr)
mae_s = mean_absolute_error(yr_te, lr_s.predict(Xs_te))

wrong_scaler = StandardScaler().fit(Xr_te)  # 잘못: 평가 데이터로 따로 fit
mae_wrong = mean_absolute_error(yr_te, lr_s.predict(wrong_scaler.transform(Xr_te)))

print("=" * 60)
print("[21] 스케일링")
print("    학습 X 의 열별 평균 (바꾸기 전):", {c: round(float(v), 2) for c, v in zip(SENSORS, scaler.mean_)})
print("    바꾼 뒤 학습 X 의 평균:", np.round(Xs_tr.mean(axis=0), 6).tolist())
print("    바꾼 뒤 학습 X 의 표준편차:", np.round(Xs_tr.std(axis=0), 6).tolist())
print()
print("    MAE - 스케일링 없이:", round(mae, 4), " / 바르게 스케일링:", round(mae_s, 4))
print("    MAE - 평가 데이터로 따로 fit 한 잘못된 경우:", round(mae_wrong, 4))
print("    계수 - 스케일링 후:", np.round(lr_s.coef_, 2).tolist())

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 바르게 하면 MAE 가 그대로입니다                |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [21] 스케일링
# |       학습 X 의 열별 평균 (바꾸기 전): {'s_2': 641.76, 's_3': 1591.29, 's_4': 1409.34, 's_7': 549.97, 's_11': 47.7, 's_15': 8.53}
# |       바꾼 뒤 학습 X 의 평균: [0.0, -0.0, 0.0, -0.0, -0.0, -0.0]
# |       바꾼 뒤 학습 X 의 표준편차: [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
# |
# |       MAE - 스케일링 없이: 24.1636  / 바르게 스케일링: 24.1636
# |       MAE - 평가 데이터로 따로 fit 한 잘못된 경우: 24.6649
# |       계수 - 스케일링 후: [-7.05, -3.9, -5.23, 30.16, -11.13, -15.35]
# |
# | [읽는 법] 바르게 스케일링하면 MAE 가 소수 넷째 자리까지 그대로입니다 - 24.1636
# |   바꾼 뒤 학습 X 는 평균이 전부 0, 표준편차가 전부 1 입니다(-0.0 은 아주 작은 음수가 반올림된 것).
# |   선형회귀는 계수가 센서 크기에 맞춰 바뀔 뿐 예측은 같습니다. 그래서 교재도 '선택 사항' 이라고 합니다.
# |   스케일링 후 계수는 같은 잣대라 크기를 비교할 수 있습니다. s_7 이 30.16 으로 가장 크고,
# |     [19]번에서 -193 으로 가장 커 보이던 s_15 는 -15.35 로 두 번째입니다.
# |   평가 데이터로 따로 fit 하면 MAE 가 24.6649 로 바뀝니다. 학습 때와 다른 잣대로 재서 예측이
# |     어긋났습니다. 평가 데이터가 바뀔 때마다 잣대도 바뀌니 결과를 다시 만들 수 없습니다.
# |   순서: 학습 데이터 fit_transform -> 평가 데이터 transform. 평가 데이터에 fit 이 붙으면 틀린 것입니다.
# |


# =====================================================================
# 22. 음수는 0 으로, 그리고 등급 정책 - RUL 숫자를 정비 행동으로   (교재 실습 C-3)
# =====================================================================
# 할 일: 음수 예측을 0 으로 바꾸고, 세 등급 정책으로 등급을 매깁니다. 그리고 예측 RUL 이 25 에
#   가장 가까운 줄을 골라 MAE 를 안전 여유로 넣은 판단 문장을 씁니다.
#
#   정책 (교재)   예측 RUL 30 이하 -> 즉시정비 (당장 점검)
#                 30 초과 ~ 60 이하 -> 계획정비 (다음 정비 일정에 넣기)
#                 60 초과          -> 정상운영 (그대로 운영)
#   기준선 30·60 은 정답이 아니라 정비팀이 함께 정하는 약속입니다. 높이면 안전하지만 비용이 들고,
#   낮추면 비용은 줄지만 위험이 커집니다. 기준선을 어디 두느냐가 곧 정비 전략입니다.
#
# 용어: clip(lower=0) = 0 보다 작은 값을 0 으로 올립니다(08 파일의 clip). 남은 수명은 음수가 없습니다.
CUTS = [30, 60]  # 직접 해 볼 것에서 바꿀 값
GRADES = ["즉시정비", "계획정비", "정상운영"]


def grade_rul(r):
    """예측 RUL 하나를 받아 등급 이름을 돌려줍니다. 기준선은 CUTS 를 씁니다."""
    if r <= CUTS[0]:
        return GRADES[0]
    if r <= CUTS[1]:
        return GRADES[1]
    return GRADES[2]


side["예측RUL0"] = side["예측RUL"].clip(lower=0)
side["등급"] = side["예측RUL0"].apply(grade_rul)
side["등급_cut"] = pd.cut(side["예측RUL0"], bins=[-np.inf, CUTS[0], CUTS[1], np.inf], labels=GRADES).astype(str)
# pd.cut 은 기본이 '오른쪽 끝 포함'(right=True) 이라 30 은 즉시정비, 60 은 계획정비로 갑니다.
#   함수 grade_rul 의 <= 와 같은 규칙입니다. 두 방법이 같은 답을 주는지 아래에서 확인합니다.

print("=" * 60)
print("[22] 음수 처리와 등급 (기준선", CUTS, ")")
print("    음수 예측:", int((side["예측RUL"] < 0).sum()), "줄 -> 0 처리 후 최솟값:", float(side["예측RUL0"].min()))
print("    함수와 pd.cut 의 등급이 모두 같은가?", bool((side["등급"] == side["등급_cut"]).all()))
print("    등급별 줄 수:", side["등급"].value_counts().reindex(GRADES).to_dict())
# reindex(GRADES) = 등급 순서를 즉시 -> 계획 -> 정상으로 맞춰 보여 줍니다(value_counts 는 많은 순)
print()
near25 = side.loc[(side["예측RUL0"] - 25).abs().idxmin()]
lo_r = max(0.0, near25["예측RUL0"] - mae)
hi_r = near25["예측RUL0"] + mae
print("    예측 RUL 이 25 에 가장 가까운 줄: 줄 번호", near25.name, " 예측", near25["예측RUL0"],
      " (실제", int(near25["실제RUL"]), ")")
print("    MAE", round(mae, 1), "를 안전 여유로 넣으면 남은 수명은", round(lo_r, 1), "~", round(hi_r, 1), "cycle")
show(judgment(
    f"평가용 {near25.name}번 줄의 엔진",
    f"예측 RUL {near25['예측RUL0']:.1f} cycle, 평균 오차(MAE) {mae:.1f} 를 빼면 최소 {lo_r:.1f} cycle",
    grade_rul(near25["예측RUL0"]),
    f"안전 여유를 두고 {lo_r:.0f} cycle 안에 정비 시작",
), 4)

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- MAE 를 빼고 읽어야 안전합니다                  |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [22] 음수 처리와 등급 (기준선 [30, 60] )
# |       음수 예측: 6 줄 -> 0 처리 후 최솟값: 0.0
# |       함수와 pd.cut 의 등급이 모두 같은가? True
# |       등급별 줄 수: {'즉시정비': 32, '계획정비': 44, '정상운영': 259}
# |
# |       예측 RUL 이 25 에 가장 가까운 줄: 줄 번호 626  예측 25.7  (실제 31 )
# |       MAE 24.2 를 안전 여유로 넣으면 남은 수명은 1.5 ~ 49.9 cycle
# |       [대상] 평가용 626번 줄의 엔진
# |       [근거] 예측 RUL 25.7 cycle, 평균 오차(MAE) 24.2 를 빼면 최소 1.5 cycle
# |       [판단] 즉시정비
# |       [조치] 안전 여유를 두고 2 cycle 안에 정비 시작
# |
# | [읽는 법] 위 세 줄
# |   음수 예측 6줄이 0 이 됐습니다. 최솟값이 0.0 입니다.
# |   함수(grade_rul)와 pd.cut 이 335줄 모두 같은 등급을 줬습니다(True). 경계 30 · 60 을 같게 처리한다는
# |     확인입니다. 평가용 335줄 중 즉시정비 32 · 계획정비 44 · 정상운영 259 입니다.
# |
# | 판단 문장 - MAE 를 빼고 읽습니다
# |   예측 25.7 은 즉시정비입니다. 그런데 평균 24.2 cycle 빗나가는 모델이라 실제 남은 수명은
# |     1.5 ~ 49.9 어디쯤일 수 있습니다. 교재 예(예측 25, MAE 13 -> 12~38)보다 범위가 훨씬 넓습니다.
# |   그래서 조치를 '25 cycle 안에' 가 아니라 '안전 여유를 두고 2 cycle 안에' 로 썼습니다.
# |     가장 나쁜 경우에 맞춘 것입니다.
# |   이 줄의 실제 RUL 은 31 이었습니다. 이번에는 짧게 봐서(과소예측) 안전한 쪽으로 틀렸습니다.
# |   주의: MAE 가 이만큼 크면 '2 cycle 안에 정비' 는 사실상 '지금 바로' 입니다. 안전 여유는
# |     모델의 부정확함을 정비 비용으로 바꿔 치르는 것입니다. 모델이 좋아지면 여유를 줄일 수 있습니다.
# |
# | 직접 해 볼 것
# |   CUTS = [30, 60] 을 [40, 80] 으로 바꿔 돌려 보세요. 등급별 줄 수가 어떻게 움직이나요?
# |     실습 ② 의 '급한데 즉시정비로 안 잡힌 줄' 은 몇 줄이 되나요?
# |   [20, 40] 으로도 해 보고, 즉시정비 줄 수(정비팀 일감)와 놓친 급한 줄을 나란히 적어 보세요.
# |   주의: 실험이 끝나면 CUTS = [30, 60] 으로 되돌리세요. [26]·[27]번이 이 값을 씁니다.
# |


# =====================================================================
# 실습 ② - 실제 등급과 예측 등급을 맞대기
# =====================================================================
# 할 일: 아래 [문제] 를 먼저 혼자 풀어 보고, 그다음 정답 코드와 비교합니다.
# [문제] [22]번에서 예측 RUL 에 등급을 매겼습니다. 평가용 데이터에는 실제 RUL 도 있으니
#        실제 RUL 에도 같은 등급을 매겨, 예측 등급이 얼마나 맞았는지 채점하세요.
#
#        ① side 에 '실제등급' 열을 만듭니다 (실제RUL 에 grade_rul 적용)
#        ② 실제등급 x 등급(예측) 교차표를 GRADES 순서로 찍습니다
#        ③ 등급이 같은 줄의 비율(일치율)을 구합니다
#        ④ 실제는 즉시정비인데 예측이 계획정비·정상운영인 줄(위험한 쪽)을 셉니다
#        ⑤ 실제는 정상운영인데 예측이 즉시정비인 줄(헛걸음 쪽)을 셉니다
#
# [예상] 3행 3열 표. 대각선(맞은 칸)이 24 · 27 · 243 이고 일치율은 0.8776 입니다.
#        실제 즉시정비 36줄 중 즉시정비로 안 잡힌 줄은 12줄(전부 계획정비 칸), 헛걸음 쪽은 0줄입니다.
#        숫자가 안 맞으면 실제등급을 예측RUL0 이 아니라 실제RUL 로 매겼는지 확인하세요.
#
#   힌트: 교차표의 줄·칸 순서는 reindex(index=GRADES, columns=GRADES) 로 맞춥니다.
#         ④는 (side["실제등급"] == "즉시정비") & (side["등급"] != "즉시정비") 를 sum() 합니다.
#
#   한 걸음 더: ④의 줄들이 [함정 4]의 '급한데 30 을 넘게 본 줄' 과 같은 줄인지 생각해 보세요.
#              등급은 예측RUL0(0 처리 후)로 매겼지만, 30 을 넘는지는 0 처리와 상관이 없습니다.

# [여기를 채우세요]
# 힌트는 세 단으로 나눠 뒀습니다. 1단만 보고 먼저 해 보세요.
#   1단 방향  [22]번에서 예측 쪽에 한 일을 실제 쪽에 한 번 더 하고, 두 열을 crosstab 으로 맞댑니다.
#             [5]·[11]번의 '실제 x 예측' 표와 같은 모양인데 칸이 2x2 가 아니라 3x3 입니다.
#   2단 단계  ① 실제등급 열 -> ② 교차표 -> ③ 일치율 -> ④ 위험한 쪽 -> ⑤ 헛걸음 쪽
#   3단 모양  아래 뼈대의 ??? 를 채우면 됩니다.
#
#   ① side["실제등급"] = side["???"].apply(grade_rul)
#   ② tab = pd.crosstab(side["실제등급"], side["등급"]).reindex(index=GRADES, columns=GRADES, fill_value=0)
#      print(tab.to_string())
#   ③ print("    일치율:", round(float((side["실제등급"] == side["???"]).mean()), 4))
#   ④ danger = int(((side["실제등급"] == "즉시정비") & (side["등급"] != "???")).sum())
#   ⑤ waste = int(((side["실제등급"] == "???") & (side["등급"] == "즉시정비")).sum())
#
# 바로 아래가 실습 ② 의 정답 코드입니다. 위 뼈대를 보고 먼저 직접 써 본 다음 비교하세요.
print("=" * 60)
print("[실습 ②] 실제 등급 x 예측 등급 (행 = 실제, 열 = 예측)")
side["실제등급"] = side["실제RUL"].apply(grade_rul)  # ①
tab = pd.crosstab(side["실제등급"], side["등급"]).reindex(index=GRADES, columns=GRADES, fill_value=0)  # ②
print(tab.to_string())
print()
print("    일치율:", round(float((side["실제등급"] == side["등급"]).mean()), 4))  # ③
danger = int(((side["실제등급"] == "즉시정비") & (side["등급"] != "즉시정비")).sum())  # ④
waste = int(((side["실제등급"] == "정상운영") & (side["등급"] == "즉시정비")).sum())  # ⑤
print("    실제 즉시정비", int((side["실제등급"] == "즉시정비").sum()), "줄 중 즉시정비로 안 잡힌 줄:", danger, "줄  <- 위험")
print("    실제 정상운영인데 즉시정비로 잡힌 줄:", waste, "줄  <- 헛걸음")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 실습 ② 정답을 돌린 화면                        |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [실습 ②] 실제 등급 x 예측 등급 (행 = 실제, 열 = 예측)
# |   등급    즉시정비  계획정비  정상운영
# |   실제등급
# |   즉시정비    24    12     0
# |   계획정비     8    27    16
# |   정상운영     0     5   243
# |
# |       일치율: 0.8776
# |       실제 즉시정비 36 줄 중 즉시정비로 안 잡힌 줄: 12 줄  <- 위험
# |       실제 정상운영인데 즉시정비로 잡힌 줄: 0 줄  <- 헛걸음
# |
# | [읽는 법] 대각선이 맞은 칸, 그 밖이 틀린 칸입니다
# |   맞은 줄 24 + 27 + 243 = 294, 294 / 335 = 0.8776.
# |   대각선 오른쪽(실제보다 느긋한 등급으로 예측)이 12 + 0 + 16 = 28줄,
# |     왼쪽(실제보다 급한 등급으로 예측)이 8 + 0 + 5 = 13줄입니다.
# |   실제 즉시정비 36줄 중 12줄이 계획정비로 갔습니다. [함정 4]의 '급한데 30 넘게 본 12줄' 과
# |     같은 줄입니다. 등급표로 다시 보니 '다음 정비 일정에 넣으라' 고 미뤄진 급한 엔진입니다.
# |   즉시정비가 정상운영으로 간 줄은 0, 정상운영이 즉시정비로 간 줄(헛걸음)도 0 입니다.
# |     틀려도 한 칸 옆까지였습니다.
# |   한 칸 옆이라도 '즉시 -> 계획' 은 위험한 쪽입니다. [27]번에서 안전 여유로 이런 엔진을 앞당깁니다.
# |


# =====================================================================
# 23. RUL 예측의 한계 - 그럴듯해도 바로 쓰면 위험하다
# =====================================================================
# 할 일: 개별 줄의 오차가 얼마나 큰지 보고, 엔진 하나를 통째로 빼고 학습해 평가해 봅니다.
#
#   한계 1  시뮬레이션 데이터 - C-MAPSS 는 컴퓨터가 만든 엔진입니다. 실제 현장 데이터는 훨씬 지저분합니다.
#   한계 2  단순한 모델 - 직선이라 고장 직전의 급한 꺾임을 못 따라갑니다([함정 4]).
#   한계 3  평균 오차 - MAE 는 평균일 뿐, 어떤 줄은 그보다 훨씬 크게 빗나갑니다.
#   그래서 현장의 RUL 은 자동으로 결정하는 도구가 아니라 사람 판단을 돕는 참고 자료입니다.
#
#   [19]번은 줄을 무작위로 나눴습니다. 그러면 같은 엔진의 바로 앞뒤 cycle 이 학습과 평가에 갈라져
#   들어갑니다. 새 엔진을 예측하는 현장 상황과 다릅니다. 엔진 5 를 통째로 빼서 '처음 보는 엔진' 으로
#   평가해 봅니다.

abs_err = (side["예측RUL"] - side["실제RUL"]).abs()
print("=" * 60)
print("[23] 개별 오차")
print("    MAE:", round(mae, 1), " 가장 큰 오차:", round(float(abs_err.max()), 1), "cycle")
print("    오차가 30 cycle 을 넘은 줄:", int((abs_err > 30).sum()), "/", len(abs_err), "줄 (",
      round(float((abs_err > 30).mean()) * 100, 1), "% )")
print("    오차가 MAE 보다 큰 줄:", int((abs_err > mae).sum()), "줄")
print()
train5 = cmapss[cmapss["unit_nr"] != 5]
test5 = cmapss[cmapss["unit_nr"] == 5]
lr5 = LinearRegression().fit(train5[SENSORS], train5["RUL"])
pred5 = lr5.predict(test5[SENSORS])
print("[23-1] 엔진 5 를 통째로 빼고 학습 (학습", len(train5), "줄 / 평가", len(test5), "줄)")
print("    MAE:", round(mean_absolute_error(test5["RUL"], pred5), 2), " r2:", round(r2_score(test5["RUL"], pred5), 3))
print("    (무작위로 나눈 [20]번: MAE", round(mae, 2), " r2", round(r2, 3), ")")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 평균 뒤에 숨은 큰 오차                         |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [23] 개별 오차
# |       MAE: 24.2  가장 큰 오차: 61.8 cycle
# |       오차가 30 cycle 을 넘은 줄: 116 / 335 줄 ( 34.6 % )
# |       오차가 MAE 보다 큰 줄: 161 줄
# |
# |   [23-1] 엔진 5 를 통째로 빼고 학습 (학습 847 줄 / 평가 269 줄)
# |       MAE: 25.81  r2: 0.847
# |       (무작위로 나눈 [20]번: MAE 24.16  r2 0.828 )
# |
# | [읽는 법] MAE 24.2 뒤에 61.8 이 숨어 있습니다
# |   가장 크게 빗나간 줄은 61.8 cycle 입니다. 30 cycle 넘게 빗나간 줄이 116줄, 평가용의 34.6% 입니다.
# |   MAE 보다 크게 빗나간 줄도 161줄로 거의 절반입니다. 평균보다 큰 오차는 늘 꽤 많습니다.
# |   교재 말대로 MAE 는 평균일 뿐, 개별 엔진은 30 cycle 이상도 빗나갑니다.
# |
# | [23-1] 엔진 5 를 통째로 빼면 MAE 25.81 · r2 0.847
# |   무작위로 나눈 [20]번(24.16)보다 MAE 가 1.65 커졌습니다. 처음 보는 엔진이 조금 더 어렵습니다.
# |   r2 는 오히려 0.847 로 높습니다. 엔진 5 는 269 cycle 로 길어서 RUL 의 퍼짐이 크고, r2 는 그 퍼짐에
# |     견준 점수라 같이 커질 수 있습니다. 두 숫자가 다른 방향으로 움직이는 예입니다.
# |   엔진이 5대뿐이라 한 대를 빼는 것만으로도 결과가 흔들립니다. 현장에 쓰려면 엔진 수십 대로
# |     다시 확인해야 합니다. 이 한계는 실습 ③ 리포트의 '주의' 줄에 적습니다.
# |


# =====================================================================
#  여기서부터 통합 - 배운 것을 정비 판단 리포트 한 장으로 엮습니다
# =====================================================================
#  교재의 통합 프로젝트는 D-1 ~ D-5 다섯 단계입니다. 전부 이미 한 번씩 해 본 일입니다.
#    D-1 이상탐지 결과 정리   -> [25]   ([4]~[6] 의 결과를 리포트 문장으로)
#    D-2 고장 분류 결과 정리   -> [25]   ([9]~[13] 의 결과를 리포트 문장으로)
#    D-3 스냅샷 RUL 예측·등급  -> [26]   (새 데이터 29_rul_snapshot.csv)
#    D-4 세 결과 종합 해석     -> [27]
#    D-5 최종 리포트           -> 실습 ③
#  새로 배우는 것이 아니라 엮는 것입니다. 숫자는 손으로 옮겨 적지 않고 앞의 변수에서 가져옵니다.
# =====================================================================


# =====================================================================
# 24. 정비 데이터 분석의 다섯 단계 - 마지막 판단이 없으면 앞은 헛수고
# =====================================================================
# 할 일: 다섯 단계와 이 파일(그리고 앞 파일)에서 각 단계를 어디서 했는지 한 화면에 봅니다.
print("=" * 60)
print("[24] 정비 데이터 분석 다섯 단계")
print("""
    1 준비     불러오기 · 결측 · 이상치 · 중복          07·08 파일, 이 파일 [1]
    2 탐색     모양 · 패턴 · 추세 (통계와 그림)          06·09·13~16 파일, 이 파일 [3]·[7]
    3 모델     목적에 맞게 고르기
                 평소와 다른가 -> 이상탐지              이 파일 [4]
                 곧 고장 나나  -> 분류                  이 파일 [9]
                 언제 고장 나나 -> 회귀                 이 파일 [19]
    4 평가     분류는 재현율(놓침), 회귀는 MAE(+과대예측)  이 파일 [11]~[13]·[20]·[함정 4]
    5 정비 판단 숫자를 4요소 문장으로 옮겨 현장이 움직이게  이 파일 [2]·[6]·[22]·실습 ③

    리포트의 무게중심은 언제나 5번입니다.
      1) 분석 개요   어떤 데이터로, 무엇을 알려고 했나
      2) 모델 결과   핵심 숫자 요약표 (이상 수 · 재현율 · MAE)
      3) 정비 판단   등급별 행동 권고 + 최우선 설비의 4요소 문장  <- 가장 중요
""")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 다섯 단계 중 무게중심은 5번                    |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [24] 정비 데이터 분석 다섯 단계
# |
# |       1 준비     불러오기 · 결측 · 이상치 · 중복          07·08 파일, 이 파일 [1]
# |       2 탐색     모양 · 패턴 · 추세 (통계와 그림)          06·09·13~16 파일, 이 파일 [3]·[7]
# |       3 모델     목적에 맞게 고르기
# |                    평소와 다른가 -> 이상탐지              이 파일 [4]
# |                    곧 고장 나나  -> 분류                  이 파일 [9]
# |                    언제 고장 나나 -> 회귀                 이 파일 [19]
# |       4 평가     분류는 재현율(놓침), 회귀는 MAE(+과대예측)  이 파일 [11]~[13]·[20]·[함정 4]
# |       5 정비 판단 숫자를 4요소 문장으로 옮겨 현장이 움직이게  이 파일 [2]·[6]·[22]·실습 ③
# |
# |       리포트의 무게중심은 언제나 5번입니다.
# |         1) 분석 개요   어떤 데이터로, 무엇을 알려고 했나
# |         2) 모델 결과   핵심 숫자 요약표 (이상 수 · 재현율 · MAE)
# |         3) 정비 판단   등급별 행동 권고 + 최우선 설비의 4요소 문장  <- 가장 중요
# |
# | [읽는 법] 다섯 단계 중 이 파일이 새로 보탠 것은 3번의 '회귀' 와 5번입니다
# |   1~4번은 앞 파일들에서 했습니다. 이 파일은 그것을 5번(정비 판단)까지 끌고 가는 연습입니다.
# |   교재의 한 줄: 마지막 정비 판단이 없으면 앞 단계는 헛수고 - 항상 끝까지.
# |   리포트 세 칸 중 3) 정비 판단이 가장 중요합니다. [25]~[27]과 실습 ③ 이 세 칸을 채웁니다.
# |


# =====================================================================
# 25. D-1 · D-2 - 이상탐지와 고장 분류 결과를 리포트 문장으로   (교재 실습 D-1·D-2)
# =====================================================================
# 할 일: 1부의 결과를 리포트에 들어갈 문장 목록(report_lines)에 차곡차곡 담습니다.
#   리스트에 append 로 한 줄씩 더하고, 마지막(실습 ③)에 한꺼번에 파일로 씁니다.
#   지금 손으로 숫자를 적지 않고 변수를 넣는 이유: 데이터나 CONTAM 을 바꾸면 리포트도 저절로 바뀝니다.

report_lines = []  # 리포트 한 장에 들어갈 줄들
report_lines.append("[모델 결과 1] 이상탐지 - IsolationForest (소리 특징, 설비 %d대)" % len(mimii))
report_lines.append(
    f"  이상 판정 {int(mimii['anomaly'].sum())}대 (contamination {CONTAM}), "
    f"정답과 일치율 {accuracy_score(mimii['label'], mimii['anomaly']):.3f}, 놓침 {miss}대 · 거짓 경보 {false_alarm}대"
)
report_lines.append(f"  대표 설비 {loudest['설비']} - rms 가 정상 평균의 {times['rms']:.1f}배")
report_lines.append("[모델 결과 2] 고장 분류 - RandomForest (엔진 센서 6개, 평가용 %d줄)" % len(y_te))
report_lines.append(
    f"  임계값 0.5: 재현율 {rec:.3f} · 정밀도 {prec:.3f} · F1 {f1:.3f}, 놓침 {int(fn)}줄 / 임박 {int(fn + tp)}줄"
)
fn_line = int(((p_line == 0) & (y_te == 1)).sum())
fp_line = int(((p_line == 1) & (y_te == 0)).sum())
report_lines.append(f"  임계값 {THRESH}: 놓침 {fn_line}줄, 헛걸음 {fp_line}번 (24시간 라인 기준으로 채택)")
# "%d" % 값 = 오래된 문자열 끼워 넣기 방식. f-string 과 같은 일을 합니다. 남의 코드에서 자주 봅니다.

print("=" * 60)
print("[25] 리포트 1부 문장 (D-1 · D-2)")
for line in report_lines:
    print("    " + line)

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 숫자는 전부 앞 섹션의 변수에서 왔습니다        |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [25] 리포트 1부 문장 (D-1 · D-2)
# |       [모델 결과 1] 이상탐지 - IsolationForest (소리 특징, 설비 220대)
# |         이상 판정 40대 (contamination 0.18), 정답과 일치율 0.882, 놓침 13대 · 거짓 경보 13대
# |         대표 설비 M068 - rms 가 정상 평균의 3.2배
# |       [모델 결과 2] 고장 분류 - RandomForest (엔진 센서 6개, 평가용 335줄)
# |         임계값 0.5: 재현율 0.681 · 정밀도 0.762 · F1 0.719, 놓침 15줄 / 임박 47줄
# |         임계값 0.3: 놓침 7줄, 헛걸음 21번 (24시간 라인 기준으로 채택)
# |
# | [읽는 법] 여섯 줄 모두 숫자가 있고, 그 숫자는 앞 섹션과 같습니다
# |   이상 40 · 일치율 0.882 · 놓침 13 · 거짓 경보 13 ([5]번), M068 3.2배 ([6]번)
# |   재현율 0.681 · 정밀도 0.762 · F1 0.719 · 놓침 15 ([12]번), 임계값 0.3 의 놓침 7 · 헛걸음 21 ([13]번)
# |   교재 D-2 는 '재현율 약 0.86' 입니다. 이 데이터는 재현율이 낮아 임계값 0.3 을 쓰기로 했고,
# |     그 결정과 이유(24시간 라인 기준)까지 리포트에 적었습니다. 결정에는 늘 이유를 붙입니다.
# |


# =====================================================================
# 26. D-3 스냅샷 30대의 RUL 예측 - 아직 정답이 없는 엔진   (교재 실습 D-3)
# =====================================================================
# 할 일: 가동 중인 엔진 30대의 지금 센서 값(스냅샷)에 [19]번 선형회귀를 적용해 RUL 을 예측하고,
#   음수를 0 으로 바꾼 뒤 [22]번 정책으로 등급을 매깁니다. 1부의 분류 모델(임박 확률)과
#   이상탐지 모델([14]번 엔진용)도 같은 30대에 돌려 둡니다. [27]번에서 세 결과를 같이 봅니다.
#
# 주의: 이 30대는 아직 고장 나지 않았으니 '맞았나' 를 채점할 수 없습니다. 현장은 늘 이렇습니다.
#   그래서 평가용 데이터에서 잰 MAE([20]번)와 과대예측 경향([함정 4])을 근거로 삼아 안전 여유를 둡니다.
# 주의: predict 에 넣는 열은 학습 때와 이름·순서가 같아야 합니다. snap[SENSORS] 로 같은 목록을 씁니다.

fleet = snap[["unit_nr", "time_cycles"]].copy()
fleet["예측RUL"] = lr.predict(snap[SENSORS]).round(1)
fleet["예측RUL0"] = fleet["예측RUL"].clip(lower=0)
fleet["등급"] = fleet["예측RUL0"].apply(grade_rul)
fleet["임박확률"] = rf.predict_proba(snap[SENSORS])[:, 1].round(2)
fleet["이상탐지"] = np.where(iso_engine.predict(snap[SENSORS]) == -1, 1, 0)
fleet.to_csv(os.path.join(OUT, "스냅샷_등급.csv"), index=False, encoding="utf-8-sig")

print("=" * 60)
print("[26] 스냅샷", len(fleet), "대 예측")
print("    음수 예측:", int((fleet["예측RUL"] < 0).sum()), "대 ->", fleet.loc[fleet["예측RUL"] < 0, "unit_nr"].tolist())
print("    등급별 대수:", fleet["등급"].value_counts().reindex(GRADES).to_dict())
print("    분류 모델이 임박(확률 >=", THRESH, ")이라 한 엔진:", int((fleet["임박확률"] >= THRESH).sum()), "대")
print("    이상탐지가 이상이라 한 엔진:", int(fleet["이상탐지"].sum()), "대")
print()
print("    예측 RUL 작은 순 앞 10대")
print(fleet.sort_values("예측RUL0", kind="stable").head(10).to_string(index=False))
print("    저장:", OUT_SHOW + "/스냅샷_등급.csv", fleet.shape)

order = fleet.sort_values("예측RUL0", ascending=False, kind="stable")
colors = order["등급"].map({"즉시정비": "tab:red", "계획정비": "tab:orange", "정상운영": "tab:green"})
# map(사전) = 값마다 사전에서 짝을 찾아 바꿉니다. 등급 이름 -> 색 이름
fig, ax = plt.subplots(figsize=(7, 7))
ax.barh(order["unit_nr"].astype(str), order["예측RUL0"], color=colors)
ax.axvline(CUTS[0], color="tab:red", linestyle="--", linewidth=1, label=f"즉시정비 선 {CUTS[0]}")
ax.axvline(CUTS[1], color="tab:orange", linestyle="--", linewidth=1, label=f"계획정비 선 {CUTS[1]}")
ax.set_xlabel("예측 RUL (cycle, 음수는 0)")
ax.set_ylabel("엔진 번호")
ax.set_title("스냅샷 엔진 30대 - 예측 RUL 과 정비 등급")
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "스냅샷_예측RUL.png"), dpi=100)
print("    저장:", OUT_SHOW + "/스냅샷_예측RUL.png")
plt.show()
plt.close(fig)

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 30대가 세 등급으로 나뉩니다                    |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [26] 스냅샷 30 대 예측
# |       음수 예측: 1 대 -> [113]
# |       등급별 대수: {'즉시정비': 9, '계획정비': 10, '정상운영': 11}
# |       분류 모델이 임박(확률 >= 0.3 )이라 한 엔진: 11 대
# |       이상탐지가 이상이라 한 엔진: 5 대
# |
# |       예측 RUL 작은 순 앞 10대
# |    unit_nr  time_cycles  예측RUL  예측RUL0   등급  임박확률  이상탐지
# |        113          169   -3.4     0.0 즉시정비  0.95     1
# |        112          261    7.9     7.9 즉시정비  0.83     0
# |        114          166   11.5    11.5 즉시정비  0.89     1
# |        120          245   12.2    12.2 즉시정비  0.98     0
# |        115          220   18.2    18.2 즉시정비  0.65     1
# |        108          154   19.2    19.2 즉시정비  0.88     1
# |        101          226   20.1    20.1 즉시정비  0.73     0
# |        118          224   23.0    23.0 즉시정비  0.78     0
# |        127          257   26.8    26.8 즉시정비  0.43     0
# |        103          240   34.7    34.7 계획정비  0.58     0
# |       저장: outputs/22_정비판단/스냅샷_등급.csv (30, 7)
# |       저장: outputs/22_정비판단/스냅샷_예측RUL.png
# |
# | [그림] 창이 하나 뜹니다
# |   가로 막대 30개. 위에서부터 예측 RUL 이 작은 순입니다(barh 는 아래부터 그려서 큰 순으로 넘겼습니다).
# |   맨 위 113 은 0 이라 막대가 보이지 않습니다. 그 아래 112 ~ 127 여덟 개가 빨강(즉시정비),
# |     103 ~ 126 열 개가 주황(계획정비), 106 ~ 125 열한 개가 초록(정상운영)입니다.
# |   빨간 점선이 30, 주황 점선이 60 자리에 세로로 있습니다. 빨강 막대는 모두 30 선 왼쪽에서 끝납니다.
# |   가장 긴 막대는 맨 아래 125 로 190 을 넘습니다. 범례는 오른쪽 위입니다.
# |
# | [읽는 법] 30대가 9 · 10 · 11 로 나뉘었습니다
# |   교재 기대값은 즉시 약 7 · 계획 약 13 · 정상 약 10 입니다. 데이터가 달라 숫자가 다릅니다.
# |   엔진 113 은 예측이 -3.4 라 0 으로 바꿨습니다. '이미 수명 끝에 와 있을 수 있다' 는 신호로 읽습니다.
# |   이 30대는 정답(실제 RUL)이 없습니다. 맞았는지는 엔진이 실제로 멈출 때까지 모릅니다.
# |     그래서 평가용 데이터에서 잰 MAE 24.2 와 과대예측 버릇([함정 4])이 이 표를 읽는 근거가 됩니다.
# |   임박확률 칸은 1부의 분류 모델, 이상탐지 칸은 [14]번의 엔진용 이상탐지 모델입니다. 같은 30대에
# |     세 모델을 모두 돌렸습니다. 분류가 임박(0.3 이상)이라 한 엔진 11대, 이상탐지가 이상이라 한 엔진 5대.
# |   예측 RUL 이 작은 9대는 임박확률도 0.43 ~ 0.98 로 모두 0.3 을 넘습니다. 두 모델이 같은 쪽을 가리킵니다.
# |     10번째인 103(계획정비, 34.7)도 임박확률이 0.58 입니다. 등급은 계획인데 분류는 임박이라고 합니다.
# |     이런 엔진을 [27]번에서 다룹니다.
# |


# =====================================================================
# 27. D-4 세 결과 종합과 안전 여유 - 놓침과 과대예측을 함께 반영   (교재 실습 D-4)
# =====================================================================
# 할 일: ① 세 모델의 핵심 결과를 모델 · 데이터 · 결과 · 시사점 네 칸 표로 모읍니다.
#   ② 즉시정비 엔진을 예측 RUL 작은 순으로 세웁니다.
#   ③ 안전 여유를 반영합니다. 선형회귀는 급한 구간에서 늦게 보는 버릇이 있었으므로([함정 4]),
#      예측 RUL 에서 MAE 를 뺀 '보수적 RUL' 이 30 이하로 떨어지는 계획정비 엔진을 '앞당김 검토' 로 올립니다.
#      분류 모델이 임박이라 한 계획·정상 등급 엔진도 같이 올립니다(한쪽만 경고해도 무시 금지).
margin = mae  # 안전 여유. 직접 해 볼 것에서 rmse 로 바꿔 봅니다

summary3 = pd.DataFrame(
    {
        "모델": ["IsolationForest", "RandomForest", "LinearRegression"],
        "데이터": [f"소리 {len(mimii)}대", f"엔진 평가용 {len(y_te)}줄", f"엔진 평가용 {len(yr_te)}줄 + 스냅샷 {len(fleet)}대"],
        "결과": [
            f"이상 {int(mimii['anomaly'].sum())}대 / 놓침 {miss}",
            f"재현율 {rec:.2f} (임계값 {THRESH}: 놓침 {fn_line})",
            f"MAE {mae:.1f} / 급한 줄 늦게 봄 {len(late)}줄",
        ],
        "시사점": ["점검 후보 좁히기", "놓침을 줄이려 임계값 낮춤", f"예측에서 {margin:.0f} cycle 빼고 판단"],
    }
)
print("=" * 60)
print("[27] D-4 종합")
print(summary3.to_string(index=False))
print()
fleet["보수적RUL"] = (fleet["예측RUL0"] - margin).clip(lower=0).round(1)
now = fleet[fleet["등급"] == "즉시정비"].sort_values("예측RUL0", kind="stable")
print("    ② 즉시정비", len(now), "대 (예측 RUL 작은 순)")
print(now[["unit_nr", "예측RUL0", "임박확률", "이상탐지"]].to_string(index=False))
print()
pull = fleet[
    (fleet["등급"] != "즉시정비")
    & ((fleet["보수적RUL"] <= CUTS[0]) | (fleet["임박확률"] >= THRESH))
].sort_values("보수적RUL", kind="stable")
print("    ③ 앞당김 검토", len(pull), "대 (보수적 RUL <=", CUTS[0], "또는 임박확률 >=", THRESH, ")")
print(pull[["unit_nr", "등급", "예측RUL0", "보수적RUL", "임박확률", "이상탐지"]].to_string(index=False))
print()
fleet["최종판단"] = fleet["등급"]
fleet.loc[pull.index, "최종판단"] = "앞당김 검토"
print("    최종 판단별 대수:", fleet["최종판단"].value_counts().reindex(GRADES[:1] + ["앞당김 검토"] + GRADES[1:]).to_dict())

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 안전 여유를 넣으면 급한 엔진이 늘어납니다      |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [27] D-4 종합
# |                 모델                   데이터                       결과                 시사점
# |    IsolationForest               소리 220대           이상 40대 / 놓침 13           점검 후보 좁히기
# |       RandomForest           엔진 평가용 335줄 재현율 0.68 (임계값 0.3: 놓침 7)      놓침을 줄이려 임계값 낮춤
# |   LinearRegression 엔진 평가용 335줄 + 스냅샷 30대 MAE 24.2 / 급한 줄 늦게 봄 12줄 예측에서 24 cycle 빼고 판단
# |
# |       ② 즉시정비 9 대 (예측 RUL 작은 순)
# |    unit_nr  예측RUL0  임박확률  이상탐지
# |        113     0.0  0.95     1
# |        112     7.9  0.83     0
# |        114    11.5  0.89     1
# |        120    12.2  0.98     0
# |        115    18.2  0.65     1
# |        108    19.2  0.88     1
# |        101    20.1  0.73     0
# |        118    23.0  0.78     0
# |        127    26.8  0.43     0
# |
# |       ③ 앞당김 검토 9 대 (보수적 RUL <= 30 또는 임박확률 >= 0.3 )
# |    unit_nr   등급  예측RUL0  보수적RUL  임박확률  이상탐지
# |        103 계획정비    34.7    10.5  0.58     0
# |        119 계획정비    38.9    14.7  0.54     1
# |        121 계획정비    46.6    22.4  0.12     0
# |        102 계획정비    48.0    23.8  0.14     0
# |        129 계획정비    48.8    24.6  0.13     0
# |        130 계획정비    49.7    25.5  0.03     0
# |        105 계획정비    50.4    26.2  0.25     0
# |        107 계획정비    53.0    28.8  0.22     0
# |        122 계획정비    54.1    29.9  0.14     0
# |
# |       최종 판단별 대수: {'즉시정비': 9, '앞당김 검토': 9, '계획정비': 1, '정상운영': 11}
# |
# | [읽는 법] ① 표 - 세 모델의 결과와 시사점을 한 장에
# |   세 줄은 데이터가 다릅니다(소리 220대 · 엔진 평가용 335줄 · 스냅샷 30대). 줄끼리 섞지 않고
# |     나란히만 놓았습니다([함정 3]).
# |
# | ② 즉시정비 9대 - 맨 위 113 부터
# |   113 은 예측 0.0, 임박확률 0.95, 이상탐지 1. 세 모델이 모두 경고합니다. 최우선입니다.
# |   127 은 예측 26.8 로 즉시정비지만 임박확률 0.43 으로 9대 중 가장 낮습니다.
# |
# | ③ 앞당김 검토 9대 - 안전 여유가 계획정비를 거의 다 끌어올렸습니다
# |   보수적 RUL = 예측 - 24.2. 계획정비 10대 중 9대가 30 아래로 내려왔습니다. 남은 건 126(예측 55.1)뿐입니다.
# |   103 · 119 는 보수적 RUL 로도, 임박확률(0.58 · 0.54)로도 걸립니다. 근거가 둘인 엔진부터 봅니다.
# |   최종 판단은 즉시정비 9 · 앞당김 검토 9 · 계획정비 1 · 정상운영 11 입니다.
# |   주의: MAE 가 24 cycle 이면 안전 여유가 계획정비 구간(30~60)의 폭 30 과 거의 같습니다.
# |     그래서 계획정비 등급이 거의 사라지고, 정비팀이 당장 볼 엔진이 9대에서 18대로 늘어납니다.
# |     이것이 '부정확한 모델의 비용' 입니다. 더 나은 모델이나 더 많은 엔진 데이터가 이 비용을 줄입니다.
# |
# | 직접 해 볼 것
# |   margin = mae 를 margin = rmse 로 바꿔 돌려 보세요. 앞당김 검토가 몇 대가 되나요?
# |   margin = 0 으로도 돌려 보세요. 안전 여유를 안 둘 때와 비교해 몇 대 차이인가요?
# |   그 차이가 '정비팀 일감이 늘어나는 대수' 이자 '덜 놓치게 되는 대수' 입니다.
# |   주의: 실험이 끝나면 margin = mae 로 되돌리세요. 실습 ③ 의 리포트가 이 값을 씁니다.
# |


# =====================================================================
# 실습 ③ - D-5 최종 정비 판단 리포트 한 장   (교재 실습 D-5)
# =====================================================================
# 할 일: 아래 [문제] 를 먼저 혼자 풀어 보고, 그다음 정답 코드와 비교합니다.
# [문제] 지금까지 만든 결과로 정비 판단 리포트를 텍스트 파일 한 장으로 완성하세요.
#
#        ① 맨 앞에 '분석 개요' 세 줄 - 데이터 세 개와 목적
#        ② [25]번의 report_lines (모델 결과 1·2) 를 붙이고, '모델 결과 3' 으로 RUL 회귀 줄을 더합니다
#           (MAE · RMSE · r2 · 급한 줄을 늦게 본 수)
#        ③ '정비 판단' - 최종판단 등급별 대수와 엔진 번호 목록
#        ④ 최우선 엔진 1대(즉시정비 중 예측 RUL 이 가장 작은 엔진)의 4요소 문장.
#           근거에 세 모델 결과(예측 RUL · 임박확률 · 이상탐지)를 모두 넣고,
#           조치에 MAE 안전 여유를 넣습니다
#        ⑤ outputs/22_정비판단/정비판단_리포트.txt 로 저장하고, 화면에도 찍습니다
#
# [예상] 화면과 파일에 리포트가 찍히고, 마지막 줄이 '저장: outputs/22_정비판단/정비판단_리포트.txt 27 줄' 입니다.
#        정비 판단 칸은 즉시정비 9대 · 앞당김 검토 9대 · 계획정비 1대 · 정상운영 11대.
#        최우선 설비는 엔진 113 (예측 RUL 0.0, 임박확률 0.95, 이상탐지 이상).
#
#   힌트: 줄 목록(list)을 만들고 "\n".join(목록) 으로 이어 한 번에 씁니다.
#         파일 쓰기는 with open(경로, "w", encoding="utf-8") as f: f.write(글) 모양입니다(01 파일).
#         ④의 엔진은 now.iloc[0] 입니다([27]번에서 이미 작은 순으로 세웠습니다).
#
#   한 걸음 더: 다 만들었으면 옆 사람과 바꿔 읽고 "이 리포트만 보고 내일 아침 무엇을 하면 되나?"
#              에 답할 수 있는지 서로 점검하세요. 답이 안 나오면 정비 판단 칸이 약한 것입니다.

# [여기를 채우세요]
# 힌트는 세 단으로 나눠 뒀습니다. 1단만 보고 먼저 해 보세요.
#   1단 방향  새 계산은 없습니다. 앞에서 만든 변수(report_lines · mae · rmse · r2 · late · fleet · now)를
#             문장으로 옮겨 순서대로 쌓기만 하면 됩니다.
#   2단 단계  ① 개요 -> ② 모델 결과 1·2·3 -> ③ 등급별 목록 -> ④ 최우선 엔진 4요소 -> ⑤ 저장
#   3단 모양  아래 뼈대의 ??? 를 채우면 됩니다.
#
#   doc = ["정비 판단 리포트", "", "[분석 개요]", "  ...", "  ...", "  ...", ""]
#   doc += report_lines                                   # ②
#   doc.append(f"  MAE {???:.1f} cycle · RMSE {rmse:.1f} · r2 {r2:.3f} ...")
#   for g in ["즉시정비", "앞당김 검토", "계획정비", "정상운영"]:   # ③
#       ids = fleet.loc[fleet["최종판단"] == g, "unit_nr"].tolist()
#       doc.append(f"  {g} {len(ids)}대: {ids}")
#   first_engine = now.iloc[???]                          # ④
#   doc.append(judgment(f"엔진 {int(first_engine['unit_nr'])}", "...", "...", "..."))
#   with open(os.path.join(OUT, "정비판단_리포트.txt"), "w", encoding="utf-8") as f:   # ⑤
#       f.write("\n".join(doc) + "\n")
#
# 바로 아래가 실습 ③ 의 정답 코드입니다. 위 뼈대를 보고 먼저 직접 써 본 다음 비교하세요.
print("=" * 60)
print("[실습 ③] 최종 정비 판단 리포트")
doc = ["정비 판단 리포트", ""]
doc.append("[분석 개요]")  # ①
doc.append(f"  데이터: 설비 소리 특징 {len(mimii)}대 · 엔진 고장까지 기록 {cmapss['unit_nr'].nunique()}대 "
           f"{len(cmapss)}줄 · 가동 중 엔진 스냅샷 {len(fleet)}대")
doc.append("  목적: 이상 설비 후보 찾기(이상탐지) · 고장 임박 맞히기(분류) · 남은 수명 숫자로(회귀)")
doc.append("  주의: 세 데이터 모두 연습용 · 시뮬레이션 자료라 현장 적용 전 실제 데이터로 다시 검증 필요")
doc.append("")
doc += report_lines  # ②
doc.append("[모델 결과 3] RUL 회귀 - LinearRegression (엔진 센서 6개, 평가용 %d줄)" % len(yr_te))
doc.append(f"  MAE {mae:.1f} cycle · RMSE {rmse:.1f} · r2 {r2:.3f}, "
           f"실제 30 이하인데 30 넘게 본 줄 {len(late)}/{len(urgent)}")
doc.append("")
doc.append(f"[정비 판단] 스냅샷 {len(fleet)}대 (안전 여유 {margin:.1f} cycle 반영)")  # ③
for g in ["즉시정비", "앞당김 검토", "계획정비", "정상운영"]:
    ids = fleet.loc[fleet["최종판단"] == g, "unit_nr"].tolist()
    doc.append(f"  {g} {len(ids)}대: {ids}")
doc.append("")
first_engine = now.iloc[0]  # ④
top_line = judgment(
    f"엔진 {int(first_engine['unit_nr'])}",
    f"예측 RUL {first_engine['예측RUL0']:.1f} cycle(스냅샷 중 최소), "
    f"분류 임박확률 {first_engine['임박확률']:.2f}, 이상탐지 {'이상' if first_engine['이상탐지'] == 1 else '정상'}",
    "즉시정비 - 고장 위험 가장 높음",
    f"MAE {mae:.0f} cycle 을 고려해 지금 운전을 멈추고 점검",
)
doc.append("[최우선 설비]")
for part in top_line.split(" | "):  # 네 요소를 한 줄씩 적습니다 (show() 와 같은 모양)
    doc.append("  " + part)
# 위 f-string 안의 '이상' if ... else '정상' = 조건에 따라 둘 중 하나를 고르는 한 줄 if (조건 표현식)
with open(os.path.join(OUT, "정비판단_리포트.txt"), "w", encoding="utf-8") as f:  # ⑤
    f.write("\n".join(doc) + "\n")
for line in doc:
    print("    " + line if line else "")
print("    저장:", OUT_SHOW + "/정비판단_리포트.txt", len(doc), "줄")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 실습 ③ 정답을 돌린 화면                        |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [실습 ③] 최종 정비 판단 리포트
# |       정비 판단 리포트
# |
# |       [분석 개요]
# |         데이터: 설비 소리 특징 220대 · 엔진 고장까지 기록 5대 1116줄 · 가동 중 엔진 스냅샷 30대
# |         목적: 이상 설비 후보 찾기(이상탐지) · 고장 임박 맞히기(분류) · 남은 수명 숫자로(회귀)
# |         주의: 세 데이터 모두 연습용 · 시뮬레이션 자료라 현장 적용 전 실제 데이터로 다시 검증 필요
# |
# |       [모델 결과 1] 이상탐지 - IsolationForest (소리 특징, 설비 220대)
# |         이상 판정 40대 (contamination 0.18), 정답과 일치율 0.882, 놓침 13대 · 거짓 경보 13대
# |         대표 설비 M068 - rms 가 정상 평균의 3.2배
# |       [모델 결과 2] 고장 분류 - RandomForest (엔진 센서 6개, 평가용 335줄)
# |         임계값 0.5: 재현율 0.681 · 정밀도 0.762 · F1 0.719, 놓침 15줄 / 임박 47줄
# |         임계값 0.3: 놓침 7줄, 헛걸음 21번 (24시간 라인 기준으로 채택)
# |       [모델 결과 3] RUL 회귀 - LinearRegression (엔진 센서 6개, 평가용 335줄)
# |         MAE 24.2 cycle · RMSE 28.4 · r2 0.828, 실제 30 이하인데 30 넘게 본 줄 12/36
# |
# |       [정비 판단] 스냅샷 30대 (안전 여유 24.2 cycle 반영)
# |         즉시정비 9대: [101, 108, 112, 113, 114, 115, 118, 120, 127]
# |         앞당김 검토 9대: [102, 103, 105, 107, 119, 121, 122, 129, 130]
# |         계획정비 1대: [126]
# |         정상운영 11대: [104, 106, 109, 110, 111, 116, 117, 123, 124, 125, 128]
# |
# |       [최우선 설비]
# |         [대상] 엔진 113
# |         [근거] 예측 RUL 0.0 cycle(스냅샷 중 최소), 분류 임박확률 0.95, 이상탐지 이상
# |         [판단] 즉시정비 - 고장 위험 가장 높음
# |         [조치] MAE 24 cycle 을 고려해 지금 운전을 멈추고 점검
# |       저장: outputs/22_정비판단/정비판단_리포트.txt 27 줄
# |
# | [읽는 법] 교재 D-5 의 점검표로 확인하세요
# |   분석 개요 · 모델 결과 · 정비 판단 세 부분이 있다     [분석 개요] · [모델 결과 1~3] · [정비 판단]
# |   최우선 설비 문장에 4요소가 있다                     [대상] 엔진 113 · [근거] · [판단] · [조치]
# |   근거에 세 모델 결과가 있다                           예측 RUL 0.0 · 임박확률 0.95 · 이상탐지 이상
# |   조치에 MAE 안전 여유가 있다                          'MAE 24 cycle 을 고려해'
# |   네 가지가 모두 들어 있습니다.
# |   개요의 '주의' 줄도 보세요. 연습용·시뮬레이션 데이터라는 한계를 리포트 안에 적었습니다.
# |     이 줄이 없으면 읽는 사람은 이 숫자를 실제 공장의 숫자로 믿습니다.
# |   '정비 판단' 칸만 읽어도 내일 아침 할 일이 나옵니다. 9대는 세우고 점검, 9대는 일정 앞당기기 검토.
# |     교재의 분석가 B 가 하는 보고입니다.
# |


# =====================================================================
# 28. 이 파일에서 쓴 것 정리 - 외울 건 이만큼입니다
# =====================================================================
# 할 일: 이 파일에서 쓴 도구와 기억할 문장을 한 화면에 모아 봅니다.
print("=" * 60)
print("[28] 오늘 쓴 것 정리")
print("""
    판단 문장
      대상 · 근거 · 판단 · 조치      근거에는 반드시 숫자
      judgment(대상, 근거, 판단, 조치) 네 칸 중 하나라도 비면 TypeError

    이상탐지 (정답 없이)
      IsolationForest(contamination=0.18, random_state=42)
      np.where(model.predict(X) == -1, 1, 0)    -1 이 이상. 1(이상)/0(정상) 으로 바꿔 쓴다
      model.decision_function(X)                이상 점수. 작을수록 외톨이

    고장 분류 (정답 보고)
      train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
      RandomForestClassifier(n_estimators=100).fit(X_tr, y_tr) · predict · predict_proba
      confusion_matrix(...).ravel() -> TN, FP, FN, TP     FN(놓침) 칸부터 읽는다
      precision · recall · f1 · classification_report     정비는 보통 recall 먼저

    RUL 회귀 (숫자로)
      RUL = 엔진별 마지막 cycle - 지금 cycle       groupby(...).transform("max")
      LinearRegression().fit(X_tr, y_tr) · predict · coef_ · intercept_
      mean_absolute_error · root_mean_squared_error · r2_score
      clip(lower=0) -> 등급(30 · 60) -> MAE 만큼 안전 여유

    외우지 말고 기억할 세 문장
      1) 결과는 판단 문장으로. 숫자만 내밀면 아무도 안 움직인다
      2) 두 모델은 함께 본다. 한쪽만 경고해도 무시하지 않는다
      3) 평가는 놓침 중심으로. 분류는 FN, 회귀는 과대예측

    설명할 수 있어야 하는 것 (다음 시간에 물어봅니다)
      - '전부 정상' 모델의 정확도가 86% 인데 쓸모없는 이유
      - label 이나 RUL 을 X 에 넣으면 안 되는 이유와, 넣어도 에러가 안 나는 이유
      - 같은 1(임박)인 엔진 둘 중 어느 쪽을 먼저 정비할지 정하는 방법
      - MAE 가 같은 두 모델 중 어느 쪽이 더 위험한지 가르는 방법
""")

# +-------------------------------------------------------------------------+
# | ^^ 여기까지 치고 실행 -- 정리 화면                                      |
# +-------------------------------------------------------------------------+
# | [실제 화면] 이렇게 나오면 맞습니다
# |   ============================================================
# |   [28] 오늘 쓴 것 정리
# |
# |       판단 문장
# |         대상 · 근거 · 판단 · 조치      근거에는 반드시 숫자
# |         judgment(대상, 근거, 판단, 조치) 네 칸 중 하나라도 비면 TypeError
# |
# |       이상탐지 (정답 없이)
# |         IsolationForest(contamination=0.18, random_state=42)
# |         np.where(model.predict(X) == -1, 1, 0)    -1 이 이상. 1(이상)/0(정상) 으로 바꿔 쓴다
# |         model.decision_function(X)                이상 점수. 작을수록 외톨이
# |
# |       고장 분류 (정답 보고)
# |         train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
# |         RandomForestClassifier(n_estimators=100).fit(X_tr, y_tr) · predict · predict_proba
# |         confusion_matrix(...).ravel() -> TN, FP, FN, TP     FN(놓침) 칸부터 읽는다
# |         precision · recall · f1 · classification_report     정비는 보통 recall 먼저
# |
# |       RUL 회귀 (숫자로)
# |         RUL = 엔진별 마지막 cycle - 지금 cycle       groupby(...).transform("max")
# |         LinearRegression().fit(X_tr, y_tr) · predict · coef_ · intercept_
# |         mean_absolute_error · root_mean_squared_error · r2_score
# |         clip(lower=0) -> 등급(30 · 60) -> MAE 만큼 안전 여유
# |
# |       외우지 말고 기억할 세 문장
# |         1) 결과는 판단 문장으로. 숫자만 내밀면 아무도 안 움직인다
# |         2) 두 모델은 함께 본다. 한쪽만 경고해도 무시하지 않는다
# |         3) 평가는 놓침 중심으로. 분류는 FN, 회귀는 과대예측
# |
# |       설명할 수 있어야 하는 것 (다음 시간에 물어봅니다)
# |         - '전부 정상' 모델의 정확도가 86% 인데 쓸모없는 이유
# |         - label 이나 RUL 을 X 에 넣으면 안 되는 이유와, 넣어도 에러가 안 나는 이유
# |         - 같은 1(임박)인 엔진 둘 중 어느 쪽을 먼저 정비할지 정하는 방법
# |         - MAE 가 같은 두 모델 중 어느 쪽이 더 위험한지 가르는 방법
# |
# 다음으로 넘어가기 전에 위 '설명할 수 있어야 하는 것' 네 가지에 스스로 답해 보세요.
# 막히면 질문 순서대로 [10] · [함정 1]·[함정 2] · [16] · [함정 4]번을 다시 보세요.


# =====================================================================
#  마무리 - 이 파일에서 한 일
# =====================================================================
# 할 일: 끝까지 치고 실행해 이 파일에서 한 일을 한 화면으로 봅니다.
#   앞에서 본 숫자를 모아 다시 찍는 부분이라 실행 상자가 따로 없습니다.
#   '만든 파일' 아래에 outputs 폴더의 파일 7개가 나오면 됩니다.
print("=" * 60)
print("[마무리] 22단원에서 한 일")
print(f"    1부  소리 {len(mimii)}대 이상탐지 -> 이상 {int(mimii['anomaly'].sum())}대 (놓침 {miss} · 거짓 경보 {false_alarm})")
print(f"         엔진 고장 분류 -> 재현율 {rec:.3f}, 임계값 {THRESH} 에서 놓침 {fn_line}줄")
print(f"    2부  RUL 회귀 -> MAE {mae:.1f} cycle, 스냅샷 {len(fleet)}대 중 즉시정비 {len(now)}대 + 앞당김 검토 {len(pull)}대")
print()
print("    만든 파일 (", OUT_SHOW, ")")
for name in sorted(os.listdir(OUT)):
    print("      ", name)
print("=" * 60)
# =====================================================================
#  22단원 끝 - 다음은 23_git_협업.md 입니다
# =====================================================================
#  이 파일로 만든 리포트를 팀과 나누려면 코드와 결과를 같이 관리해야 합니다.
#  23 파일에서는 git 으로 여러 사람이 한 저장소에서 일하는 법(브랜치 · Pull Request · 충돌 해결)을
#  터미널에서 직접 해 봅니다.
# =====================================================================
