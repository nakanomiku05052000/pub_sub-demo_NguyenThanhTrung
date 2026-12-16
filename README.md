# Bonus: Publisher–Subscriber với RabbitMQ

**Sinh viên:** Nguyễn Thành Trung  
**Công nghệ:** Python 3.12, `pika`, RabbitMQ (`rabbitmq:4-management` trên Docker)

---

## 1. Cấu trúc chương trình (Slide 9)

- `dang_ky.py` (**Đăng ký** — Publisher): gửi thông báo đăng ký môn học (`message_id`, `student_id`, `course_id`, `credits`) lên fanout exchange `dang_ky_exchange`; lưu lịch sử vào `sent_messages.json` để có thể gửi lại thông báo cũ (`--resend`).
- `email_service.py` (**Email** — Subscriber): nhận thông báo và in `"Đã gửi email cho SV..."`.
- `hoc_phi.py` (**Học phí** — Subscriber): cộng `số tín chỉ × 500,000 VNĐ` và in tổng tiền; hỗ trợ `--idempotent` để chống cộng trùng theo `message_id`.
- `thoi_khoa_bieu.py` (**Thời khóa biểu** — Subscriber): thêm môn học và in danh sách môn.
- `thong_ke_si_so.py` (**Thống kê sĩ số** — Subscriber mở rộng cho Câu 4): đếm sĩ số từng môn mà không cần sửa `dang_ky.py`.
- `run_all_tests.py`: script tự động chạy lại toàn bộ 5 kịch bản kiểm chứng và xuất kết quả ra `ket_qua_chay_thu.md`.

---

## 2. Hướng dẫn chạy nhanh

1. Khởi động RabbitMQ bằng Docker:
   ```powershell
   docker run -d --name rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
   ```
   *(Web UI: `http://localhost:15672`, user/pass: `guest`/`guest`)*

2. Cài đặt thư viện:
   ```powershell
   pip install -r requirements.txt
   ```

3. Chạy kiểm chứng tự động cả 5 câu hỏi:
   ```powershell
   python run_all_tests.py
   ```

---

## 3. Trả lời 5 câu hỏi & Ảnh chụp bằng chứng (Slide 10)

### Câu 1: Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

**Trả lời:**  
**Có.** Cả 3 chương trình (`Email`, `Học phí`, `Thời khóa biểu`) đều nhận được cùng một thông báo đăng ký môn `IT001`. Lý do là `dang_ky.py` gửi thông báo vào **fanout exchange** (`dang_ky_exchange`), và mỗi subscriber có một **queue riêng** (`email_queue`, `hoc_phi_queue`, `tkb_queue`) đã được bind vào exchange đó nên broker sao chép message ra cả 3 queue.

![Kết quả Câu 1](screenshots/cau_1.png)

---

### Câu 2: Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

**Trả lời:**  
Mỗi thông báo **chỉ có đúng 1 trong 3 chương trình nhận được** (RabbitMQ phân phối luân phiên kiểu *round-robin*, mô hình *Competing Consumers / Work Queue*), hai chương trình còn lại không nhận được gì. Vì trong RabbitMQ, mỗi message trong một queue chỉ được giao và `ack` bởi một consumer duy nhất — khi consumer đó xử lý xong và `ack`, broker sẽ xóa message khỏi queue.

![Kết quả Câu 2](screenshots/cau_2.png)

---

### Câu 3: Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

**Trả lời:**  
Nếu dùng queue tạm (`exclusive=True` / `auto_delete=True`, chạy thử với `--temp-queue`) thì khi tắt `Học phí`, queue bị xóa nên 5 message gửi tới fanout exchange bị bỏ qua và **mất cả 5**.  
**Cách sửa:**
1. Dùng queue có **tên cố định** và **`durable=True`** (`hoc_phi_queue`), bind sẵn vào exchange để queue vẫn tồn tại và giữ message khi consumer tắt (và giữ cấu trúc queue khi broker restart).
2. Publisher đặt **`delivery_mode=2` (persistent)** để broker lưu message xuống đĩa.
3. Subscriber dùng **manual ack (`auto_ack=False`)**, chỉ gửi `basic_ack` sau khi đã xử lý xong.

Khi áp dụng đủ 3 điều trên và bật lại `hoc_phi.py`, chương trình **nhận đủ cả 5 thông báo** (`IT001`–`IT005`).

![Kết quả Câu 3](screenshots/cau_3.png)

---

### Câu 4: Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

**Trả lời:**  
**Không.** Chương trình `Đăng ký` chỉ gửi sự kiện lên fanout exchange `dang_ky_exchange` mà không biết có bao nhiêu subscriber đang lắng nghe. Chỉ cần viết thêm `thong_ke_si_so.py` với một queue riêng (`thong_ke_queue`) bind vào `dang_ky_exchange` là tự động nhận được thông báo mà không sửa dòng nào trong `dang_ky.py`.

![Kết quả Câu 4](screenshots/cau_4.png)

---

### Câu 5: Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?

**Trả lời:**  
**Có**, nếu subscriber xử lý thuần túy thì khi một thông báo bị gửi 2 lần (do retry hoặc cơ chế giao *"ít nhất một lần"*), học phí sẽ bị cộng 2 lần (`MSG-7458A97F` cộng từ 1,500,000 lên 3,000,000 rồi 4,500,000 VNĐ).  
**Cách sửa:** Thiết kế subscriber **idempotent** bằng cách lưu lại các `message_id` đã xử lý (bật cờ `--idempotent` trong `hoc_phi.py`). Khi nhận được `message_id` đã tồn tại trong danh sách đã xử lý, chương trình bỏ qua việc cộng tiền và chỉ gửi `basic_ack` để xóa message khỏi queue.

![Kết quả Câu 5](screenshots/cau_5.png)
