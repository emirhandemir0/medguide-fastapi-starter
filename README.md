# MedGuide FastAPI Starter — Kural Tabanlı Tarama & Kaynak Atıflı Rehber Arama API

[![CI](https://github.com/emirhandemir0/medguide-fastapi-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/emirhandemir0/medguide-fastapi-starter/actions/workflows/ci.yml)

**Python FastAPI + Pydantic v2 + SQLite + TF-IDF** ile geliştirilmiş; deterministik acil durum taraması ve kaynak atıflı doküman arama mimarisini gösteren modüler başlangıç API'si.

> **Önemli Not / Yasal Uyarı:** Bu depo yalnızca yazılım mimarisi ve eğitim amaçlı bir şablondur. **Tıbbi teşhis, tedavi veya ilaç tavsiyesi vermez.** Acil bir durumda daima 112'yi arayın veya bir sağlık kuruluşuna başvurun.

---

## Mimari Akış

```mermaid
flowchart LR
    REQ["İstek (Şikayet / Arama)"] --> RULE["1. Kural Tabanlı Kırmızı Bayrak Motoru\n(Deterministik Güvenlik Kontrolü)"]
    RULE -->|Acil Belirti| EMERG["Acil Yönlendirme (112)"]
    RULE -->|Acil Değil| ROUTE["Genel Poliklinik Önerisi"]
    REQ --> SEARCH["2. TF-IDF Kosinüs Benzerlik Arama\n(SQLite Doküman İndeksi)"]
    SEARCH --> CITE["Kaynak Atıflı Alıntı & Skor"]
```

---

## Uç Noktalar

| Yöntem | Uç Nokta | Açıklama |
|---|---|---|
| `GET` | `/health` | Servis sağlık durumu |
| `POST` | `/api/v1/triage/check` | Belirti metnine göre deterministik acil tarama + genel yönlendirme |
| `GET` | `/api/v1/docs` | İndeksteki rehber dokümanlarını listeler |
| `POST` | `/api/v1/docs` | Yeni rehber dokümanı ekler |
| `GET` | `/api/v1/docs/search?q=...&limit=3` | Türkçe uyumlu TF-IDF ile kaynak atıflı arama yapar |

---

## Kurulum ve Testler

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Testleri çalıştır:
pytest -v

# API sunucusunu başlat:
uvicorn app.main:app --reload
```

- Swagger arayüzü: `http://127.0.0.1:8000/docs`

---

## Lisans

MIT — [Emirhan Demir](https://github.com/emirhandemir0)
