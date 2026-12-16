# Hướng dẫn chạy & Trả lời 5 câu hỏi (Slide 9–11)

## 1. Chuẩn bị môi trường

1. **Khởi động Docker Desktop**, sau đó chạy RabbitMQ (theo Slide 8):
   ```powershell
   docker run -d --name rabbit -p 5672:5672 -p 15672:15672 rabbitmq:4-management
   ```
   - Web UI quản trị: `http://localhost:15672` (user: `guest` / pass: `guest`).

2. **Cài thư viện Python**:
   ```powershell
   pip install -r requirements.txt
   ```

---

## 2. Trả lời 5 câu hỏi & Cách chạy lấy ảnh chụp màn hình

### Câu 1: Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?
- **Cách chạy thử**:
  Mở 4 terminal riêng biệt:
  - Terminal 1: `python email_service.py`
  - Terminal 2: `python hoc_phi.py --reset`
  - Terminal 3: `python thoi_khoa_bieu.py`
  - Terminal 4: `python dang_ky.py --student SV001 --course IT001 --credits 3`
- **Trả lời**:
  **Có.** Cả 3 chương trình (`Email`, `Học phí`, `Thời khóa biểu`) đều nhận được cùng một thông báo đăng ký môn `IT001`. Lý do là `dang_ky.py` gửi thông báo vào **fanout exchange** (`dang_ky_exchange`), và mỗi subscriber có một **queue riêng** (`email_queue`, `hoc_phi_queue`, `tkb_queue`) đã được bind vào exchange đó nên broker sao chép message ra cả 3 queue.
- *(Chụp ảnh màn hình 4 terminal cùng lúc làm bằng chứng.)*

---

### Câu 2: Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?
- **Cách chạy thử**:
  Tắt 3 subscriber cũ rồi chạy lại với cờ `--shared-queue`:
  - Terminal 1: `python email_service.py --shared-queue`
  - Terminal 2: `python hoc_phi.py --shared-queue --reset`
  - Terminal 3: `python thoi_khoa_bieu.py --shared-queue`
  - Terminal 4: `python dang_ky.py --student SV001 --course IT001 --credits 3` (thử gửi thêm 2–3 môn nữa)
- **Trả lời**:
  Mỗi thông báo **chỉ có đúng 1 trong 3 chương trình nhận được** (RabbitMQ phân phối luân phiên kiểu *round-robin*, còn gọi là mô hình *Competing Consumers / Work Queue*), hai chương trình còn lại không nhận được gì. Vì trong RabbitMQ, mỗi message trong một queue chỉ được giao và `ack` bởi một consumer duy nhất — một khi consumer đó xử lý xong và `ack`, broker sẽ xóa message khỏi queue.
- *(Chụp ảnh màn hình thấy mỗi lần gửi chỉ có 1 terminal in ra kết quả.)*

---

### Câu 3: Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?
- **Cách chạy thử (Trường hợp bị mất — dùng queue tạm)**:
  1. Chạy `python hoc_phi.py --temp-queue --reset`, sau đó bấm `Ctrl+C` để **tắt** `hoc_phi.py`.
  2. Chạy `python dang_ky.py --batch` để đăng ký 5 môn.
  3. Bật lại `python hoc_phi.py --temp-queue`: **Học phí không nhận được môn nào (mất cả 5)**.
- **Cách chạy thử (Sau khi sửa — dùng queue durable có tên cố định + persistent message + manual ack)**:
  1. Chạy `python hoc_phi.py --reset` một lần để khai báo và bind queue bền vững `hoc_phi_queue` (`durable=True`), sau đó bấm `Ctrl+C` để **tắt** `hoc_phi.py`.
  2. Chạy `python dang_ky.py --batch` để đăng ký 5 môn (mặc định `dang_ky.py` gửi `delivery_mode=2` / persistent).
  3. Bật lại `python hoc_phi.py`: **Học phí nhận đủ cả 5 thông báo** và cộng đủ tổng tiền!
