"""문제 JSON 검증: 풀이를 실제로 돌려 expected_output 과 같은지 확인한다.

사용법:  python verify.py            (problems 폴더 전체)
         python verify.py unit_05    (파일 이름 일부로 고르기)
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["id", "type", "title", "concepts", "situation", "setup_code", "starter_code",
          "expected_output", "hints", "solution_code", "explanation", "pitfall"]
TYPES = {"steps", "fix", "compose"}
BANNED = ["read_csv(\"", "read_csv('", "open(", "input(", "plt.show", "savefig"]


def norm(text):
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def run(code):
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "p.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        r = subprocess.run([sys.executable, "-W", "ignore", path], cwd=tmp, env=env,
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
    return r.returncode, r.stdout, r.stderr


def main():
    key = sys.argv[1] if len(sys.argv) > 1 else ""
    files = sorted(f for f in glob.glob(os.path.join(HERE, "problems", "unit_*.json")) if key in f)
    bad = 0
    total = 0
    for path in files:
        name = os.path.basename(path)
        try:
            unit = json.load(open(path, encoding="utf-8"))
        except Exception as e:
            print(f"[실패] {name}: JSON 을 못 읽음 - {e}")
            bad += 1
            continue
        probs = unit.get("problems", [])
        if len(probs) != 5:
            print(f"[실패] {name}: 문제가 {len(probs)}개 (5개여야 함)")
            bad += 1
        kinds = {p.get("type") for p in probs}
        if not TYPES <= kinds:
            print(f"[실패] {name}: 유형 {sorted(TYPES - kinds)} 이 없음")
            bad += 1
        for p in probs:
            total += 1
            pid = p.get("id", "?")
            errs = [f"필드 없음: {k}" for k in FIELDS if k not in p or p[k] in ("", [], None)]
            if p.get("type") not in TYPES:
                errs.append(f"type 이 {sorted(TYPES)} 중 하나가 아님")
            if len(p.get("hints", [])) != 3:
                errs.append("hints 는 3개")
            src = p.get("setup_code", "") + p.get("starter_code", "") + p.get("solution_code", "")
            errs += [f"쓰면 안 되는 코드: {b}" for b in BANNED if b in src]
            if not errs:
                code, out, err = run(p["setup_code"] + "\n" + p["solution_code"])
                if code != 0:
                    errs.append("풀이 실행 오류: " + err.strip().splitlines()[-1])
                elif norm(out) != norm(p["expected_output"]):
                    errs.append("풀이 출력이 expected_output 과 다름\n--- 실제 ---\n" + norm(out)
                                + "\n--- 기대 ---\n" + norm(p["expected_output"]))
                code2, out2, _ = run(p["setup_code"] + "\n" + p["starter_code"])
                if code2 == 0 and norm(out2) == norm(p["expected_output"]):
                    errs.append("starter_code 만으로 이미 정답이 나옴")
            if errs:
                bad += 1
                print(f"[실패] {pid}")
                for e in errs:
                    print("   -", e)
            else:
                print(f"[통과] {pid}  {p['type']:<7} {p['title']}")
    print(f"\n파일 {len(files)}개 / 문제 {total}개 / 실패 {bad}건")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
