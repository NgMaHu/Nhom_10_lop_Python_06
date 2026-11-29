import csv

from services import DangKyService


def xuat_tkb_csv(kho, ma_sv, duong_dan):
    dich_vu = DangKyService(kho, tu_luu=False)
    with open(duong_dan, "w", newline="", encoding="utf-8-sig") as f:
        ghi = csv.writer(f)
        ghi.writerow(["Mã lớp", "Môn học", "Giảng viên", "Thứ", "Tiết bắt đầu", "Tiết kết thúc", "Phòng"])
        for lop in dich_vu.lop_da_dang_ky(ma_sv):
            mon = kho.mon_hoc.get(lop.ma_mon)
            gv = kho.giang_vien.get(lop.ma_gv)
            for b in lop.buoi_hoc:
                ghi.writerow([lop.ma_lop, mon.ten_mon if mon else lop.ma_mon,
                              gv.ho_ten if gv else lop.ma_gv, b.thu, b.tiet_bd, b.tiet_kt, b.phong])


def xuat_tkb_anh(canvas, duong_dan):
    canvas.postscript(file=duong_dan, colormode="color")
