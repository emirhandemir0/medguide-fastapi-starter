"""SQLite document repository with parameterized queries and initial seed entries."""

import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

DEFAULT_DB_PATH = os.environ.get("MEDGUIDE_DB_PATH", "medguide.db")

SEED_DOCS = [
    (
        "Egzersiz Sırasında Ağrı Güvenliği",
        "Sağlıklı Yaşam Rehberi - Bölüm 1",
        "Hareket",
        "Egzersiz yaparken eklemde keskin ağrı, baş dönmesi veya uyuşma hissedilirse hareket derhal durdurulmalıdır. Hafif kas gerginliği normal olabilir ancak artan ağrı halinde sağlık profesyoneline danışılmalıdır.",
    ),
    (
        "İlaç Kullanma Talimatı (KT) Okuma İlkeleri",
        "Genel İlaç Bilgilendirme Şablonu",
        "İlaç Rehberi",
        "Her ilacın onaylı kullanma talimatında endikasyonlar, olası yan etkiler, saklama koşulları ve dikkat edilmesi gereken durumlar yer alır. Doz değişikliği veya ilaç bırakma kararı yalnızca hekim kontrolünde alınmalıdır.",
    ),
    (
        "Günlük Su Tüketimi ve Uyku Düzeni",
        "Sağlıklı Yaşam Rehberi - Bölüm 3",
        "Yaşam Tarzı",
        "Düzenli uyku saatleri ve gün içine yayılmış yeterli sıvı tüketimi fiziksel toparlanmayı ve günlük odaklanmayı destekler. Kafein tüketiminin akşam saatlerinde sınırlandırılması önerilir.",
    ),
]


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS guide_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                source TEXT NOT NULL,
                category TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM guide_documents").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO guide_documents (title, source, category, content) VALUES (?, ?, ?, ?)",
                SEED_DOCS,
            )
        conn.commit()


@contextmanager
def get_conn(db_path: str = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def list_documents(db_path: str = DEFAULT_DB_PATH) -> list[dict]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT id, title, source, category, content, created_at FROM guide_documents ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def create_document(
    title: str, source: str, category: str, content: str, db_path: str = DEFAULT_DB_PATH
) -> dict:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO guide_documents (title, source, category, content) VALUES (?, ?, ?, ?)",
            (title.strip(), source.strip(), category.strip(), content.strip()),
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, title, source, category, content, created_at FROM guide_documents WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return dict(row)


def get_category_stats(db_path: str = DEFAULT_DB_PATH) -> dict:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT category, COUNT(*) AS cnt FROM guide_documents GROUP BY category ORDER BY cnt DESC"
        ).fetchall()
        categories = {r["category"]: r["cnt"] for r in rows}
        return {"total_documents": sum(categories.values()), "categories": categories}
