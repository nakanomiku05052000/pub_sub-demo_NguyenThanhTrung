# Kết quả chạy thử nghiệm thực tế (5 câu hỏi)

## Câu 1
**Publisher:**
```
[Đăng ký] Đã gửi thông báo: {'message_id': 'MSG-17AB1991', 'student_id': 'SV001', 'course_id': 'IT001', 'credits': 3}
```
**Email:**
```
[Email] Đang chờ thông báo trên queue='email_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Email] Đã gửi email cho SV SV001 xác nhận đăng ký môn IT001 (3 tín chỉ) [msg_id=MSG-17AB1991]
```
**Học phí:**
```
[Học phí] Đang chờ thông báo trên queue='hoc_phi_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Học phí] SV SV001 - Môn IT001 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 1,500,000 VNĐ [msg_id=MSG-17AB1991]
```
**Thời khóa biểu:**
```
[Thời khóa biểu] Đang chờ thông báo trên queue='tkb_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Thời khóa biểu] Đã thêm môn IT001 cho SV SV001 [msg_id=MSG-17AB1991]. Danh sách môn hiện tại: ['IT001 (3 TC)']
```

## Câu 2 (Shared Queue)
**Publisher (gửi 3 môn):**
```
[Đăng ký] Đã gửi thông báo: {'message_id': 'MSG-60BA4591', 'student_id': 'SV001', 'course_id': 'IT101', 'credits': 3}
[Đăng ký] Đã gửi thông báo: {'message_id': 'MSG-859CCA6B', 'student_id': 'SV001', 'course_id': 'IT102', 'credits': 3}
[Đăng ký] Đã gửi thông báo: {'message_id': 'MSG-CBBAF011', 'student_id': 'SV001', 'course_id': 'IT103', 'credits': 3}
```
**Email:**
```
[Email] Đang chờ thông báo trên queue='shared_dang_ky_queue' (temp=False, shared=True)... Nhấn Ctrl+C để thoát.
[Email] Đã gửi email cho SV SV001 xác nhận đăng ký môn IT101 (3 tín chỉ) [msg_id=MSG-60BA4591]
```
**Học phí:**
```
[Học phí] Đã reset tổng tiền về 0.
[Học phí] Đang chờ thông báo trên queue='shared_dang_ky_queue' (temp=False, shared=True)... Nhấn Ctrl+C để thoát.
[Học phí] SV SV001 - Môn IT102 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 1,500,000 VNĐ [msg_id=MSG-859CCA6B]
```
**Thời khóa biểu:**
```
[Thời khóa biểu] Đang chờ thông báo trên queue='shared_dang_ky_queue' (temp=False, shared=True)... Nhấn Ctrl+C để thoát.
[Thời khóa biểu] Đã thêm môn IT103 cho SV SV001 [msg_id=MSG-CBBAF011]. Danh sách môn hiện tại: ['IT103 (3 TC)']
```

## Câu 3
**3a. Queue tạm (`--temp-queue`) — bị mất cả 5 môn:**
```
[Học phí] Đang chờ thông báo trên queue='amq.gen-e0pU1W_iSWGO-pGcSF2k9g' (temp=True, shared=False)... Nhấn Ctrl+C để thoát.
```
**3b. Queue bền vững (`durable=True`, persistent, manual ack) — nhận đủ 5 môn:**
```
[Học phí] Đang chờ thông báo trên queue='hoc_phi_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Học phí] SV SV001 - Môn IT001 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 13,500,000 VNĐ [msg_id=MSG-51AAB39E]
[Học phí] SV SV001 - Môn IT002 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 15,000,000 VNĐ [msg_id=MSG-672194BB]
[Học phí] SV SV001 - Môn IT003 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 16,500,000 VNĐ [msg_id=MSG-EFF1A833]
[Học phí] SV SV001 - Môn IT004 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 18,000,000 VNĐ [msg_id=MSG-CA85C474]
[Học phí] SV SV001 - Môn IT005 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 19,500,000 VNĐ [msg_id=MSG-DE3703C6]
```

## Câu 4 (Thêm Thống kê sĩ số, không sửa dang_ky.py)
**Publisher:**
```
[Đăng ký] Đã gửi thông báo: {'message_id': 'MSG-FAB187C7', 'student_id': 'SV002', 'course_id': 'IT001', 'credits': 3}
```
**Thống kê sĩ số:**
```
[Thống kê sĩ số] Đang chờ thông báo trên queue='thong_ke_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Thống kê sĩ số] Môn IT001: 1 SV | Toàn bộ: {'IT001': 1} [msg_id=MSG-FAB187C7]
```

## Câu 5 (Gửi lại thông báo cũ)
**5a. Chưa bật `--idempotent` (bị cộng 2 lần):**
```
[Học phí] Đã reset tổng tiền về 0.
[Học phí] Đang chờ thông báo trên queue='hoc_phi_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Học phí] SV SV002 - Môn IT001 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 1,500,000 VNĐ [msg_id=MSG-FAB187C7]
[Học phí] SV SV003 - Môn IT501 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 3,000,000 VNĐ [msg_id=MSG-7458A97F]
[Học phí] SV SV003 - Môn IT501 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 4,500,000 VNĐ [msg_id=MSG-7458A97F]
```
**5b. Đã bật `--idempotent` (bỏ qua thông báo trùng):**
```
[Học phí] Đã reset tổng tiền về 0.
[Học phí] Đang chờ thông báo trên queue='hoc_phi_queue' (temp=False, shared=False)... Nhấn Ctrl+C để thoát.
[Học phí] SV SV003 - Môn IT502 (3 TC × 500,000 = 1,500,000 VNĐ) => Tổng tiền: 1,500,000 VNĐ [msg_id=MSG-E9B17087]
[Học phí] Bỏ qua thông báo trùng MSG-E9B17087 (môn IT502). Tổng tiền giữ nguyên: 1,500,000 VNĐ
```
