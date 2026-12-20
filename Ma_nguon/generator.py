import random

from models import (BuoiHoc, GiangVien, LopHocPhan, MonHoc, SinhVien, TaiKhoan, bam_mat_khau)
from services import DangKyService, LoiNghiepVu

MON_MAU = [
    ("IT101", "Nhập môn lập trình", 3, []),
    ("IT102", "Toán rời rạc", 3, []),
    ("IT103", "Kiến trúc máy tính", 3, []),
    ("IT201", "Cấu trúc dữ liệu và giải thuật", 4, ["IT101"]),
    ("IT202", "Lập trình hướng đối tượng", 3, ["IT101"]),
    ("IT203", "Cơ sở dữ liệu", 3, ["IT101"]),
    ("IT204", "Mạng máy tính", 3, ["IT103"]),
    ("IT301", "Lập trình Python", 3, ["IT201"]),
    ("IT302", "Phân tích thiết kế hệ thống", 3, ["IT203"]),
    ("IT303", "Trí tuệ nhân tạo", 3, ["IT201", "IT102"]),
]
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Võ", "Đặng", "Bùi", "Đỗ", "Huỳnh"]
DEM = ["Văn", "Minh", "Quốc", "Thanh", "Ngọc", "Hoàng", "Gia", "Anh"]
TEN = ["Hùng", "Thái", "An", "Bình", "Cường", "Dũng", "Hà", "Khoa", "Lan", "Linh",
       "Nam", "Phúc", "Quân", "Trang", "Tuấn", "Vy"]
CA_HOC = [(1, 3), (4, 6), (7, 9), (10, 12)]
SO_GV = 6
SO_SV = 20


def _ten_ngau_nhien():
    return f"{random.choice(HO)} {random.choice(DEM)} {random.choice(TEN)}"


def _phong_ngau_nhien():
    return f"{random.choice('ABC')}{random.randint(1, 4)}0{random.randint(1, 9)}"


def _buoi_hoc_ngau_nhien():
    so_buoi = random.choice([1, 2])
    cac_thu = random.sample(range(2, 8), so_buoi)
    buoi = []
    for thu in cac_thu:
        bd, kt = random.choice(CA_HOC)
        buoi.append(BuoiHoc(thu, bd, kt, _phong_ngau_nhien()))
    return buoi


def tao_lop_ngau_nhien(kho, ma_mon):
    if ma_mon not in kho.mon_hoc:
        raise LoiNghiepVu("Môn học không tồn tại.")
    if not kho.giang_vien:
        raise LoiNghiepVu("Chưa có giảng viên để phân công.")
    stt = 1
    while f"{ma_mon}_{stt:02d}" in kho.lop:
        stt += 1
    ma_lop = f"{ma_mon}_{stt:02d}"
    lop = LopHocPhan(ma_lop, ma_mon, random.choice(list(kho.giang_vien)),
                     random.choice([30, 35, 40, 45]), _buoi_hoc_ngau_nhien())
    kho.lop[ma_lop] = lop
    return lop


def tao_du_lieu_mau(kho, seed=None, so_sv=SO_SV):
    if seed is not None:
        random.seed(seed)
    kho.xoa_het()

    for ma, ten, tc, tq in MON_MAU:
        kho.mon_hoc[ma] = MonHoc(ma, ten, tc, list(tq))

    for i in range(1, SO_GV + 1):
        ma_gv = f"GV{i:02d}"
        kho.giang_vien[ma_gv] = GiangVien(ma_gv, _ten_ngau_nhien(), "Công nghệ thông tin")

    for i in range(1, so_sv + 1):
        ma_sv = f"SV{i:03d}"
        da_hoc = []
        for ma, _, _, tq in MON_MAU:
            if all(m in da_hoc for m in tq) and random.random() < 0.6:
                da_hoc.append(ma)
        kho.sinh_vien[ma_sv] = SinhVien(ma_sv, _ten_ngau_nhien(), "DHTH16A", da_hoc)

    for ma, _, _, _ in MON_MAU:
        for _ in range(random.randint(2, 3)):
            tao_lop_ngau_nhien(kho, ma)
    kho.lop[f"{MON_MAU[0][0]}_01"].si_so_toi_da = 2

    kho.tai_khoan["admin"] = TaiKhoan("admin", bam_mat_khau("Admin@Demo26"), "quantri", "")
    for ma_sv in kho.sinh_vien:
        kho.tai_khoan[ma_sv] = TaiKhoan(ma_sv, bam_mat_khau("SinhVien@26"), "sinhvien", ma_sv)

    dich_vu = DangKyService(kho, tu_luu=False)
    for ma_sv in kho.sinh_vien:
        for _ in range(random.randint(0, 3)):
            try:
                dich_vu.dang_ky(ma_sv, random.choice(list(kho.lop)))
            except LoiNghiepVu:
                pass
    return kho
