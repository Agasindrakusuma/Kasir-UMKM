from django.shortcuts import render, redirect
from django.conf.urls import url
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from kasir_umkm_admin.models import Anggota, KAPANEWON_KALURAHAN, Produk
from django.utils import timezone
from django.db.models import Max, F
import re


from django.views import View

@method_decorator(login_required(), name='dispatch')
class AnggotaView(View):
    def get(self, request):
        # Menggunakan prefetch_related untuk mengoptimalkan query produk
        data_anggota = Anggota.objects.filter(archived_at__isnull=True)\
                                     .prefetch_related('produk')\
                                     .order_by('no_anggota')  # Optional: sorting

        data = {
            'dt_anggota': data_anggota
        }
        return render(request, 'admin/anggota/index.html', data)

class ArsipDataAnggotaView(View):
    def get(self, request):
        data_arsip = Anggota.objects.filter(archived_at__isnull=False)
        data = {
            'dt_arsip': data_arsip,
        }
        return render(request, 'admin/anggota/arsip.html', data)

class TambahAnggotaView(View):
    def get(self, request):
        # Ambil no_anggota terbesar
        last_no = Anggota.objects.aggregate(Max('no_anggota'))['no_anggota__max']

        if last_no:
            # Ambil angka di akhir kode, misalnya KFS00012 → 12
            match = re.search(r'\d+', last_no)
            last_number = int(match.group()) if match else 0
        else:
            last_number = 0

        next_number = last_number + 1
        next_no_anggota = f"KFS{next_number:05d}"  # Format: KFS00001, KFS00002, dst

        existing_jenis_produk = Produk.objects.values_list('jenis_produk', flat=True).distinct()

        data = {
            'edit': False,
            'next_no_anggota': next_no_anggota,
            'existing_jenis_produk': existing_jenis_produk,
            'kap_kal': KAPANEWON_KALURAHAN,
        }
        return render(request, 'admin/anggota/form.html', data)

    def post(self, request):
        frm_nama_lengkap = request.POST.get('frm_nama_lengkap')
        frm_nik = request.POST.get('frm_nik')
        frm_jenis_kelamin = request.POST.get('frm_jenis_kelamin')
        frm_tempat_lahir = request.POST.get('frm_tempat_lahir')
        frm_tanggal_lahir = request.POST.get('frm_tanggal_lahir')
        frm_no_telpon = request.POST.get('frm_no_telpon')
        frm_alamat = request.POST.get('frm_alamat')
        frm_asal_korkal = request.POST.get('frm_asal_korkal')
        frm_asal_korkap = request.POST.get('frm_asal_korkap')

        # Ambil produk dari form
        products = []
        i = 0
        while True:
            nama_key = f'products[{i}][frm_nama_produk]'
            jenis_key = f'products[{i}][frm_jenis_produk]'

            if nama_key not in request.POST:
                break

            nama_produk = request.POST.get(nama_key)
            jenis_produk = request.POST.get(jenis_key)

            if nama_produk and jenis_produk:
                products.append({
                    'nama_produk': nama_produk,
                    'jenis_produk': jenis_produk
                })
            i += 1

        try:
            with transaction.atomic():
                # Ambil nilai no_anggota terbesar
                last_no = Anggota.objects.aggregate(Max('no_anggota'))['no_anggota__max']

                if last_no:
                    match = re.search(r'\d+', last_no)
                    max_number = int(match.group()) if match else 0
                else:
                    max_number = 0

                # Generate nomor anggota baru
                no_anggota_otomatis = f'KFS{max_number + 1:05d}'

                # Simpan anggota
                anggota = Anggota.objects.create(
                    no_anggota=no_anggota_otomatis,
                    nama_lengkap=frm_nama_lengkap,
                    nik=frm_nik,
                    jenis_kelamin=frm_jenis_kelamin,
                    tempat_lahir=frm_tempat_lahir,
                    tanggal_lahir=frm_tanggal_lahir,
                    no_telpon=frm_no_telpon,
                    alamat=frm_alamat,
                    asal_korkal=frm_asal_korkal,
                    asal_korkap=frm_asal_korkap,
                )

                # Simpan produk terkait
                for product in products:
                    Produk.objects.create(
                        anggota=anggota,
                        nama_produk=product['nama_produk'],
                        jenis_produk=product['jenis_produk'],
                    )

                messages.success(request, 'Data berhasil ditambahkan.')
                return redirect('admin:index_anggota')

        except Exception as e:
            print('Error = ', e)
            messages.error(request, 'Data gagal ditambahkan.')
            return redirect('admin:index_anggota')

