from collections import Counter
import re
from models import SinhVien, TaiKhoan, bam_mat_khau

from models import BuoiHoc, DangKy, LopHocPhan, MonHoc, THU_TEN, SO_TIET_TOI_DA


class LoiNghiepVu(Exception):
    pass


class _DichVu:
    def __init__(self, kho, tu_luu=True):
        self.kho = kho
        self.tu_luu = tu_luu

    def _luu(self):
        if self.tu_luu:
            self.kho.luu()


class DangKyService(_DichVu):
    def lop_da_dang_ky(self, ma_sv):
        return [self.kho.lop[d.ma_lop] for d in self.kho.dang_ky
                if d.ma_sv == ma_sv and d.ma_lop in self.kho.lop]

    def si_so_hien_tai(self, ma_lop):
        return sum(1 for d in self.kho.dang_ky if d.ma_lop == ma_lop)

    def con_cho(self, ma_lop):
        return self.si_so_hien_tai(ma_lop) < self.kho.lop[ma_lop].si_so_toi_da

    def mon_tien_quyet_thieu(self, ma_sv, ma_mon):
        sv = self.kho.sinh_vien[ma_sv]
        mon = self.kho.mon_hoc[ma_mon]
        return [m for m in mon.tien_quyet if m not in sv.ds_da_hoc]

    def lop_trung_lich(self, ma_sv, ma_lop):
        lop = self.kho.lop[ma_lop]
        for da_dk in self.lop_da_dang_ky(ma_sv):
            if da_dk.ma_lop != ma_lop and lop.trung_lich(da_dk):
                return da_dk
        return None

    def tong_tin_chi(self, ma_sv):
        return sum(self.kho.mon_hoc[l.ma_mon].so_tc for l in self.lop_da_dang_ky(ma_sv)
                   if l.ma_mon in self.kho.mon_hoc)

    def dang_ky(self, ma_sv, ma_lop):
        if ma_sv not in self.kho.sinh_vien:
            raise LoiNghiepVu("Sinh viên không tồn tại.")
        if ma_lop not in self.kho.lop:
            raise LoiNghiepVu("Lớp học phần không tồn tại.")
        lop = self.kho.lop[ma_lop]
        sv = self.kho.sinh_vien[ma_sv]
        if any(d.ma_sv == ma_sv and d.ma_lop == ma_lop for d in self.kho.dang_ky):
            raise LoiNghiepVu(f"Bạn đã đăng ký lớp {ma_lop}.")
        if lop.ma_mon in sv.ds_da_hoc:
            raise LoiNghiepVu(f"Bạn đã hoàn thành môn {lop.ma_mon}.")
        for da_dk in self.lop_da_dang_ky(ma_sv):
            if da_dk.ma_mon == lop.ma_mon:
                raise LoiNghiepVu(f"Bạn đã đăng ký môn {lop.ma_mon} ở lớp {da_dk.ma_lop}.")
        if not self.con_cho(ma_lop):
            raise LoiNghiepVu(f"Lớp {ma_lop} đã đủ sĩ số ({lop.si_so_toi_da}).")
        thieu = self.mon_tien_quyet_thieu(ma_sv, lop.ma_mon)
        if thieu:
            raise LoiNghiepVu("Chưa hoàn thành môn tiên quyết: " + ", ".join(thieu) + ".")
        trung = self.lop_trung_lich(ma_sv, ma_lop)
        if trung:
            raise LoiNghiepVu(f"Trùng lịch với lớp {trung.ma_lop}.")
        self.kho.dang_ky.append(DangKy(ma_sv, ma_lop))
        self._luu()

    def huy(self, ma_sv, ma_lop):
        truoc = len(self.kho.dang_ky)
        self.kho.dang_ky = [d for d in self.kho.dang_ky
                            if not (d.ma_sv == ma_sv and d.ma_lop == ma_lop)]
        if len(self.kho.dang_ky) == truoc:
            raise LoiNghiepVu("Bạn chưa đăng ký lớp này.")
        self._luu()


