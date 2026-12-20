import tkinter as tk
import os
import ui_tools
from tkinter import messagebox

from generator import tao_du_lieu_mau
from services import (DangKyService, QuanLyService, ThongKeService, TimKiemService, XacThucService)
from storage import KhoDuLieu, LoiDuLieu
from ui_admin import QuanTriFrame
from ui_login import DangNhapFrame
from ui_student import SinhVienFrame


class UngDung(tk.Tk):
    def __init__(self):
        super().__init__()
        self.protocol("WM_DELETE_WINDOW", self.thoat)
        self.title("Hệ thống quản lý đăng ký học phần")
        self.geometry("1020x700")
        self.minsize(900, 640)
        self.kho = KhoDuLieu()
        self.dk = DangKyService(self.kho)
        self.ql = QuanLyService(self.kho)
        self.tim_kiem = TimKiemService(self.kho)
        self.thong_ke = ThongKeService(self.kho)
        self.xac_thuc = XacThucService(self.kho)
        self.man_hinh = None
        if not self._nap_du_lieu():
            self.after(0, self.destroy)
            return
        self.hien_dang_nhap()

    def thoat(self):
        if messagebox.askyesno("Thoát", "Đóng ứng dụng đăng ký học phần?"):
            self.destroy()

    def report_callback_exception(self, kind, error, tb):
        if isinstance(error, (LoiDuLieu, OSError)):
            messagebox.showerror("Không lưu được dữ liệu", f"{error}\nỨng dụng sẽ đóng để tránh ghi tiếp. Kiểm tra data/backup.")
            self.destroy()
        else:
            super().report_callback_exception(kind, error, tb)

    def _nap_du_lieu(self):
        if not self.kho.co_du_lieu():
            if any(os.path.exists(self.kho._duong_dan(k)) for k in self.kho.TEN_FILE):
                messagebox.showerror("Thiếu file", "Dữ liệu không đầy đủ. Khôi phục bộ JSON từ data/backup trước khi mở lại.")
                return False
            try:
                self.sinh_lai_du_lieu()
            except (LoiDuLieu, OSError) as err:
                messagebox.showerror("Khởi tạo", str(err))
                return False
            return True
        try:
            self.kho.tai()
            return True
        except LoiDuLieu as loi:
            messagebox.showerror("Lỗi dữ liệu", f"{loi}\nKiểm tra file hoặc khôi phục từ data/backup.")
            return False

    def sinh_lai_du_lieu(self):
        tao_du_lieu_mau(self.kho)
        self.kho.luu()

    def _doi_man_hinh(self, man_hinh):
        if self.man_hinh is not None:
            self.man_hinh.destroy()
        self.man_hinh = man_hinh
        self.man_hinh.pack(fill="both", expand=True)

    def hien_dang_nhap(self):
        self.config(menu="")
        self.user = None
        self._doi_man_hinh(DangNhapFrame(self, self))

    def sau_dang_nhap(self, tai_khoan):
        self.user = tai_khoan
        ui_tools.menu(self)
        if tai_khoan.vai_tro == "quantri":
            self._doi_man_hinh(QuanTriFrame(self, self))
        else:
            self._doi_man_hinh(SinhVienFrame(self, self, tai_khoan.ma_sv))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--self-test"]:
        from smoke import run
        run(UngDung)
    else:
        UngDung().mainloop()
