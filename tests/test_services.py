import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import BuoiHoc, GiangVien, LopHocPhan, MonHoc, SinhVien, TaiKhoan, bam_mat_khau
from services import (DangKyService, LoiNghiepVu, QuanLyService, ThongKeService,
                      TimKiemService, XacThucService)
from storage import KhoDuLieu, LoiDuLieu
from generator import tao_du_lieu_mau


def tao_kho():
    kho = KhoDuLieu(tempfile.mkdtemp())
    kho.mon_hoc["A"] = MonHoc("A", "Mon A", 3, [])
    kho.mon_hoc["B"] = MonHoc("B", "Mon B", 3, ["A"])
    kho.mon_hoc["C"] = MonHoc("C", "Mon C", 2, [])
    kho.giang_vien["GV1"] = GiangVien("GV1", "Thay Mot")
    kho.sinh_vien["S1"] = SinhVien("S1", "Sinh Vien 1", "L1", [])
    kho.sinh_vien["S2"] = SinhVien("S2", "Sinh Vien 2", "L1", ["A"])
    kho.sinh_vien["S3"] = SinhVien("S3", "Sinh Vien 3", "L1", [])
    kho.lop["A_01"] = LopHocPhan("A_01", "A", "GV1", 1, [BuoiHoc(2, 1, 3, "P1")])
    kho.lop["B_01"] = LopHocPhan("B_01", "B", "GV1", 5, [BuoiHoc(3, 1, 3, "P2")])
    kho.lop["C_01"] = LopHocPhan("C_01", "C", "GV1", 5, [BuoiHoc(2, 3, 5, "P3")])
    kho.lop["C_02"] = LopHocPhan("C_02", "C", "GV1", 5, [BuoiHoc(4, 1, 2, "P4")])
    kho.tai_khoan["S1"] = TaiKhoan("S1", bam_mat_khau("123"), "sinhvien", "S1")
    return kho


class TestDangKy(unittest.TestCase):
    def setUp(self):
        self.kho = tao_kho()
        self.dk = DangKyService(self.kho, tu_luu=False)

    def test_dang_ky_hop_le(self):
        self.dk.dang_ky("S1", "A_01")
        self.assertEqual(self.dk.si_so_hien_tai("A_01"), 1)

    def test_dang_ky_trung_lop(self):
        self.dk.dang_ky("S1", "C_02")
        with self.assertRaises(LoiNghiepVu):
            self.dk.dang_ky("S1", "C_02")

    def test_het_cho(self):
        self.dk.dang_ky("S1", "A_01")
        with self.assertRaises(LoiNghiepVu) as ctx:
            self.dk.dang_ky("S3", "A_01")
        self.assertIn("sĩ số", str(ctx.exception))

    def test_thieu_tien_quyet(self):
        with self.assertRaises(LoiNghiepVu) as ctx:
            self.dk.dang_ky("S1", "B_01")
        self.assertIn("tiên quyết", str(ctx.exception))

    def test_du_tien_quyet(self):
        self.dk.dang_ky("S2", "B_01")
        self.assertEqual(len(self.dk.lop_da_dang_ky("S2")), 1)

    def test_trung_lich(self):
        self.dk.dang_ky("S1", "A_01")
        with self.assertRaises(LoiNghiepVu) as ctx:
            self.dk.dang_ky("S1", "C_01")
        self.assertIn("Trùng lịch", str(ctx.exception))

    def test_lien_ke_khong_trung(self):
        self.kho.lop["C_01"].buoi_hoc = [BuoiHoc(2, 4, 6, "P3")]
        self.dk.dang_ky("S1", "A_01")
        self.dk.dang_ky("S1", "C_01")

    def test_huy(self):
        self.dk.dang_ky("S1", "A_01")
        self.dk.huy("S1", "A_01")
        self.assertEqual(self.dk.si_so_hien_tai("A_01"), 0)
        with self.assertRaises(LoiNghiepVu):
            self.dk.huy("S1", "A_01")

    def test_da_hoc_mon(self):
        with self.assertRaises(LoiNghiepVu):
            self.dk.dang_ky("S2", "A_01")

    def test_cung_mon_khac_lop(self):
        self.kho.lop["C_02"].buoi_hoc = [BuoiHoc(5, 1, 2)]
        self.dk.dang_ky("S1", "C_01")
        with self.assertRaises(LoiNghiepVu):
            self.dk.dang_ky("S1", "C_02")


