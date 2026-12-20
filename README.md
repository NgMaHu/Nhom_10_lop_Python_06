# Hệ thống quản lý đăng ký học phần • Nhóm 10

ĐĂNG KÝ HỌC PHẦN | Nhóm 10 • Python 06

1. Khởi động
Giải nén toàn bộ ZIP vào thư mục có quyền ghi. Mở Ban_chay/DangKyHocPhan.exe trên Windows 64 bit. Luôn giữ thư mục data cạnh EXE. Không cần cài Python cho bản này. Không chạy đồng thời hai phiên dùng chung dữ liệu.
Nếu chạy từ Ma_nguon, dùng Python 3.10+ có Tkinter và gõ python main.py. Đã thử với Python 3.14.4. Hai bản có thư mục data riêng.

2. Tài khoản mẫu
Quản trị     admin     Admin@Demo26
Sinh viên    SV001 đến SV020     SinhVien@26
Các mật khẩu này chỉ dành cho bộ dữ liệu mẫu mới. Đổi mật khẩu ở thanh menu sau đăng nhập.

3. Demo
• Đăng nhập admin. Trong Môn học, nhập mã mới như IT401, tên, tín chỉ và mã tiên quyết cách nhau bằng dấu phẩy nếu có. Thêm môn. Để sửa, chọn dòng và giữ nguyên mã.
• Trong Lớp học phần, chọn môn và giảng viên, nhập mã lớp IT401_01, sĩ số 30 và lịch 2-1-3-A101; 5-4-6-B202. Lịch trên gồm thứ Hai tiết 1–3 và thứ Năm tiết 4–6. Có thể sinh lớp ngẫu nhiên sau khi chọn môn. Xóa lớp sẽ xóa cả các đăng ký liên quan.
• Mở Tạo tài khoản sinh viên, nhập SV021, họ tên và mật khẩu từ 8 đến 128 ký tự hai lần. Đăng xuất rồi dùng tài khoản vừa tạo. Lọc theo môn, giảng viên hoặc thứ. Chọn lớp, đăng ký và xem thời khóa biểu tuần. Thử đăng ký lại để xem cảnh báo. Xuất CSV để mở bằng Excel. Muốn hủy, chọn dòng ở bảng dưới và xác nhận.
• Vào admin để kiểm tra thống kê. Chọn Cập nhật lịch lễ từ API và nhập năm. Năm mới thay bộ lịch đã lưu sau khi tải thành công. Sinh viên mở Ngày lễ trùng thứ học trong thời khóa biểu. Chỉ so sánh thứ vì chưa có ngày bắt đầu và kết thúc học kỳ. Nguồn tham khảo có thể thiếu ngày nghỉ, không tự động hủy buổi học.
• Nguồn https://date.nager.at/api/v3/PublicHolidays/2026/VN (thay 2026 bằng năm cần tải). Không gửi thông tin sinh viên. Chỉ cần mạng khi cập nhật.

4. Dữ liệu
Mỗi lần lưu, ứng dụng sao lưu sáu file nghiệp vụ vào data/backup. Để khôi phục, đóng chương trình, sao chép data ra nơi khác rồi chép đủ sáu file từ cùng một thư mục save-* gần nhất còn tốt vào data. Lịch lễ lưu riêng trong ngayle.json. Nếu chưa có bản sao, lấy lại bộ mẫu từ ZIP. Khi không có cả sáu file, ứng dụng tự tạo mẫu. Nút Sinh lại dữ liệu mẫu sẽ thay dữ liệu hiện tại, kể cả tài khoản mới, sau khi xác nhận.

5. Kiểm tra và đóng gói từ Ma_nguon
python -m unittest discover -s tests -v
python main.py --self-test
python -m pip install pyinstaller==6.22.3
python -m PyInstaller --onefile --windowed --name DangKyHocPhan main.py
Chép data cạnh EXE trong dist. Với bộ mẫu ban đầu, chạy DangKyHocPhan.exe --self-test rồi xem smoke.log cạnh EXE. Phép thử dùng bản sao tạm và cần mật khẩu mẫu. Sau khi đổi mật khẩu hãy dùng thư mục giải nén riêng để kiểm tra.



## Cấu trúc ban đầu


| File | Vai trò | Phụ trách |
|---|---|---|
| `models.py` | Các lớp SinhVien, MonHoc, GiangVien, LopHocPhan, BuoiHoc, DangKy, TaiKhoan | Hùng |
| `storage.py` | Hàm đọc/ghi JSON, lớp KhoDuLieu | Hùng |
| `services.py` | Đăng ký/hủy, kiểm tra sĩ số, trùng lịch, tiên quyết, tìm kiếm, thống kê, quản lý, xác thực | Hùng |
| `generator.py` | Sinh dữ liệu mẫu và lớp ngẫu nhiên bằng random | Hùng |
| `main.py` | Cửa sổ chính, chuyển màn hình | Thái |
| `ui_login.py` | Màn hình đăng nhập, phân quyền | Thái |
| `ui_student.py` | Combobox chọn môn, Treeview lịch học, đăng ký/hủy | Thái |
| `ui_timetable.py` | Canvas vẽ thời khóa biểu tuần | Thái |
| `ui_admin.py` | Quản lý môn, lớp, thống kê đăng ký | Thái |
| `export.py` | Xuất thời khóa biểu CSV và ảnh PostScript | Thái |
| `tests/test_services.py` | Kiểm thử các nhánh nghiệp vụ | Hùng |
| `data/*.json` | Dữ liệu JSON mẫu | Hùng |


Các module bổ sung gồm ui_tools.py, holidays.py, smoke.py và tests/test_new.py.
