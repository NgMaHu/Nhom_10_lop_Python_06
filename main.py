import tkinter as tk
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

    def _nap_du_lieu(self):
        if not self.kho.co_du_lieu():
            self.sinh_lai_du_lieu()
            return True
        try:
            self.kho.tai()
            return True
        except LoiDuLieu as loi:
            if messagebox.askyesno("Lỗi dữ liệu", f"{loi}\n\nSinh lại dữ liệu mẫu (dữ liệu cũ sẽ bị ghi đè)?"):
                self.sinh_lai_du_lieu()
                return True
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
        self._doi_man_hinh(DangNhapFrame(self, self))

    def sau_dang_nhap(self, tai_khoan):
        if tai_khoan.vai_tro == "quantri":
            self._doi_man_hinh(QuanTriFrame(self, self))
        else:
            self._doi_man_hinh(SinhVienFrame(self, self, tai_khoan.ma_sv))


if __name__ == "__main__":
    UngDung().mainloop()