- **Trả lời**:
  Nếu dùng queue tạm (`exclusive=True` / `auto_delete=True`) hoặc queue chưa từng được tạo/bind trước đó, khi tắt `Học phí` thì queue không tồn tại trên broker nên 5 message gửi tới fanout exchange sẽ bị bỏ qua và **mất hoàn toàn**.
  **Cách sửa**:
  1. Khai báo queue có **tên cố định** và **`durable=True`** (`hoc_phi_queue`), bind vào exchange trước khi tắt consumer để queue vẫn tồn tại và giữ message khi consumer offline (và giữ được metadata khi RabbitMQ restart).
  2. Publisher đặt **`delivery_mode=2` (persistent)** cho message để broker ghi message xuống đĩa.
  3. Subscriber dùng **manual ack (`auto_ack=False`)**, chỉ gọi `basic_ack` sau khi đã xử lý xong để tránh mất message nếu chương trình bị crash giữa chừng.
- *(Chụp ảnh màn hình cả 2 lần: lúc dùng `--temp-queue` bị mất và lúc dùng queue durable nhận đủ 5 môn.)*

---

### Câu 4: Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?
- **Cách chạy thử**:
  Giữ nguyên `dang_ky.py` (không sửa bất kỳ dòng nào), mở thêm Terminal mới chạy:
  - `python thong_ke_si_so.py`
  Sau đó chạy `python dang_ky.py --student SV002 --course IT001 --credits 3`.
- **Trả lời**:
  **Không.** Chương trình `Đăng ký` chỉ biết gửi sự kiện lên fanout exchange `dang_ky_exchange`, hoàn toàn không biết có bao nhiêu subscriber đang lắng nghe. Khi thêm `thong_ke_si_so.py`, chỉ cần tạo một queue riêng (`thong_ke_queue`) và bind vào `dang_ky_exchange` là tự động nhận được toàn bộ sự kiện đăng ký môn mới.
- *(Chụp ảnh màn hình terminal `thong_ke_si_so.py` nhận thông báo mà `dang_ky.py` không hề thay đổi.)*

---

### Câu 5: Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?
- **Cách chạy thử (Lúc chưa sửa)**:
  1. Chạy `python hoc_phi.py --reset`
  2. Chạy `python dang_ky.py --student SV001 --course IT001 --credits 3`
  3. Chạy `python dang_ky.py --resend` (gửi lại đúng thông báo cũ có cùng `message_id`).
  -> Thấy tổng tiền bị **cộng 2 lần** (3,000,000 VNĐ thay vì 1,500,000 VNĐ).
- **Cách chạy thử (Sau khi sửa với `--idempotent`)**:
  1. Chạy `python hoc_phi.py --reset --idempotent`
  2. Chạy `python dang_ky.py --student SV001 --course IT001 --credits 3`
  3. Chạy `python dang_ky.py --resend`
  -> Thấy `Học phí` phát hiện trùng `message_id`, **bỏ qua không cộng lại**, tổng tiền giữ nguyên 1,500,000 VNĐ.
- **Trả lời**:
  **Có**, nếu subscriber xử lý thuần túy thì khi một thông báo bị gửi 2 lần (do lỗi mạng, retry, hoặc cơ chế giao *"ít nhất một lần"*), học phí sẽ bị cộng 2 lần.
  **Cách sửa**: Làm cho subscriber **idempotent** (xử lý trùng vẫn ra một kết quả) bằng cách dựa vào `message_id` (mã riêng của thông báo): lưu lại danh sách các `message_id` đã xử lý (trong bộ nhớ/CSDL/file `hoc_phi_state.json`), trước khi cộng tiền thì kiểm tra nếu `message_id` đã tồn tại thì bỏ qua việc cộng tiền và chỉ gửi `basic_ack` để xóa message khỏi queue.
- *(Chụp ảnh màn hình cả 2 trường hợp: chưa bật `--idempotent` bị cộng 2 lần và đã bật `--idempotent` bỏ qua thông báo trùng.)*
