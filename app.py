from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///evcil_hayvan.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
db = SQLAlchemy(app)

# Veritabanı Tablomuz
class EvcilHayvan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    isim = db.Column(db.String(50), nullable=False)
    tur = db.Column(db.String(50), nullable=False)
    yas = db.Column(db.String(20), nullable=False)
    aciklama = db.Column(db.Text, nullable=False)
    iletisim = db.Column(db.String(100), nullable=False)
    resim_url = db.Column(db.String(500), nullable=True)
    durum = db.Column(db.String(30), default='Sahiplendirilmeyi Bekliyor')

# Ana Sayfa
@app.route('/')
def index():
    # URL'den arama kelimesini al (?q=...)
    query = request.args.get('q')
    
    if query:
        # İsimde veya türde arama kelimesi geçenleri filtrele
        hayvanlar = EvcilHayvan.query.filter(
            or_(
                EvcilHayvan.isim.ilike(f'%{query}%'),
                EvcilHayvan.tur.ilike(f'%{query}%')
            )
        ).all()
    else:
        # Arama yoksa hepsini getir
        hayvanlar = EvcilHayvan.query.all()
        
    return render_template('index.html', hayvanlar=hayvanlar, query=query)

# Yeni Hayvan Ekleme Sayfası (Formu Göster)
@app.route('/yeni')
def yeni_ilan():
    return render_template('ekle.html')

# Formdan Gelen Verileri Kaydetme (POST İşlemi)
@app.route('/ekle', methods=['POST'])
def ekle():
    # Formdan gelen metin verilerini al
    isim = request.form.get('isim')
    tur = request.form.get('tur')
    yas = request.form.get('yas')
    aciklama = request.form.get('aciklama')
    iletisim = request.form.get('iletisim')

    # Dosya yükleme işlemi
    dosya = request.files.get('resim_dosyasi')
    resim_yolu = None 

    if dosya and dosya.filename != '':
        # Dosyanın uzantısını al (örn: .jpg, .png, .jpeg)
        uzanti = os.path.splitext(dosya.filename)[1].lower()
        
        # Türkçe karakter ve boşluk sorununu çözmek için rastgele bir isim üret
        benzersiz_isim = str(uuid.uuid4()) + uzanti
        
        # Klasörü oluştur (yoksa)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Dosyayı yeni benzersiz ismiyle kaydet
        kayit_yolu = os.path.join(app.config['UPLOAD_FOLDER'], benzersiz_isim)
        dosya.save(kayit_yolu)
        
        resim_yolu = benzersiz_isim

    # Yeni hayvan objesini oluştur
    yeni_hayvan = EvcilHayvan(
        isim=isim, 
        tur=tur, 
        yas=yas, 
        aciklama=aciklama, 
        iletisim=iletisim, 
        resim_url=resim_yolu 
    )
    
    db.session.add(yeni_hayvan)
    db.session.commit()

    return redirect(url_for('index'))
# Hayvanın Durumunu Güncelleme (Sahiplendirildi olarak işaretle)
@app.route('/sahiplendir/<int:id>')
def sahiplendir(id):
    hayvan = EvcilHayvan.query.get_or_404(id)
    hayvan.durum = 'Sahiplendirildi 🎉' # Durumu değiştir
    db.session.commit() # Veritabanına kaydet
    return redirect(url_for('index')) # Ana sayfaya dön

# Hayvan İlanını Silme
@app.route('/sil/<int:id>')
def sil(id):
    hayvan = EvcilHayvan.query.get_or_404(id)
    db.session.delete(hayvan) # Veritabanından sil
    db.session.commit() # Değişikliği onayla
    return redirect(url_for('index')) # Ana sayfaya dön

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)