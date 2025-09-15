from django.urls import path
from django.conf.urls import include  # optional, tergantung penggunaan
from django.conf.urls import url
from .views import views
from .views import anggota
from .views import transaksi
from .views import login
from .views import laporan




app_name = 'admin'


urlpatterns = [
    path('anggota/', include([
        path('', anggota.AnggotaView.as_view(), name='index_anggota'),
        path('tambah/', anggota.TambahAnggotaView.as_view(), name='tambah_anggota'),
        path('edit/<str:anggota_id>/', anggota.EditAnggotaView.as_view(), name='edit_anggota'),
        path('arsip/', anggota.ArsipDataAnggotaView.as_view(), name='arsip_anggota'),
        path('arsip/<str:anggota_id>/', anggota.ArchiveAnggotaView.as_view(), name='archive_anggota'),
        path('restore/<str:anggota_id>/', anggota.RestoreAnggotaView.as_view(), name='restore_anggota'),
        path('hapus/<str:anggota_id>/', anggota.HapusAnggotaView.as_view(), name='hapus_anggota'),
    
    ])),

    path('transaksi/', include([
        path('', transaksi.TransaksiView.as_view(), name='index_transaksi'),
        path('tambah/', transaksi.TambahTransaksiView.as_view(), name='tambah_transaksi'),
        path('edit/<str:transaksi_id>/', transaksi.EditTransaksiView.as_view(), name='edit_transaksi'),
        path('arsip/', transaksi.ArsipDataTransaksiView.as_view(), name='arsip_transaksi'),
        path('arsip/<str:transaksi_id>/', transaksi.ArchiveTransaksiView.as_view(), name='archive_transaksi'),
        path('restore/<str:transaksi_id>/', transaksi.RestoreTransaksiView.as_view(), name='restore_transaksi'),
        path('hapus/<str:transaksi_id>/', transaksi.HapusTransaksiView.as_view(), name='hapus_transaksi'),    
    ])),
    
    path('laporan/', include([
        path('anggota/<str:anggota_id>/', laporan.LaporanAnggota.as_view(), name='index_laporan_anggota'),
        path('modal/<str:anggota_id>/', laporan.Modal.as_view(), name='modal_laporan_anggota'),
        path('modal/transaksi/<str:transaksi_id>/', laporan.ModalTransaksi.as_view(), name='modal_laporan_transaksi'),
        path('setoran/<str:transaksi_id>/', laporan.LaporanSetoran.as_view(), name='index_laporan_setoran'),
    ])),

    path('', login.IndexView.as_view(), name = 'index_login'),
    path('logout/', login.LogoutViews.as_view(), name = 'logout'),
    
]