class QuanLyService(_DichVu):
    @staticmethod
    def phan_tich_buoi_hoc(chuoi):
        ket_qua = []
        for phan in chuoi.split(";"):
            phan = phan.strip()
            if not phan:
                continue
            thanh = [x.strip() for x in phan.split("-", 3)]
            if len(thanh) < 3:
                raise LoiNghiepVu(f"Buổi học '{phan}' sai định dạng (thứ-tiếtBD-tiếtKT-phòng).")
            try:
                thu, bd, kt = int(thanh[0]), int(thanh[1]), int(thanh[2])
            except ValueError:
                raise LoiNghiepVu(f"Buổi học '{phan}': thứ và tiết phải là số nguyên.")
            ket_qua.append(BuoiHoc(thu, bd, kt, thanh[3] if len(thanh) > 3 else ""))
        return ket_qua

    @staticmethod
    def kiem_tra_buoi_hoc(ds_buoi):
        if not ds_buoi:
            raise LoiNghiepVu("Lớp phải có ít nhất một buổi học.")
        for b in ds_buoi:
            if b.thu not in THU_TEN:
                raise LoiNghiepVu("Thứ học phải từ 2 đến 7.")
            if not (1 <= b.tiet_bd <= b.tiet_kt <= SO_TIET_TOI_DA):
                raise LoiNghiepVu(f"Tiết học phải thỏa 1 <= bắt đầu <= kết thúc <= {SO_TIET_TOI_DA}.")
        for i in range(len(ds_buoi)):
            for j in range(i + 1, len(ds_buoi)):
                if ds_buoi[i].trung(ds_buoi[j]):
                    raise LoiNghiepVu("Các buổi học trong cùng một lớp bị trùng nhau.")

    def _kiem_tra_mon(self, ma_mon, ten_mon, so_tc, tien_quyet):
        if not ma_mon or not ten_mon:
            raise LoiNghiepVu("Mã môn và tên môn không được để trống.")
        try:
            so_tc = int(so_tc)
        except (TypeError, ValueError):
            raise LoiNghiepVu("Số tín chỉ phải là số nguyên.")
        if so_tc <= 0:
            raise LoiNghiepVu("Số tín chỉ phải lớn hơn 0.")
        if not re.fullmatch(r"[A-Z][A-Z0-9]{0,14}", ma_mon):
            raise LoiNghiepVu("Mã môn bắt đầu bằng chữ, tối đa 15 chữ và số, ví dụ IT101.")
        # Duyệt các môn tiền quyết gián tiếp để ngăn vòng lặp.
        pending, seen = list(tien_quyet), set()
        while pending:
            key = pending.pop()
            if key == ma_mon:
                raise LoiNghiepVu("Quan hệ tiên quyết tạo thành vòng lặp.")
            if key in self.kho.mon_hoc and key not in seen:
                seen.add(key)
                pending.extend(self.kho.mon_hoc[key].tien_quyet)
        for m in tien_quyet:
            if m == ma_mon:
                raise LoiNghiepVu("Môn không thể là tiên quyết của chính nó.")
            if m not in self.kho.mon_hoc:
                raise LoiNghiepVu(f"Môn tiên quyết {m} không tồn tại.")
        return so_tc

    def them_mon(self, ma_mon, ten_mon, so_tc, tien_quyet):
        ma_mon = ma_mon.strip().upper()
        if ma_mon in self.kho.mon_hoc:
            raise LoiNghiepVu(f"Môn {ma_mon} đã tồn tại.")
        so_tc = self._kiem_tra_mon(ma_mon, ten_mon.strip(), so_tc, tien_quyet)
        self.kho.mon_hoc[ma_mon] = MonHoc(ma_mon, ten_mon.strip(), so_tc, list(tien_quyet))
        self._luu()

    def sua_mon(self, ma_mon, ten_mon, so_tc, tien_quyet):
        if ma_mon not in self.kho.mon_hoc:
            raise LoiNghiepVu("Môn không tồn tại.")
        so_tc = self._kiem_tra_mon(ma_mon, ten_mon.strip(), so_tc, tien_quyet)
        self.kho.mon_hoc[ma_mon] = MonHoc(ma_mon, ten_mon.strip(), so_tc, list(tien_quyet))
        self._luu()

    def xoa_mon(self, ma_mon):
        if ma_mon not in self.kho.mon_hoc:
            raise LoiNghiepVu("Môn không tồn tại.")
        if any(l.ma_mon == ma_mon for l in self.kho.lop.values()):
            raise LoiNghiepVu("Môn đang có lớp học phần, hãy xóa các lớp trước.")
        if any(ma_mon in m.tien_quyet for m in self.kho.mon_hoc.values()):
            raise LoiNghiepVu("Môn đang là tiên quyết của môn khác.")
        if any(ma_mon in sv.ds_da_hoc for sv in self.kho.sinh_vien.values()):
            raise LoiNghiepVu("Môn có trong lịch sử học của sinh viên.")
        del self.kho.mon_hoc[ma_mon]
        self._luu()

    def _kiem_tra_lop(self, ma_lop, ma_mon, ma_gv, si_so, ds_buoi):
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9_-]{0,19}", ma_lop):
            raise LoiNghiepVu("Mã lớp không hợp lệ, ví dụ IT101_01.")
        if not ma_lop:
            raise LoiNghiepVu("Mã lớp không được để trống.")
        if ma_mon not in self.kho.mon_hoc:
            raise LoiNghiepVu("Môn học không tồn tại.")
        if ma_gv not in self.kho.giang_vien:
            raise LoiNghiepVu("Giảng viên không tồn tại.")
        try:
            si_so = int(si_so)
        except (TypeError, ValueError):
            raise LoiNghiepVu("Sĩ số phải là số nguyên.")
        if si_so <= 0:
            raise LoiNghiepVu("Sĩ số tối đa phải lớn hơn 0.")
        self.kiem_tra_buoi_hoc(ds_buoi)
        return si_so

    def them_lop(self, ma_lop, ma_mon, ma_gv, si_so, ds_buoi):
        ma_lop = ma_lop.strip().upper()
        if ma_lop in self.kho.lop:
            raise LoiNghiepVu(f"Lớp {ma_lop} đã tồn tại.")
        si_so = self._kiem_tra_lop(ma_lop, ma_mon, ma_gv, si_so, ds_buoi)
        self.kho.lop[ma_lop] = LopHocPhan(ma_lop, ma_mon, ma_gv, si_so, list(ds_buoi))
        self._luu()

    def sua_lop(self, ma_lop, ma_mon, ma_gv, si_so, ds_buoi):
        if ma_lop not in self.kho.lop:
            raise LoiNghiepVu("Lớp không tồn tại.")
        si_so = self._kiem_tra_lop(ma_lop, ma_mon, ma_gv, si_so, ds_buoi)
        da_dk = sum(1 for d in self.kho.dang_ky if d.ma_lop == ma_lop)
        # Đổi lịch không được phá vỡ các đăng ký đã lưu.
        candidate = LopHocPhan(ma_lop, ma_mon, ma_gv, si_so, ds_buoi)
        dk = DangKyService(self.kho, False)
        for d in self.kho.dang_ky:
            if d.ma_lop == ma_lop:
                for other in dk.lop_da_dang_ky(d.ma_sv):
                    if other.ma_lop != ma_lop and candidate.trung_lich(other):
                        raise LoiNghiepVu(f"Trùng lịch của {d.ma_sv} với {other.ma_lop}.")
        if si_so < da_dk:
            raise LoiNghiepVu(f"Sĩ số tối đa không được nhỏ hơn số đã đăng ký ({da_dk}).")
        if ma_mon != self.kho.lop[ma_lop].ma_mon and da_dk > 0:
            raise LoiNghiepVu("Lớp đã có sinh viên đăng ký, không được đổi môn.")
        self.kho.lop[ma_lop] = LopHocPhan(ma_lop, ma_mon, ma_gv, si_so, list(ds_buoi))
        self._luu()

    def xoa_lop(self, ma_lop):
        if ma_lop not in self.kho.lop:
            raise LoiNghiepVu("Lớp không tồn tại.")
        del self.kho.lop[ma_lop]
        self.kho.dang_ky = [d for d in self.kho.dang_ky if d.ma_lop != ma_lop]
        self._luu()


