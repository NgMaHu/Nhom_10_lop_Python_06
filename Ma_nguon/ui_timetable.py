import tkinter as tk

from models import THU_TEN, SO_TIET_TOI_DA

MAU_NEN = ["#BBDEFB", "#C8E6C9", "#FFE0B2", "#F8BBD0", "#D1C4E9", "#B2EBF2", "#FFF9C4", "#DCEDC8"]


class ThoiKhoaBieu(tk.Canvas):
    LE_TRAI = 60
    LE_TREN = 30
    RONG_COT = 120
    CAO_TIET = 36

    def __init__(self, master):
        rong = self.LE_TRAI + len(THU_TEN) * self.RONG_COT
        cao = self.LE_TREN + SO_TIET_TOI_DA * self.CAO_TIET
        super().__init__(master, width=rong, height=cao, bg="white", highlightthickness=0)
        self.ve([], {})

    def _ve_luoi(self):
        for i, ten in enumerate(THU_TEN.values()):
            x = self.LE_TRAI + i * self.RONG_COT
            self.create_rectangle(x, 0, x + self.RONG_COT, self.LE_TREN, fill="#ECEFF1", outline="#90A4AE")
            self.create_text(x + self.RONG_COT / 2, self.LE_TREN / 2, text=ten, font=("Segoe UI", 10, "bold"))
        for t in range(1, SO_TIET_TOI_DA + 1):
            y = self.LE_TREN + (t - 1) * self.CAO_TIET
            self.create_rectangle(0, y, self.LE_TRAI, y + self.CAO_TIET, fill="#ECEFF1", outline="#90A4AE")
            self.create_text(self.LE_TRAI / 2, y + self.CAO_TIET / 2, text=f"Tiết {t}", font=("Segoe UI", 9))
            for i in range(len(THU_TEN)):
                x = self.LE_TRAI + i * self.RONG_COT
                self.create_rectangle(x, y, x + self.RONG_COT, y + self.CAO_TIET, outline="#CFD8DC")

    def ve(self, ds_lop, ten_mon):
        self.delete("all")
        self._ve_luoi()
        for i, lop in enumerate(ds_lop):
            mau = MAU_NEN[i % len(MAU_NEN)]
            for b in lop.buoi_hoc:
                x0 = self.LE_TRAI + (b.thu - 2) * self.RONG_COT + 2
                y0 = self.LE_TREN + (b.tiet_bd - 1) * self.CAO_TIET + 2
                x1 = x0 + self.RONG_COT - 4
                y1 = self.LE_TREN + b.tiet_kt * self.CAO_TIET - 2
                self.create_rectangle(x0, y0, x1, y1, fill=mau, outline="#546E7A")
                noi_dung = f"{ten_mon.get(lop.ma_mon, lop.ma_mon)}\n{lop.ma_lop}\n{b.phong}"
                self.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=noi_dung,
                                 width=self.RONG_COT - 12, font=("Segoe UI", 9), justify="center")
