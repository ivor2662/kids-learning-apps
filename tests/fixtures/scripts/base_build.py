"""建置某個 commit 的 App（預設 9dcf568，也就是目前發布中的版本），供 Fixture 產生與回歸基準使用。
輸出到 test-output/base-<commit>/dist/。不改動工作目錄的任何檔案。"""
import pathlib, shutil, subprocess, sys, tarfile, io

ROOT = pathlib.Path(__file__).resolve().parents[3]
BASE_COMMIT = "9dcf568"

def build_base(commit: str = BASE_COMMIT) -> pathlib.Path:
    out = ROOT / "test-output" / f"base-{commit}"
    dist = out / "dist"
    if (dist / "guoyu-nanyi3.html").exists():
        return dist
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    data = subprocess.run(["git", "archive", commit], cwd=ROOT, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(data)).extractall(out)
    font = ROOT / "fonts" / "TW-Kai.ttf"
    if not font.exists():
        sys.exit("缺少 fonts/TW-Kai.ttf，請先執行 scripts/fetch-font.sh")
    (out / "fonts").mkdir(exist_ok=True)
    shutil.copy(font, out / "fonts" / "TW-Kai.ttf")
    subprocess.run([sys.executable, "scripts/build.py"], cwd=out, check=True, capture_output=True)
    return dist

if __name__ == "__main__":
    print(build_base(sys.argv[1] if len(sys.argv) > 1 else BASE_COMMIT))
