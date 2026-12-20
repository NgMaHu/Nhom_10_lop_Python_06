from ui_completed import HocPhanHoanThanh
import tkinter as tk
from ui_tools import show_days
from tkinter import ttk, messagebox, filedialog

from export import xuat_tkb_csv, xuat_tkb_anh
from models import THU_TEN
from services import LoiNghiepVu
from ui_timetable import ThoiKhoaBieu

TAT_CA = "Tất cả"


class SinhVienFrame(ttk.Frame):
    def __init__(self, master, app, ma_sv):
        super().__init__(master, padding=8)
        self.app = app
        self.kho = app.kho
        self.ma_sv = ma_sv

        thanh_tren = ttk.Frame(self)
        thanh_tren.pack(fill="x")
        sv = self.kho.sinh_vien.get(ma_sv)
        ttk.Label(thanh_tren, font=("Segoe UI", 11, "bold"),
                  text=f"Sinh viên: {sv.ho_ten if sv else ma_sv} ({ma_sv})").pack(side="left")
        ttk.Button(thanh_tren, text="Đăng xuất", command=app.hien_dang_nhap).pack(side="right")

        self.so_tab = ttk.Notebook(self)
        self.so_tab.pack(fill="both", expand=True, pady=(8, 0))
        self._dung_tab_dang_ky()
        self._dung_tab_tkb()
        self.hoan_thanh = HocPhanHoanThanh(self.so_tab, self.kho, ma_sv)
        self.so_tab.add(self.hoan_thanh, text="Học phần đã hoàn thành")
        self.lam_moi()

    def _dung_tab_dang_ky(self):
        tab = ttk.Frame(self.so_tab, padding=8)
        self.so_tab.add(tab, text="Đăng ký học phần")

        loc = ttk.LabelFrame(tab, text="Tìm lớp học phần", padding=6)
        loc.pack(fill="x")
        ttk.Label(loc, text="Môn:").grid(row=0, column=0, padx=4)
        self.cb_mon = ttk.Combobox(loc, state="readonly", width=34)
        self.cb_mon.grid(row=0, column=1, padx=4)
        ttk.Label(loc, text="Giảng viên:").grid(row=0, column=2, padx=4)
        self.cb_gv = ttk.Combobox(loc, state="readonly", width=24)
        self.cb_gv.grid(row=0, column=3, padx=4)
        ttk.Label(loc, text="Thứ:").grid(row=0, column=4, padx=4)
        self.cb_thu = ttk.Combobox(loc, state="readonly", width=8,
                                   values=[TAT_CA] + list(THU_TEN.values()))
        self.cb_thu.grid(row=0, column=5, padx=4)
        ttk.Button(loc, text="Tìm", command=self.tim).grid(row=0, column=6, padx=8)

        cot = ("ma_lop", "mon", "gv", "lich", "si_so")
        self.tv_lop = ttk.Treeview(tab, columns=cot, show="headings", height=6)
        for c, ten, rong in zip(cot, ("Mã lớp", "Môn học", "Giảng viên", "Lịch học", "Sĩ số"),
                                (90, 220, 160, 300, 70)):
            self.tv_lop.heading(c, text=ten)
            self.tv_lop.column(c, width=rong, anchor="w" if c != "si_so" else "center")
        self.tv_lop.pack(fill="both", expand=True, pady=(8, 4))
        ttk.Button(tab, text="Đăng ký lớp đã chọn", command=self.dang_ky).pack(anchor="e")

        ttk.Label(tab, text="Các lớp đã đăng ký", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        self.tv_dk = ttk.Treeview(tab, columns=cot[:4], show="headings", height=4)
        for c, ten, rong in zip(cot[:4], ("Mã lớp", "Môn học", "Giảng viên", "Lịch học"), (90, 220, 160, 370)):
            self.tv_dk.heading(c, text=ten)
            self.tv_dk.column(c, width=rong, anchor="w")
        self.tv_dk.pack(fill="both", expand=True)
        duoi = ttk.Frame(tab)
        duoi.pack(fill="x", pady=(4, 0))
        self.lb_tin_chi = ttk.Label(duoi, text="")
        self.lb_tin_chi.pack(side="left")
        ttk.Button(duoi, text="Hủy đăng ký lớp đã chọn", command=self.huy).pack(side="right")

    def _dung_tab_tkb(self):
        tab = ttk.Frame(self.so_tab, padding=8)
        self.so_tab.add(tab, text="Thời khóa biểu tuần")
        self.tkb = ThoiKhoaBieu(tab)
        self.tkb.pack(anchor="nw")
        nut = ttk.Frame(tab)
        nut.pack(anchor="w", pady=8)
        ttk.Button(nut, text="Xuất CSV", command=self.xuat_csv).pack(side="left", padx=(0, 8))
        ttk.Button(nut, text="Ngày lễ trùng thứ học", command=lambda: show_days(self)).pack(side="left", padx=8)
        ttk.Button(nut, text="PostScript (.ps)", command=self.xuat_anh).pack(side="left")

    def _nap_combobox(self):
        self.ma_theo_mon = {TAT_CA: ""}
        gia_tri_mon = [TAT_CA]
        for ma, mon in sorted(self.kho.mon_hoc.items()):
            nhan = f"{ma} - {mon.ten_mon}"
            self.ma_theo_mon[nhan] = ma
            gia_tri_mon.append(nhan)
        self.cb_mon["values"] = gia_tri_mon
        self.ma_theo_gv = {TAT_CA: ""}
        gia_tri_gv = [TAT_CA]
        for ma, gv in sorted(self.kho.giang_vien.items()):
            nhan = f"{ma} - {gv.ho_ten}"
            self.ma_theo_gv[nhan] = ma
            gia_tri_gv.append(nhan)
        self.cb_gv["values"] = gia_tri_gv
        for cb in (self.cb_mon, self.cb_gv, self.cb_thu):
            if not cb.get():
                cb.current(0)

    def lam_moi(self):
        self._nap_combobox()
        self.tim()
        self._nap_da_dang_ky()
        self.hoan_thanh.lam_moi()
        self.ve_tkb()

    def _mo_ta_lop(self, lop):
        mon = self.kho.mon_hoc.get(lop.ma_mon)
        gv = self.kho.giang_vien.get(lop.ma_gv)
        return (lop.ma_lop, mon.ten_mon if mon else lop.ma_mon, gv.ho_ten if gv else lop.ma_gv, lop.mo_ta_lich())

    def tim(self):
        ma_mon = self.ma_theo_mon.get(self.cb_mon.get(), "")
        ma_gv = self.ma_theo_gv.get(self.cb_gv.get(), "")
        thu = None
        for so, ten in THU_TEN.items():
            if ten == self.cb_thu.get():
                thu = so
        self.tv_lop.delete(*self.tv_lop.get_children())
        for lop in self.app.tim_kiem.tim_lop(ma_mon, ma_gv, thu):
            si_so = f"{self.app.dk.si_so_hien_tai(lop.ma_lop)}/{lop.si_so_toi_da}"
            self.tv_lop.insert("", "end", iid=lop.ma_lop, values=self._mo_ta_lop(lop) + (si_so,))

    def _nap_da_dang_ky(self):
        self.tv_dk.delete(*self.tv_dk.get_children())
        for lop in self.app.dk.lop_da_dang_ky(self.ma_sv):
            self.tv_dk.insert("", "end", iid=lop.ma_lop, values=self._mo_ta_lop(lop))
        self.lb_tin_chi.config(text=f"Tổng số tín chỉ đã đăng ký: {self.app.dk.tong_tin_chi(self.ma_sv)}")

    def ve_tkb(self):
        ten_mon = {ma: m.ten_mon for ma, m in self.kho.mon_hoc.items()}
        self.tkb.ve(self.app.dk.lop_da_dang_ky(self.ma_sv), ten_mon)

    def dang_ky(self):
        chon = self.tv_lop.selection()
        if not chon:
            messagebox.showwarning("Đăng ký", "Hãy chọn một lớp trong danh sách.")
            return
        try:
            self.app.dk.dang_ky(self.ma_sv, chon[0])
        except LoiNghiepVu as loi:
            messagebox.showerror("Không thể đăng ký", str(loi))
            return
        messagebox.showinfo("Đăng ký", f"Đăng ký lớp {chon[0]} thành công.")
        self.lam_moi()

    def huy(self):
        chon = self.tv_dk.selection()
        if not chon:
            messagebox.showwarning("Hủy đăng ký", "Hãy chọn một lớp đã đăng ký.")
            return
        if not messagebox.askyesno("Hủy đăng ký", f"Hủy đăng ký lớp {chon[0]}?"):
            return
        try:
            self.app.dk.huy(self.ma_sv, chon[0])
        except LoiNghiepVu as loi:
            messagebox.showerror("Hủy đăng ký", str(loi))
            return
        self.lam_moi()

    def xuat_csv(self):
        duong_dan = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                                 initialfile=f"tkb_{self.ma_sv}.csv")
        if duong_dan:
            try:
                xuat_tkb_csv(self.kho, self.ma_sv, duong_dan)
                messagebox.showinfo("Xuất thời khóa biểu", "Đã xuất file CSV.")
            except OSError as loi:
                messagebox.showerror("Xuất thời khóa biểu", f"Không ghi được file: {loi}")

    def xuat_anh(self):
        duong_dan = filedialog.asksaveasfilename(defaultextension=".ps", filetypes=[("PostScript", "*.ps")],
                                                 initialfile=f"tkb_{self.ma_sv}.ps")
        if duong_dan:
            try:
                xuat_tkb_anh(self.tkb, duong_dan)
                messagebox.showinfo("Xuất thời khóa biểu", "Đã xuất file ảnh PostScript.")
            except (OSError, tk.TclError) as loi:
                messagebox.showerror("Xuất thời khóa biểu", f"Không xuất được ảnh: {loi}")
