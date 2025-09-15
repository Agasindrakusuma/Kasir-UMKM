from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
import uuid

KAPANEWON_KALURAHAN = {
  "moyudan": ["Sumberrahayu","Sumbersari","Sumberagung","Sumberarum"],
  "minggir": ["Sendangagung","Sendangmulyo","Sendangrejo","Sendangsari","Sendangarum"],
  "seyegan": ["Margomulyo","Margodadi","Margokaton","Margoluwih","Margoagung"],
  "godean": ["Sidoagung","Sidoluhur","Sidomulyo","Sidomoyo","Sidomulyo","Sidokarto","Sidoarum"], 
  "gamping": ["Ambarketawang","Banyuraden","Balecatur","Nogotirto","Trihanggo"],
  "mlati": ["Sinduadi","Sendangadi","Tlogoadi","Tirtoadi","Sumberadi"],
  "depok": ["Caturtunggal","Maguwoharjo","Condongcatur"],
  "berbah": ["Sendangtirto","Tegaltirto","Kalitirto","Jogotirto"],
  "prambanan": ["Bokoharjo","Gayamharjo","Madurejo","Sambirejo","Sumberharjo","Wukirharjo"],
  "kalasan": ["Purwomartani","Tirtomartani","Tamanmartani","Selomartani"],
  "ngemplak": ["Bimomartani","Sindumartani","Umbulmartani","Wedomartani","Widodomartani"],
  "ngaglik": ["Sardonoharjo","Minomartani","Sinduharjo","Sariharjo","Sukoharjo","Donoharjo"],
  "sleman": ["Caturharjo","Triharjo","Tridadi","Pandowoharjo","Trimulyo"],
  "tempel": ["Banyurejo","Lumbungrejo","Margorejo","Merdikorejo","Mororejo","Pondokrejo","Sumberrejo","Tambakrejo"],
  "turi": ["Bangunkerto","Donokerto","Girikerto","Wonokerto"],
  "pakem": ["Purwobinangun","Candibinangun","Harjobinangun","Pakembinangun","Hargobinangun"],
  "cangkringan": ["Argomulyo","Wukirsari","Glagaharjo","Kepuharjo","Umbulharjo"]
}
# Create your models here.

JENIS_KELAMIN = [
    ('Laki-Laki', 'laki-laki'),
    ('Perempuan', 'perempuan'),
]

class AccountManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, username, password, **extra_fields):
        values = [email, username,]
        field_value_map = dict(zip(self.model.REQUIRED_FIELDS, values))
        for field_name, value in field_value_map.items():
            if not value:
                raise ValueError('The {} value must be set'.format(field_name))

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            username=username,            
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, username, password, **extra_fields)

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_verified', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        if extra_fields.get('is_verified') is not True:
            raise ValueError('Superuser must have is_verified=True.')

        return self._create_user(email, username, password, **extra_fields)

class Master_User(AbstractBaseUser):
    user_id = models.TextField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    email = models.EmailField(unique=True)
    username = models.CharField(unique=True, max_length=100)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    date_of_birth = models.DateField(blank=True, null=True)
    objects = AccountManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'is_superuser']



class StampIdentify(models.Model):
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True, default=None)
    status_at = models.CharField(max_length=255, null=True, blank=True)
    created_by = models.ForeignKey('Master_User', on_delete=models.RESTRICT, null=True, blank=True, related_name='created_%(class)s')
    updated_by = models.ForeignKey('Master_User', on_delete=models.RESTRICT, null=True, blank=True, related_name='updated_%(class)s')
    deleted_by = models.ForeignKey('Master_User', on_delete=models.RESTRICT, null=True, blank=True, related_name='deleted_%(class)s')
    archived_by = models.ForeignKey('Master_User', on_delete=models.RESTRICT, null=True, blank=True, related_name='archived_%(class)s')
    status_by = models.ForeignKey('Master_User', on_delete=models.RESTRICT, null=True, blank=True, related_name='status_%(class)s')

    class Meta:
        abstract = True


class Anggota(StampIdentify):
    anggota_id = models.TextField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    nama_lengkap = models.CharField(max_length=255)
    no_anggota = models.CharField(max_length=10, unique=True, blank=True)    
    nik = models.CharField(max_length=16)
    jenis_kelamin = models.CharField(max_length=255, choices=JENIS_KELAMIN)
    tempat_lahir = models.CharField(max_length=100, blank=True, null=True)
    tanggal_lahir = models.DateField(blank=True, null=True)
    no_telpon = models.CharField(max_length=14)
    alamat = models.TextField(max_length=255)
    asal_korkal= models.TextField(max_length=255)
    asal_korkap= models.TextField(max_length=255)

class Produk(StampIdentify):
    produk_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nama_produk = models.CharField(max_length=255)
    jenis_produk = models.CharField(max_length=255)
    anggota = models.ForeignKey(Anggota, on_delete=models.CASCADE, related_name='produk')

class Transaksi(StampIdentify):
    transaksi_id = models.TextField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    simpanan_produk = models.TextField(default="50.000", editable=False)
    simpanan_wajib = models.TextField(default="10.000")
    biaya_iuran = models.TextField(default="50.000")
    iuran = models.TextField(default="10.000")
    jangka_waktu = models.IntegerField(default=1)
    total_keseluruhan = models.TextField(default="0")  
    anggota_id = models.ForeignKey(Anggota, on_delete=models.RESTRICT, null=True, blank=True)
    produk_id = models.ForeignKey(Produk, on_delete=models.RESTRICT, null=True, blank=True)

    @staticmethod
    def currency_to_int(currency_str):
        try:
            return int(currency_str.replace('Rp.', '').replace('.', '').replace(',', '').strip())
        except (ValueError, AttributeError):
            return 0
