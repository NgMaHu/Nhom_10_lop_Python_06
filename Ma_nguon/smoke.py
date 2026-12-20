"""Kiểm tra giao diện và dữ liệu trên bản sao tạm, không ghi vào dữ liệu chính."""
from pathlib import Path
import tempfile
import shutil
from unittest.mock import patch
import storage
import traceback


def run(app_class):
    root = Path(storage.THU_MUC_DU_LIEU)
    log = []
    try:
        with tempfile.TemporaryDirectory() as folder:
            for p in root.glob("*.json"):
                shutil.copy(p, folder)
            with patch("main.KhoDuLieu", lambda: storage.KhoDuLieu(folder)) if app_class.__module__ == "main" else patch("__main__.KhoDuLieu", lambda: storage.KhoDuLieu(folder)):
                app = app_class()
                app.withdraw()
                app.update()
                def check(value, label):
                    if not value:
                        raise AssertionError(label)
                    log.append("PASS " + label)
                check(app.man_hinh is not None, "Login")
                app.sau_dang_nhap(app.xac_thuc.dang_nhap("admin", "Admin@Demo26"))
                app.update()
                check(len(app.man_hinh.tv_tk.get_children()) == len(app.kho.lop) > 0, "Admin statistics")
                app.xac_thuc.tao_tai_khoan(app.user, "SV99001", "Demo", "Demo@1234")
                app.hien_dang_nhap()
                app.sau_dang_nhap(app.xac_thuc.dang_nhap("SV99001", "Demo@1234"))
                app.update()
                frame = app.man_hinh
                check(len(frame.tv_lop.get_children()) == len(app.kho.lop), "Student search")
                code = next(c.ma_lop for c in app.kho.lop.values() if not app.kho.mon_hoc[c.ma_mon].tien_quyet and app.dk.con_cho(c.ma_lop))
                frame.tv_lop.selection_set(code)
                with patch("tkinter.messagebox.showinfo"):
                    frame.dang_ky()
                frame.so_tab.select(1)
                app.update()
                check(frame.tv_dk.exists(code) and len(frame.tkb.find_all()) > 90, "Register and Canvas")
                from export import xuat_tkb_csv
                csv = Path(folder)/"tkb.csv"
                xuat_tkb_csv(app.kho, frame.ma_sv, csv)
                check(code in csv.read_text(encoding="utf-8-sig"), "CSV")
                saved = storage.KhoDuLieu(folder)
                saved.tai()
                check(any(d.ma_sv == frame.ma_sv and d.ma_lop == code for d in saved.dang_ky), "JSON reload")
                frame.tv_dk.selection_set(code)
                with patch("tkinter.messagebox.askyesno", return_value=True):
                    frame.huy()
                check(not frame.tv_dk.exists(code), "Cancel")
                app.destroy()
    except Exception:
        log.append(traceback.format_exc())
        raise
    finally:
        (root.parent / "smoke.log").write_text("\n".join(log), encoding="utf8")
