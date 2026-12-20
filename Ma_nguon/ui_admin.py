import tkinter as tk
from tkinter import ttk, messagebox

from generator import tao_lop_ngau_nhien
from services import LoiNghiepVu


class QuanTriFrame(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master, padding=8)
        self.app = app
        self.kho = app.kho

        thanh_tren = ttk.Frame(self)
        thanh_tren.pack(fill="x")
        ttk.Label(thanh_tren, text="Quản trị hệ thống", font=("Segoe UI", 11, "bold")).pack(side="left")
        ttk.Button(thanh_tren, text="Đăng xuất", command=app.hien_dang_nhap).pack(side="right")
        ttk.Button(thanh_tren, text="Sinh lại dữ liệu mẫu", command=self.sinh_lai).pack(side="right", padx=8)

        self.so_tab = ttk.Notebook(self)
        self.so_tab.pack(fill="both", expand=True, pady=(8, 0))
        self._dung_tab_mon()
        self._dung_tab_lop()
        self._dung_tab_thong_ke()
        self.lam_moi()

    def _dung_tab_mon(self):
        tab = ttk.Frame(self.so_tab, padding=8)
        self.so_tab.add(tab, text="Môn học")
        cot = ("ma", "ten", "tc", "tq")
        self.tv_mon = ttk.Treeview(tab, columns=cot, show="headings", height=12)
        for c, ten, rong in zip(cot, ("Mã môn", "Tên môn", "Tín chỉ", "Tiên quyết"), (90, 320, 70, 200)):
            self.tv_mon.heading(c, text=ten)
            self.tv_mon.column(c, width=rong, anchor="w")
        self.tv_mon.pack(fill="both", expand=True)
        self.tv_mon.bind("<<TreeviewSelect>>", self._chon_mon)

        form = ttk.LabelFrame(tab, text="Thông tin môn", padding=6)
        form.pack(fill="x", pady=8)
        self.v_ma_mon, self.v_ten_mon = tk.StringVar(), tk.StringVar()
        self.v_tc, self.v_tq = tk.StringVar(value="3"), tk.StringVar()
        for i, (nhan, bien, rong) in enumerate((("Mã môn:", self.v_ma_mon, 10), ("Tên môn:", self.v_ten_mon, 30),
                                                ("Tín chỉ:", self.v_tc, 5), ("Tiên quyết (cách nhau dấu phẩy):", self.v_tq, 20))):
            ttk.Label(form, text=nhan).grid(row=i//2, column=2 * (i%2), padx=4)
            ttk.Entry(form, textvariable=bien, width=rong).grid(row=i//2, column=2 * (i%2) + 1, padx=4)
        nut = ttk.Frame(tab)
        nut.pack(anchor="w")
        ttk.Button(nut, text="Thêm", command=self.them_mon).pack(side="left", padx=4)
        ttk.Button(nut, text="Sửa", command=self.sua_mon).pack(side="left", padx=4)
        ttk.Button(nut, text="Xóa", command=self.xoa_mon).pack(side="left", padx=4)

    def _dung_tab_lop(self):
        tab = ttk.Frame(self.so_tab, padding=8)
        self.so_tab.add(tab, text="Lớp học phần")
        cot = ("ma_lop", "mon", "gv", "toi_da", "da_dk", "lich")
        self.tv_lop = ttk.Treeview(tab, columns=cot, show="headings", height=11)
        for c, ten, rong in zip(cot, ("Mã lớp", "Môn", "Giảng viên", "Tối đa", "Đã ĐK", "Lịch học"),
                                (90, 200, 150, 60, 60, 330)):
            self.tv_lop.heading(c, text=ten)
            self.tv_lop.column(c, width=rong, anchor="w")
        self.tv_lop.pack(fill="both", expand=True)
        self.tv_lop.bind("<<TreeviewSelect>>", self._chon_lop)

        form = ttk.LabelFrame(tab, text="Thông tin lớp", padding=6)
        form.pack(fill="x", pady=8)
        self.v_ma_lop, self.v_si_so, self.v_lich = tk.StringVar(), tk.StringVar(value="40"), tk.StringVar()
        ttk.Label(form, text="Mã lớp:").grid(row=0, column=0, padx=4, pady=2)
        ttk.Entry(form, textvariable=self.v_ma_lop, width=12).grid(row=0, column=1, padx=4)
        ttk.Label(form, text="Môn:").grid(row=0, column=2, padx=4)
        self.cb_mon = ttk.Combobox(form, state="readonly", width=30)
        self.cb_mon.grid(row=0, column=3, padx=4)
        ttk.Label(form, text="Giảng viên:").grid(row=0, column=4, padx=4)
        self.cb_gv = ttk.Combobox(form, state="readonly", width=24)
        self.cb_gv.grid(row=0, column=5, padx=4)
        ttk.Label(form, text="Sĩ số tối đa:").grid(row=1, column=0, padx=4, pady=2)
        ttk.Spinbox(form, from_=1, to=300, textvariable=self.v_si_so, width=8).grid(row=1, column=1, padx=4)
        ttk.Label(form, text="Lịch (thứ-tiếtBD-tiếtKT-phòng; ...):").grid(row=1, column=2, columnspan=2, padx=4, sticky="e")
        ttk.Entry(form, textvariable=self.v_lich, width=32).grid(row=1, column=4, columnspan=2, padx=4, sticky="w")
        nut = ttk.Frame(tab)
        nut.pack(anchor="w")
        ttk.Button(nut, text="Thêm", command=self.them_lop).pack(side="left", padx=4)
        ttk.Button(nut, text="Sửa", command=self.sua_lop).pack(side="left", padx=4)
        ttk.Button(nut, text="Xóa", command=self.xoa_lop).pack(side="left", padx=4)
        ttk.Button(nut, text="Sinh lớp ngẫu nhiên cho môn đã chọn", command=self.sinh_lop).pack(side="left", padx=12)

    def _dung_tab_thong_ke(self):
        tab = ttk.Frame(self.so_tab, padding=8)
        self.so_tab.add(tab, text="Thống kê đăng ký")
        cot = ("ma_lop", "mon", "da_dk", "toi_da", "ti_le")
        self.tv_tk = ttk.Treeview(tab, columns=cot, show="headings", height=8)
        for c, ten, rong in zip(cot, ("Mã lớp", "Môn học", "Đã đăng ký", "Tối đa", "Tỉ lệ"), (90, 260, 90, 70, 70)):
            self.tv_tk.heading(c, text=ten)
            self.tv_tk.column(c, width=rong, anchor="w")
        self.tv_tk.pack(fill="x")
        khung = ttk.Frame(tab)
        khung.pack(fill="both", expand=True, pady=(8, 0))
        self.cv_tk = tk.Canvas(khung, bg="white", height=260, highlightthickness=0)
        thanh_cuon = ttk.Scrollbar(khung, orient="vertical", command=self.cv_tk.yview)
        self.cv_tk.configure(yscrollcommand=thanh_cuon.set)
        thanh_cuon.pack(side="right", fill="y")
        self.cv_tk.pack(side="left", fill="both", expand=True)

    def lam_moi(self):
        self.ma_theo_mon, self.ma_theo_gv = {}, {}
        for ma, mon in sorted(self.kho.mon_hoc.items()):
            self.ma_theo_mon[f"{ma} - {mon.ten_mon}"] = ma
        for ma, gv in sorted(self.kho.giang_vien.items()):
            self.ma_theo_gv[f"{ma} - {gv.ho_ten}"] = ma
        self.cb_mon["values"] = list(self.ma_theo_mon)
        self.cb_gv["values"] = list(self.ma_theo_gv)

        self.tv_mon.delete(*self.tv_mon.get_children())
        for ma, mon in sorted(self.kho.mon_hoc.items()):
            self.tv_mon.insert("", "end", iid=ma, values=(ma, mon.ten_mon, mon.so_tc, ", ".join(mon.tien_quyet)))

        self.tv_lop.delete(*self.tv_lop.get_children())
        for ma, lop in sorted(self.kho.lop.items()):
            mon, gv = self.kho.mon_hoc.get(lop.ma_mon), self.kho.giang_vien.get(lop.ma_gv)
            self.tv_lop.insert("", "end", iid=ma, values=(
                ma, mon.ten_mon if mon else lop.ma_mon, gv.ho_ten if gv else lop.ma_gv,
                lop.si_so_toi_da, self.app.dk.si_so_hien_tai(ma), lop.mo_ta_lich()))
        self.lam_moi_thong_ke()

    def lam_moi_thong_ke(self):
        du_lieu = self.app.thong_ke.theo_lop()
        self.tv_tk.delete(*self.tv_tk.get_children())
        for d in du_lieu:
            ti_le = f"{100 * d['da_dk'] // d['toi_da']}%"
            self.tv_tk.insert("", "end", values=(d["ma_lop"], d["ten_mon"], d["da_dk"], d["toi_da"], ti_le))
        self.cv_tk.delete("all")
        cao_dong, le_trai, rong_toi_da = 24, 90, 560
        for i, d in enumerate(du_lieu):
            y = 10 + i * cao_dong
            dai = rong_toi_da * d["da_dk"] / d["toi_da"]
            self.cv_tk.create_text(le_trai - 6, y + 9, text=d["ma_lop"], anchor="e", font=("Segoe UI", 9))
            self.cv_tk.create_rectangle(le_trai, y, le_trai + rong_toi_da, y + 18, outline="#CFD8DC")
            if dai > 0:
                self.cv_tk.create_rectangle(le_trai, y, le_trai + dai, y + 18,
                                            fill="#EF5350" if d["da_dk"] >= d["toi_da"] else "#42A5F5", outline="")
            self.cv_tk.create_text(le_trai + rong_toi_da + 8, y + 9, anchor="w", font=("Segoe UI", 9),
                                   text=f"{d['da_dk']}/{d['toi_da']}")
        self.cv_tk.configure(scrollregion=(0, 0, le_trai + rong_toi_da + 80, 20 + len(du_lieu) * cao_dong))

    def _bao_loi(self, tieu_de, loi):
        messagebox.showerror(tieu_de, str(loi))

    def _chon_mon(self, _):
        chon = self.tv_mon.selection()
        if chon:
            mon = self.kho.mon_hoc[chon[0]]
            self.v_ma_mon.set(mon.ma_mon)
            self.v_ten_mon.set(mon.ten_mon)
            self.v_tc.set(str(mon.so_tc))
            self.v_tq.set(", ".join(mon.tien_quyet))

    def _doc_tien_quyet(self):
        return [m.strip().upper() for m in self.v_tq.get().split(",") if m.strip()]

    def them_mon(self):
        try:
            self.app.ql.them_mon(self.v_ma_mon.get(), self.v_ten_mon.get(), self.v_tc.get(), self._doc_tien_quyet())
        except LoiNghiepVu as loi:
            return self._bao_loi("Thêm môn", loi)
        self.lam_moi()

    def sua_mon(self):
        if self.tv_mon.selection() != (self.v_ma_mon.get().strip().upper(),):
            return messagebox.showwarning("Sửa môn", "Chọn đúng một môn và giữ nguyên mã.")
        try:
            self.app.ql.sua_mon(self.v_ma_mon.get().strip().upper(), self.v_ten_mon.get(), self.v_tc.get(),
                                self._doc_tien_quyet())
        except LoiNghiepVu as loi:
            return self._bao_loi("Sửa môn", loi)
        self.lam_moi()

    def xoa_mon(self):
        chon = self.tv_mon.selection()
        if not chon:
            return messagebox.showwarning("Xóa môn", "Hãy chọn một môn.")
        if not messagebox.askyesno("Xóa môn", f"Xóa môn {chon[0]}?"):
            return
        try:
            self.app.ql.xoa_mon(chon[0])
        except LoiNghiepVu as loi:
            return self._bao_loi("Xóa môn", loi)
        self.lam_moi()

    def _chon_lop(self, _):
        chon = self.tv_lop.selection()
        if chon:
            lop = self.kho.lop[chon[0]]
            self.v_ma_lop.set(lop.ma_lop)
            self.v_si_so.set(str(lop.si_so_toi_da))
            self.v_lich.set("; ".join(f"{b.thu}-{b.tiet_bd}-{b.tiet_kt}-{b.phong}" for b in lop.buoi_hoc))
            for nhan, ma in self.ma_theo_mon.items():
                if ma == lop.ma_mon:
                    self.cb_mon.set(nhan)
            for nhan, ma in self.ma_theo_gv.items():
                if ma == lop.ma_gv:
                    self.cb_gv.set(nhan)

    def _doc_form_lop(self):
        ma_mon = self.ma_theo_mon.get(self.cb_mon.get(), "")
        ma_gv = self.ma_theo_gv.get(self.cb_gv.get(), "")
        ds_buoi = self.app.ql.phan_tich_buoi_hoc(self.v_lich.get())
        return self.v_ma_lop.get().strip().upper(), ma_mon, ma_gv, self.v_si_so.get(), ds_buoi

    def them_lop(self):
        try:
            self.app.ql.them_lop(*self._doc_form_lop())
        except LoiNghiepVu as loi:
            return self._bao_loi("Thêm lớp", loi)
        self.lam_moi()

    def sua_lop(self):
        if self.tv_lop.selection() != (self.v_ma_lop.get().strip().upper(),):
            return messagebox.showwarning("Sửa lớp", "Chọn đúng một lớp và giữ nguyên mã.")
        try:
            self.app.ql.sua_lop(*self._doc_form_lop())
        except LoiNghiepVu as loi:
            return self._bao_loi("Sửa lớp", loi)
        self.lam_moi()

    def xoa_lop(self):
        chon = self.tv_lop.selection()
        if not chon:
            return messagebox.showwarning("Xóa lớp", "Hãy chọn một lớp.")
        if not messagebox.askyesno("Xóa lớp", f"Xóa lớp {chon[0]} và các đăng ký liên quan?"):
            return
        try:
            self.app.ql.xoa_lop(chon[0])
        except LoiNghiepVu as loi:
            return self._bao_loi("Xóa lớp", loi)
        self.lam_moi()

    def sinh_lop(self):
        ma_mon = self.ma_theo_mon.get(self.cb_mon.get(), "")
        if not ma_mon:
            return messagebox.showwarning("Sinh lớp", "Hãy chọn môn ở ô Môn trong form lớp.")
        try:
            tao_lop_ngau_nhien(self.kho, ma_mon)
            self.kho.luu()
        except LoiNghiepVu as loi:
            return self._bao_loi("Sinh lớp", loi)
        self.lam_moi()

    def sinh_lai(self):
        if messagebox.askyesno("Sinh lại dữ liệu", "Toàn bộ dữ liệu hiện tại sẽ bị thay bằng dữ liệu mẫu mới. Tiếp tục?"):
            self.app.sinh_lai_du_lieu()
            self.app.hien_dang_nhap()
