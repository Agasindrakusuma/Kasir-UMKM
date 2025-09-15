from django.shortcuts import render, redirect
from django.conf.urls import url
from django.db import transaction
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from kasir_umkm_admin.models import Transaksi
from kasir_umkm_admin.models import Produk, Anggota
from django.utils import timezone

from django.views import View

@method_decorator(login_required(), name='dispatch')
class TransaksiView(View):
    def get(self, request):
        data_transaksi = Transaksi.objects.filter(archived_at__isnull=True)

        data = {
            'dt_transaksi': data_transaksi
        }
        return render(request, 'admin/transaksi/index.html', data)

class ArsipDataTransaksiView(View):
    def get(self, request):
        data_arsip = Transaksi.objects.filter(archived_at__isnull=False)
        data = {
            'dt_arsip': data_arsip,
        }
        return render(request, 'admin/transaksi/arsip.html', data)


class TambahTransaksiView(View):
    def get(self, request):
        anggota_list = Anggota.objects.all().order_by('no_anggota')
        
        data = {
            'edit': False,
            'anggota_list': anggota_list,
        }
        return render(request, 'admin/transaksi/form.html', data)
    
    def post(self, request):
        frm_jangka_waktu = request.POST.get('frm_jangka_waktu', '1')
        frm_anggota_id = request.POST.get('frm_anggota_id')
        frm_produk_id = request.POST.get('frm_produk_id')
        
        try:
            with transaction.atomic():
                table = Transaksi()
                table.simpanan_produk = "50.000"
                table.biaya_iuran = "50.000"
                table.iuran = "10.000"

                jangka_waktu = int(frm_jangka_waktu)
                table.jangka_waktu = jangka_waktu

                # Hitung simpanan wajib
                if jangka_waktu == 1:
                    simpanan_wajib_value = 10000
                    table.simpanan_wajib = "10.000"
                else:
                    simpanan_wajib_value = 10000 * jangka_waktu
                    table.simpanan_wajib = f"{simpanan_wajib_value:,}".replace(",", ".")

                # Hitung total keseluruhan (angka)
                total = 50000 + simpanan_wajib_value + 50000 + 10000
                table.total_keseluruhan = f"{total:,}".replace(",", ".")
                
                # Set relasi dengan anggota dan produk
                if frm_anggota_id:
                    table.anggota_id = Anggota.objects.get(anggota_id=frm_anggota_id)
                if frm_produk_id:
                    table.produk_id = Produk.objects.get(produk_id=frm_produk_id)

                table.save()
                messages.success(request, 'Data Berhasil Ditambahkan')
                return redirect('admin:index_transaksi')

        except Exception as e:
            print('Error = ', e)
            messages.error(request, 'Data Gagal Ditambahkan.')
            return redirect('admin:index_transaksi')

class EditTransaksiView(View):
    def get(self, request, transaksi_id):
        transaksi = get_object_or_404(Transaksi, transaksi_id=transaksi_id)
        anggota_list = Anggota.objects.all().order_by('no_anggota')

        
        # Convert currency to integer safely
        simpanan_wajib_value = Transaksi.currency_to_int(transaksi.simpanan_wajib)
        jangka_waktu = simpanan_wajib_value // 10000  # Calculate duration from savings

        data = {
            'edit': True,
            'Transaksi': transaksi,
            'jangka_waktu': jangka_waktu,
            'default_simpanan_wajib': transaksi.simpanan_wajib,
            'anggota_list': anggota_list,
        }
        return render(request, 'admin/transaksi/form.html', data)

    def post(self, request, transaksi_id):
        transaksi = get_object_or_404(Transaksi, transaksi_id=transaksi_id)
        frm_jangka_waktu = request.POST.get('frm_jangka_waktu', '1')
        frm_anggota_id = request.POST.get('frm_anggota_id')

        try:
            with transaction.atomic():
                # Update basic values
                transaksi.simpanan_produk = "50.000"
                transaksi.biaya_iuran = "50.000"
                transaksi.iuran = "10.000"

                # Update mandatory savings based on duration
                jangka_waktu = int(frm_jangka_waktu)
                transaksi.jangka_waktu = jangka_waktu

                if jangka_waktu == 1:
                    simpanan_wajib_value = 10000
                    transaksi.simpanan_wajib = "10.000"
                else:
                    simpanan_wajib_value = 10000 * jangka_waktu
                    transaksi.simpanan_wajib = f"{simpanan_wajib_value:,}".replace(",", ".")


                # Calculate total
                total = 50000 + simpanan_wajib_value + 50000 + 10000
                transaksi.total_keseluruhan = f"{total:,}".replace(",", ".")

                if frm_anggota_id:
                    transaksi.anggota_id = Anggota.objects.get(anggota_id=frm_anggota_id)

                transaksi.save()
                messages.success(request, 'Data Berhasil Diperbarui.')
                return redirect('admin:index_transaksi')

        except Exception as e:
            print('Error:', e)
            messages.error(request, 'Data Gagal Diperbarui.')
            return redirect('admin:index_transaksi')
            
class ArchiveTransaksiView(View):
    def post(self, request, transaksi_id):
        table = get_object_or_404(Transaksi, transaksi_id=transaksi_id)
        
        try:
            with transaction.atomic():
                table.archived_at =  timezone.now()
                table.save()
                messages.success(request, 'Data berhasil diarsipkan.')
                return redirect('admin:index_transaksi')
        except Exception as e:
            print('Error:', e)
            messages.error(request, 'Gagal mengarsipkan data.')
            return redirect('admin:index_transaksi')

class RestoreTransaksiView(View):
    def post(self, request, transaksi_id):
        # Menggunakan all_objects untuk mengakses data terarsip
        table = get_object_or_404(Transaksi.objects, transaksi_id=transaksi_id)
        try:
            with transaction.atomic():
                table.archived_at = None
                table.save()
                messages.success(request, 'Data berhasil dikembalikan dari arsip.')
                return redirect('admin:index_transaksi')
        except Exception as e:
            print('Error:', e)
            messages.error(request, 'Gagal mengembalikan data dari arsip.')
            return redirect('admin:index_transaksi')

class HapusTransaksiView(View):
    def get(self, request, transaksi_id):
        table = get_object_or_404(Transaksi.objects, transaksi_id=transaksi_id)
        try:
            with transaction.atomic():
                table.delete()
                messages.success(request, 'Data Berhasil Dihapus')
                return redirect('admin:index_transaksi')
        except Exception as e:
            print('Error = ', e)
            messages.error(request, 'Data Gagal Dihapus.')
            return redirect('admin:index_transaksi')
