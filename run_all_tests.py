"""Script tự động chạy kiểm chứng cả 5 câu hỏi (Slide 10) và ghi kết quả."""

import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PYTHON = sys.executable


def run_pub(*args: str) -> str:
    res = subprocess.run(
        [PYTHON, "dang_ky.py", *args],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return res.stdout.strip()


def start_sub(script: str, *args: str) -> subprocess.Popen:
    return subprocess.Popen(
        [PYTHON, "-u", script, *args],
        cwd=BASE_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
    )


def stop_sub(proc: subprocess.Popen) -> str:
    proc.terminate()
    try:
        out, _ = proc.communicate(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
    return out.strip()


def reset_files() -> None:
    for name in ("sent_messages.json", "hoc_phi_state.json"):
        p = BASE_DIR / name
        if p.exists():
            p.unlink()


def wait_ready(seconds: float = 2.0) -> None:
    time.sleep(seconds)


def main() -> None:
    reset_files()
    sections: list[str] = []

    # --- CÂU 1 ---
    print("=== Đang chạy Câu 1 ===")
    e = start_sub("email_service.py")
    h = start_sub("hoc_phi.py", "--reset")
    t = start_sub("thoi_khoa_bieu.py")
    wait_ready(2.5)
    pub1 = run_pub("--student", "SV001", "--course", "IT001", "--credits", "3")
    wait_ready(1.5)
    out1 = (
        f"## Câu 1\n**Publisher:**\n```\n{pub1}\n```\n"
        f"**Email:**\n```\n{stop_sub(e)}\n```\n"
        f"**Học phí:**\n```\n{stop_sub(h)}\n```\n"
        f"**Thời khóa biểu:**\n```\n{stop_sub(t)}\n```\n"
    )
    sections.append(out1)

    # --- CÂU 2 ---
    print("=== Đang chạy Câu 2 ===")
    e = start_sub("email_service.py", "--shared-queue")
    h = start_sub("hoc_phi.py", "--shared-queue", "--reset")
    t = start_sub("thoi_khoa_bieu.py", "--shared-queue")
    wait_ready(2.5)
    pub2 = "\n".join([
        run_pub("--student", "SV001", "--course", "IT101", "--credits", "3"),
        run_pub("--student", "SV001", "--course", "IT102", "--credits", "3"),
        run_pub("--student", "SV001", "--course", "IT103", "--credits", "3"),
    ])
    wait_ready(1.5)
    out2 = (
        f"## Câu 2 (Shared Queue)\n**Publisher (gửi 3 môn):**\n```\n{pub2}\n```\n"
        f"**Email:**\n```\n{stop_sub(e)}\n```\n"
        f"**Học phí:**\n```\n{stop_sub(h)}\n```\n"
        f"**Thời khóa biểu:**\n```\n{stop_sub(t)}\n```\n"
    )
    sections.append(out2)

    # --- CÂU 3 ---
    print("=== Đang chạy Câu 3 ===")
    # 3a: temp queue
    h_temp = start_sub("hoc_phi.py", "--temp-queue", "--reset")
    wait_ready(2.0)
    h_temp_before = stop_sub(h_temp)
    pub3a = run_pub("--batch")
    h_temp2 = start_sub("hoc_phi.py", "--temp-queue")
    wait_ready(2.0)
    h_temp_after = stop_sub(h_temp2)

    # 3b: durable queue
    h_dur = start_sub("hoc_phi.py", "--reset")
    wait_ready(2.0)
    stop_sub(h_dur)
    pub3b = run_pub("--batch")
    h_dur2 = start_sub("hoc_phi.py")
    wait_ready(2.5)
    h_dur_after = stop_sub(h_dur2)

    out3 = (
        f"## Câu 3\n**3a. Queue tạm (`--temp-queue`) — bị mất cả 5 môn:**\n```\n{h_temp_after}\n```\n"
        f"**3b. Queue bền vững (`durable=True`, persistent, manual ack) — nhận đủ 5 môn:**\n```\n{h_dur_after}\n```\n"
    )
    sections.append(out3)

    # --- CÂU 4 ---
    print("=== Đang chạy Câu 4 ===")
    s = start_sub("thong_ke_si_so.py")
    wait_ready(2.0)
    pub4 = run_pub("--student", "SV002", "--course", "IT001", "--credits", "3")
    wait_ready(1.5)
    out4 = (
        f"## Câu 4 (Thêm Thống kê sĩ số, không sửa dang_ky.py)\n"
        f"**Publisher:**\n```\n{pub4}\n```\n"
        f"**Thống kê sĩ số:**\n```\n{stop_sub(s)}\n```\n"
    )
    sections.append(out4)

    # --- CÂU 5 ---
    print("=== Đang chạy Câu 5 ===")
    # 5a: chưa idempotent
    h5a = start_sub("hoc_phi.py", "--reset")
    wait_ready(2.0)
    p5a_1 = run_pub("--student", "SV003", "--course", "IT501", "--credits", "3")
    p5a_2 = run_pub("--resend")
    wait_ready(1.5)
    out5a = stop_sub(h5a)

    # 5b: đã idempotent
    h5b = start_sub("hoc_phi.py", "--reset", "--idempotent")
    wait_ready(2.0)
    p5b_1 = run_pub("--student", "SV003", "--course", "IT502", "--credits", "3")
    p5b_2 = run_pub("--resend")
    wait_ready(1.5)
    out5b = stop_sub(h5b)

    out5 = (
        f"## Câu 5 (Gửi lại thông báo cũ)\n"
        f"**5a. Chưa bật `--idempotent` (bị cộng 2 lần):**\n```\n{out5a}\n```\n"
        f"**5b. Đã bật `--idempotent` (bỏ qua thông báo trùng):**\n```\n{out5b}\n```\n"
    )
    sections.append(out5)

    result_path = BASE_DIR / "ket_qua_chay_thu.md"
    result_path.write_text("# Kết quả chạy thử nghiệm thực tế (5 câu hỏi)\n\n" + "\n".join(sections), encoding="utf-8")
    print(f"Đã lưu kết quả vào {result_path}")


if __name__ == "__main__":
    main()