class TestQuanLyTimKiemThongKe(unittest.TestCase):
    def setUp(self):
        self.kho = tao_kho()
        self.ql = QuanLyService(self.kho, tu_luu=False)
        self.dk = DangKyService(self.kho, tu_luu=False)

    def test_them_mon_loi(self):
        with self.assertRaises(LoiNghiepVu):
            self.ql.them_mon("A", "Trung", 3, [])
        with self.assertRaises(LoiNghiepVu):
            self.ql.them_mon("D", "Tien quyet sai", 3, ["ZZ"])
        with self.assertRaises(LoiNghiepVu):
            self.ql.them_mon("D", "Tin chi sai", 0, [])

    def test_them_xoa_mon(self):
        self.ql.them_mon("d", "Mon D", 3, ["A"])
        self.assertIn("D", self.kho.mon_hoc)
        self.ql.xoa_mon("D")
        with self.assertRaises(LoiNghiepVu):
            self.ql.xoa_mon("A")

    def test_them_lop_trung_buoi(self):
        buoi = self.ql.phan_tich_buoi_hoc("2-1-3-A1; 2-3-4-A2")
        with self.assertRaises(LoiNghiepVu):
            self.ql.them_lop("X_01", "A", "GV1", 30, buoi)

    def test_phan_tich_buoi_hoc_loi(self):
        with self.assertRaises(LoiNghiepVu):
            self.ql.phan_tich_buoi_hoc("abc")
        with self.assertRaises(LoiNghiepVu):
            self.ql.kiem_tra_buoi_hoc(self.ql.phan_tich_buoi_hoc("9-1-3"))

    def test_xoa_lop_xoa_dang_ky(self):
        self.dk.dang_ky("S1", "A_01")
        self.ql.xoa_lop("A_01")
        self.assertEqual(self.kho.dang_ky, [])

    def test_sua_lop_si_so(self):
        self.dk.dang_ky("S1", "C_02")
        self.dk.dang_ky("S2", "C_02")
        with self.assertRaises(LoiNghiepVu):
            self.ql.sua_lop("C_02", "C", "GV1", 1, self.kho.lop["C_02"].buoi_hoc)

    def test_tim_kiem(self):
        tk = TimKiemService(self.kho)
        self.assertEqual([l.ma_lop for l in tk.tim_lop(ma_mon="C")], ["C_01", "C_02"])
        self.assertEqual([l.ma_lop for l in tk.tim_lop(thu=3)], ["B_01"])
        self.assertEqual(len(tk.tim_lop(ma_gv="GV1")), 4)

    def test_thong_ke(self):
        self.dk.dang_ky("S1", "A_01")
        ds = {d["ma_lop"]: d["da_dk"] for d in ThongKeService(self.kho).theo_lop()}
        self.assertEqual(ds["A_01"], 1)
        self.assertEqual(ds["B_01"], 0)

    def test_xac_thuc(self):
        xt = XacThucService(self.kho)
        self.assertEqual(xt.dang_nhap("S1", "123").ma_sv, "S1")
        with self.assertRaises(LoiNghiepVu):
            xt.dang_nhap("S1", "sai")


class TestLuuTru(unittest.TestCase):
    def test_luu_va_tai(self):
        kho = tao_kho()
        DangKyService(kho, tu_luu=False).dang_ky("S1", "A_01")
        kho.luu()
        moi = KhoDuLieu(kho.thu_muc)
        self.assertTrue(moi.co_du_lieu())
        moi.tai()
        self.assertEqual(len(moi.dang_ky), 1)
        self.assertEqual(moi.lop["A_01"].buoi_hoc[0].phong, "P1")

    def test_file_hong(self):
        kho = tao_kho()
        kho.luu()
        with open(os.path.join(kho.thu_muc, "monhoc.json"), "w", encoding="utf-8") as f:
            f.write("{hong")
        with self.assertRaises(LoiDuLieu):
            KhoDuLieu(kho.thu_muc).tai()

    def test_sinh_du_lieu_mau(self):
        kho = KhoDuLieu(tempfile.mkdtemp())
        tao_du_lieu_mau(kho, seed=1)
        self.assertEqual(len(kho.mon_hoc), 10)
        self.assertGreaterEqual(len(kho.lop), 20)
        for lop in kho.lop.values():
            self.assertLessEqual(sum(1 for d in kho.dang_ky if d.ma_lop == lop.ma_lop), lop.si_so_toi_da)


if __name__ == "__main__":
    unittest.main()
