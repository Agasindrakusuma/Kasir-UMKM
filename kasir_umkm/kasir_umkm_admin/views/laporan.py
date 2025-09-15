from datetime import datetime
from django.views import View
from django.shortcuts import render
from num2words import num2words
from decimal import Decimal
from kasir_umkm_admin.models import Anggota, Transaksi

class LaporanAnggota(View):
    def get(self, request, anggota_id):
        try:
            data_laporan = Anggota.objects.get(archived_at__isnull=True, anggota_id=anggota_id)
        except Anggota.DoesNotExist:
            data_laporan = None

        modal_raw = request.GET.get("modal_tanggal")
        modal_tanggal = None

        if modal_raw:
            try:
                modal_tanggal = datetime.strptime(modal_raw, "%Y-%m-%d").date()
            except ValueError:
                modal_tanggal = None  

        data = {
            'dt_laporan': data_laporan,
            'data_modal': modal_tanggal
        }
        return render(request, 'admin/laporan/anggota.html', data)


    
class Modal(View):
    def get(self, request, anggota_id):
        try:
            data_modal = Anggota.objects.get(archived_at__isnull=True, anggota_id=anggota_id)
        except Anggota.DoesNotExist:
            data_modal = None
        data = {
            'dt_modal': data_modal
        }
        return render(request, 'admin/anggota/modal.html', data)
    
class ModalTransaksi(View):
    def get(self, request, transaksi_id):
        try:
            data_modal = Transaksi.objects.get(archived_at__isnull=True, transaksi_id=transaksi_id)
        except Transaksi.DoesNotExist:
            data_modal = None
        data = {
            'dt_modal': data_modal
        }
        return render(request, 'admin/transaksi/modal.html', data)
    
    
class LaporanSetoran(View):
    def get(self, request, transaksi_id):
        try:
            data_transaksi = Transaksi.objects.get(archived_at__isnull=True, transaksi_id=transaksi_id)
        except Transaksi.DoesNotExist:
            data_transaksi = None

        modal_raw = request.GET.get("modal_tanggal")
        modal_tanggal = None

        if modal_raw:
            try:
                modal_tanggal = datetime.strptime(modal_raw, "%Y-%m-%d").date()
            except ValueError:
                modal_tanggal = None  

        terbilang_total = ""
        if data_transaksi and data_transaksi.total_keseluruhan:
            try:
                total_str = str(data_transaksi.total_keseluruhan).replace(',', '')
                angka_total = int(float(total_str)) 
                terbilang_total = num2words(angka_total, lang='id').title() + " Rupiah"
            except (ValueError, TypeError):
                terbilang_total = "Tidak valid"

        data = {
            'dt_transaksi': data_transaksi,
            'data_modal': modal_tanggal,
            'terbilang_total': terbilang_total
        }
        return render(request, 'admin/laporan/setoran.html', data)