class EditAnggotaView(View):
    def get(self, request, anggota_id):
        table = get_object_or_404(Anggota, anggota_id=anggota_id)
        produk_list = Produk.objects.filter(anggota=table).annotate(frm_nama_produk = F('nama_produk'),
frm_jenis_produk = F('jenis_produk')).values('produk_id', 'frm_nama_produk', 'frm_jenis_produk')
        existing_jenis_produk = Produk.objects.values_list('jenis_produk', flat=True).distinct()


        data = {
            'edit': True,
            'Anggota': table,
            'produk_list': list(produk_list),
            'existing_jenis_produk': existing_jenis_produk,
            'kap_kal': KAPANEWON_KALURAHAN,
        }
        return render(request, 'admin/anggota/form.html', data)

    def post(self, request, anggota_id):
        table = get_object_or_404(Anggota, anggota_id=anggota_id)

        data_anggota = {
            'nama_lengkap': request.POST.get('frm_nama_lengkap'),
            'no_anggota': request.POST.get('frm_no_anggota'),
            'nik': request.POST.get('frm_nik'),
            'jenis_kelamin': request.POST.get('frm_jenis_kelamin'),
            'tempat_lahir': request.POST.get('frm_tempat_lahir'),
            'tanggal_lahir': request.POST.get('frm_tanggal_lahir'),
            'no_telpon': request.POST.get('frm_no_telpon'),
            'alamat': request.POST.get('frm_alamat'),
            'asal_korkal': request.POST.get('frm_asal_korkal'),
            'asal_korkap': request.POST.get('frm_asal_korkap'),
        }

        products = []
        i = 0
        while True:
            nama_key = f'products[{i}][frm_nama_produk]'
            jenis_key = f'products[{i}][frm_jenis_produk]'
            if nama_key not in request.POST:
                break

            nama_produk = request.POST.get(nama_key)
            jenis_produk = request.POST.get(jenis_key)

            if nama_produk and jenis_produk:
                products.append({
                    'nama_produk': nama_produk,
                    'jenis_produk': jenis_produk
                })
            i += 1

        try:
            with transaction.atomic():
                for attr, value in data_anggota.items():
                    setattr(table, attr, value)
                table.save()

                Produk.objects.filter(anggota=table).delete()

                for product in products:
                    Produk.objects.create(
                        nama_produk=product['nama_produk'],
                        jenis_produk=product['jenis_produk'],
                        anggota=table
                    )

                messages.success(request, 'Data Berhasil diperbarui.')
                return redirect('admin:index_anggota')
        except Exception as e:
            print('Error:', e)
            messages.error(request, 'Gagal memperbarui Anggota.')
            return redirect('admin:index_anggota')


class ArchiveAnggotaView(View):
    def post(self, request, anggota_id):
        table = get_object_or_404(Anggota, anggota_id=anggota_id)
        
        try:
            with transaction.atomic():
                table.archived_at =  timezone.now()
                table.save()
                messages.success(request, 'Data berhasil diarsipkan.')
                return redirect('admin:index_anggota')
        except Exception as e:
            print('Error:', e)
            messages.error(request, 'Gagal mengarsipkan data.')
            return redirect('admin:index_anggota')

class RestoreAnggotaView(View):
    def post(self, request, anggota_id):
        # Menggunakan all_objects untuk mengakses data terarsip
        table = get_object_or_404(Anggota.objects, anggota_id=anggota_id)
        try:
            with transaction.atomic():
                table.archived_at = None
                table.save()
                messages.success(request, 'Data berhasil dikembalikan dari arsip.')
                return redirect('admin:index_anggota')
        except Exception as e:
            print('Error:', e)
            messages.error(request, 'Gagal mengembalikan data dari arsip.')
            return redirect('admin:index_anggota')

class HapusAnggotaView(View):
    def get(self, request, anggota_id):
        table = get_object_or_404(Anggota.objects, anggota_id=anggota_id)
        try:
            with transaction.atomic():
                table.delete()
                messages.success(request, 'Data Berhasil Dihapus')
                return redirect('admin:index_anggota')
        except Exception as e:
            print('Error = ', e)
            messages.error(request, 'Data Gagal Dihapus.')
            return redirect('admin:index_anggota')
