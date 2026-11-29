# Hệ thống quản lý đăng ký học phần

Đồ án học phần Lập trình Python (Bộ môn KHDL & TTNT) - Đề tài 3. Ứng dụng Tkinter, lưu dữ liệu JSON.

Nhóm thực hiện: Nguyễn Mạnh Hùng, Lưu Ngọc Thái.

## Chạy ứng dụng

```
python main.py
```

Lần đầu chạy nếu thư mục `data/` chưa đủ file, chương trình tự sinh dữ liệu mẫu.

Tài khoản mẫu:

| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Quản trị | admin | admin123 |
| Sinh viên | SV001 ... SV020 | 123456 |

## Cấu trúc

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

## Kiểm thử

```
python -m unittest discover -s tests -v
```

## Đóng gói .exe

```
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

Sao chép thư mục `data/` cạnh file `.exe` sau khi build.
