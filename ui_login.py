import tkinter as tk
from tkinter import ttk, messagebox

from services import LoiNghiepVu


class DangNhapFrame(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master, padding=40)
        self.app = app
        khung = ttk.LabelFrame(self, text="Đăng nhập hệ thống đăng ký học phần", padding=24)
        khung.place(relx=0.5, rely=0.4, anchor="center")

        ttk.Label(khung, text="Tên đăng nhập:").grid(row=0, column=0, sticky="e", pady=6)
        self.ten_dn = tk.StringVar()
        o_ten = ttk.Entry(khung, textvariable=self.ten_dn, width=28)
        o_ten.grid(row=0, column=1, pady=6, padx=8)

        ttk.Label(khung, text="Mật khẩu:").grid(row=1, column=0, sticky="e", pady=6)
        self.mat_khau = tk.StringVar()
        o_mk = ttk.Entry(khung, textvariable=self.mat_khau, show="*", width=28)
        o_mk.grid(row=1, column=1, pady=6, padx=8)

        ttk.Button(khung, text="Đăng nhập", command=self.dang_nhap).grid(row=2, column=0, columnspan=2, pady=(12, 4))
        ttk.Label(khung, foreground="#546E7A",
                  text="Quản trị: admin / admin123   |   Sinh viên: SV001 / 123456").grid(row=3, column=0, columnspan=2, pady=(8, 0))

        o_ten.focus_set()
        o_ten.bind("<Return>", lambda e: self.dang_nhap())
        o_mk.bind("<Return>", lambda e: self.dang_nhap())

    def dang_nhap(self):
        try:
            tai_khoan = self.app.xac_thuc.dang_nhap(self.ten_dn.get(), self.mat_khau.get())
        except LoiNghiepVu as loi:
            messagebox.showerror("Đăng nhập thất bại", str(loi))
            return
        self.app.sau_dang_nhap(tai_khoan)
