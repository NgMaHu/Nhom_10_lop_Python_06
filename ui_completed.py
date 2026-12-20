"""Danh sách học phần đã hoàn thành của sinh viên đang đăng nhập."""
from tkinter import ttk


class HocPhanHoanThanh(ttk.Frame):
    def __init__(self, parent, kho, ma_sv):
        super().__init__(parent, padding=14)
        self.kho = kho
        self.ma_sv = ma_sv
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.tong = ttk.Label(self, font=("Segoe UI", 12, "bold"), foreground="#155B55")
        self.tong.grid(row=0, column=0, sticky="w", pady=(4, 6))
        self.ghi_chu = ttk.Label(self, wraplength=800)
        self.ghi_chu.grid(row=1, column=0, sticky="w", pady=(0, 14))
        self.bang = ttk.Treeview(self, columns=("stt", "ma", "ten", "tc", "tt"),
                                 show="headings", selectmode="browse")
        for key, label, width, anchor in (
            ("stt", "STT", 58, "center"), ("ma", "Mã môn", 125, "center"),
            ("ten", "Tên môn học", 330, "w"), ("tc", "Tín chỉ", 90, "center"),
            ("tt", "Trạng thái", 170, "center")
        ):
            self.bang.heading(key, text=label)
            self.bang.column(key, width=width, anchor=anchor, stretch=key == "ten")
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.bang.yview)
        self.bang.configure(yscrollcommand=scroll.set)
        self.bang.grid(row=2, column=0, sticky="nsew")
        scroll.grid(row=2, column=1, sticky="ns")
        self.bang.tag_configure("le", background="#EAF4F2")
        self.bang.tag_configure("thieu", foreground="#92400E")

    def lam_moi(self):
        self.bang.delete(*self.bang.get_children())
        sv = self.kho.sinh_vien.get(self.ma_sv)
        # Chỉ tính một lần cho mỗi mã đã hoàn thành, tách khỏi lớp đang đăng ký.
        codes = sorted(set(sv.ds_da_hoc)) if sv else []
        total = missing = 0
        for i, code in enumerate(codes, 1):
            mon = self.kho.mon_hoc.get(code)
            if mon:
                ten, tc = mon.ten_mon, mon.so_tc
                total += tc
            else:
                ten, tc = "Không tìm thấy môn trong danh mục", "—"
                missing += 1
            tag = "thieu" if not mon else ("le" if i % 2 else "chan")
            self.bang.insert("", "end", values=(i, code, ten, tc, "Đã hoàn thành"), tags=(tag,))
        self.tong.config(text=f"Số học phần đã hoàn thành: {len(codes)}      Tổng tín chỉ: {total}")
        note = "Các môn này được dùng để xét điều kiện tiên quyết. Học phần đang đăng ký chưa được tính."
        if not sv:
            note = "Không tìm thấy hồ sơ sinh viên. Vui lòng liên hệ quản trị viên."
        elif not codes:
            note = "Bạn chưa có học phần nào được ghi nhận hoàn thành."
        elif missing:
            note = f"Có {missing} môn thiếu thông tin trong danh mục. Tổng tín chỉ chỉ tính các môn có dữ liệu."
        self.ghi_chu.config(text=note)