class TimKiemService(_DichVu):
    def tim_lop(self, ma_mon="", ma_gv="", thu=None):
        ket_qua = []
        for lop in self.kho.lop.values():
            if ma_mon and lop.ma_mon != ma_mon:
                continue
            if ma_gv and lop.ma_gv != ma_gv:
                continue
            if thu and not any(b.thu == thu for b in lop.buoi_hoc):
                continue
            ket_qua.append(lop)
        return sorted(ket_qua, key=lambda l: l.ma_lop)


class ThongKeService(_DichVu):
    def theo_lop(self):
        dem = Counter(d.ma_lop for d in self.kho.dang_ky)
        ket_qua = []
        for ma_lop in sorted(self.kho.lop):
            lop = self.kho.lop[ma_lop]
            mon = self.kho.mon_hoc.get(lop.ma_mon)
            ket_qua.append({
                "ma_lop": ma_lop,
                "ten_mon": mon.ten_mon if mon else lop.ma_mon,
                "da_dk": dem.get(ma_lop, 0),
                "toi_da": lop.si_so_toi_da,
            })
        return ket_qua


class XacThucService(_DichVu):
    def dang_nhap(self, ten_dn, mat_khau):
        tk = self.kho.tai_khoan.get(ten_dn.strip())
        if tk is None or not tk.kiem_tra(mat_khau):
            raise LoiNghiepVu("Sai tên đăng nhập hoặc mật khẩu.")
        return tk


    @staticmethod
    def _password(value):
        if not 8 <= len(value) <= 128 or not value.strip():
            raise LoiNghiepVu("Mật khẩu cần từ 8 đến 128 ký tự.")

    def tao_tai_khoan(self, actor, code, name, password):
        if actor is None or self.kho.tai_khoan.get(actor.ten_dn) is not actor or actor.vai_tro != "quantri":
            raise LoiNghiepVu("Chỉ quản trị viên được cấp tài khoản.")
        code = code.strip().upper()
        if not re.fullmatch(r"SV[0-9]{3,10}", code) or not name.strip():
            raise LoiNghiepVu("Nhập họ tên và mã SV kèm 3–10 chữ số, ví dụ SV021.")
        if code in self.kho.tai_khoan or code in self.kho.sinh_vien:
            raise LoiNghiepVu("Mã sinh viên đã tồn tại.")
        self._password(password)
        self.kho.sinh_vien[code] = SinhVien(code, name.strip())
        self.kho.tai_khoan[code] = TaiKhoan(code, bam_mat_khau(password), "sinhvien", code)
        self._luu()

    def doi_mat_khau(self, user, old, new):
        tk = self.dang_nhap(user, old)
        self._password(new)
        if new == old:
            raise LoiNghiepVu("Mật khẩu mới phải khác mật khẩu cũ.")
        tk.mat_khau_hash = bam_mat_khau(new)
        self._luu()

