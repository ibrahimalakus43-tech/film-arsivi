import json
import os
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
DOSYA_ADI = "arsiv.json"

def verileri_yukle():
    if os.path.exists(DOSYA_ADI):
        try:
            with open(DOSYA_ADI, "r", encoding="utf-8") as dosya:
                return json.load(dosya)
        except json.JSONDecodeError:
            return []
    return []

def verileri_kaydet(arsiv):
    with open(DOSYA_ADI, "w", encoding="utf-8") as dosya:
        json.dump(arsiv, dosya, ensure_ascii=False, indent=4)

HTML_SABLON = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Film & Kitap Arşivim</title>
    <style>
        body { font-family: sans-serif; background: #121212; color: white; padding: 15px; max-width: 500px; margin: auto; }
        h1 { text-align: center; color: #f5c518; font-size: 24px; }
        .form-kutu { background: #1e1e1e; padding: 15px; border-radius: 10px; display: flex; flex-direction: column; gap: 10px; margin-bottom: 20px; }
        .arama-kutu { display: flex; gap: 8px; margin-bottom: 20px; }
        .arama-kutu input { flex: 1; }
        input, select, button { padding: 12px; border-radius: 6px; border: 1px solid #333; background: #2c2c2c; color: white; font-size: 16px; }
        button { background: #f5c518; color: #121212; font-weight: bold; border: none; cursor: pointer; }
        .temizle-btn { background: #444; color: white; padding: 12px; text-decoration: none; border-radius: 6px; font-weight: bold; display: flex; align-items: center; }
        .kart { background: #1e1e1e; padding: 15px; border-radius: 8px; margin-bottom: 12px; border-left: 4px solid #f5c518; display: flex; justify-content: space-between; align-items: center; }
        .kart h3 { margin: 0 0 5px 0; font-size: 18px; }
        .kart p { margin: 3px 0; color: #bbb; font-size: 14px; }
        .etiket { background: #333; color: #f5c518; padding: 2px 6px; border-radius: 4px; font-size: 12px; }
        .sil-btn { background: #e50914; color: white; padding: 8px 12px; text-decoration: none; border-radius: 5px; font-size: 14px; font-weight: bold; }
        .bos-mesaj { text-align: center; color: #888; margin-top: 20px; }
    </style>
</head>
<body>
    <h1>🎬 Film & Kitap Arşivim</h1>
    
    <!-- Yeni Kayıt Ekleme Formu -->
    <form class="form-kutu" action="/ekle" method="POST">
        <input type="text" name="baslik" placeholder="Film veya Kitap Adı..." required>
        <select name="tur">
            <option value="Film">🎬 Film</option>
            <option value="Kitap">📚 Kitap</option>
            <option value="Dizi">📺 Dizi</option>
        </select>
        <select name="durum">
            <option value="İzlendi">✅ İzlendi / Okundu</option>
            <option value="İzlenecek">⏳ İzlenecek / Okunacak</option>
        </select>
        <select name="puan">
            <option value="5">⭐⭐⭐⭐⭐ (5/5)</option>
            <option value="4">⭐⭐⭐⭐ (4/5)</option>
            <option value="3">⭐⭐⭐ (3/5)</option>
            <option value="2">⭐⭐ (2/5)</option>
            <option value="1">⭐ (1/5)</option>
        </select>
        <input type="text" name="not" placeholder="Kısa notun...">
        <button type="submit">Arşive Ekle</button>
    </form>

    <!-- İsimle Arama Çubuğu -->
    <form class="arama-kutu" action="/" method="GET">
        <input type="text" name="q" value="{{ arama_kelimesi }}" placeholder="🔍 Arşivde isim ara...">
        <button type="submit">Ara</button>
        {% if arama_kelimesi %}
            <a href="/" class="temizle-btn">X</a>
        {% endif %}
    </form>

    <!-- Listeleme Alanı -->
    {% if arsiv %}
        {% for oge in arsiv %}
        <div class="kart">
            <div>
                <h3>{{ oge.baslik }} <span class="etiket">{{ oge.tur }}</span></h3>
                <p>{{ oge.durum }} | Puan: {{ oge.puan }}/5</p>
                {% if oge.not %}<p>📝 {{ oge.not }}</p>{% endif %}
            </div>
            <a href="/sil/{{ oge.gercek_index }}" class="sil-btn">Sil</a>
        </div>
        {% endfor %}
    {% else %}
        <p class="bos-mesaj">Gösterilecek kayıt bulunamadı.</p>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def ana_sayfa():
    arsiv = verileri_yukle()
    arama_kelimesi = request.args.get("q", "").strip()
    
    filtrelenmis_arsiv = []
    for index, oge in enumerate(arsiv):
        oge_kopya = oge.copy()
        oge_kopya["gercek_index"] = index
        if arama_kelimesi == "" or arama_kelimesi.lower() in oge["baslik"].lower():
            filtrelenmis_arsiv.append(oge_kopya)
            
    return render_template_string(HTML_SABLON, arsiv=filtrelenmis_arsiv, arama_kelimesi=arama_kelimesi)

@app.route("/ekle", methods=["POST"])
def ekle():
    arsiv = verileri_yukle()
    arsiv.append({
        "baslik": request.form.get("baslik"),
        "tur": request.form.get("tur"),
        "durum": request.form.get("durum"),
        "puan": request.form.get("puan"),
        "not": request.form.get("not")
    })
    verileri_kaydet(arsiv)
    return redirect("/")

@app.route("/sil/<int:index>")
def sil(index):
    arsiv = verileri_yukle()
    if 0 <= index < len(arsiv):
        arsiv.pop(index)
        verileri_kaydet(arsiv)
    return redirect("/")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
  
