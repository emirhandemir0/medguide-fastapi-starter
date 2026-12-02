"""Deterministic red-flag safety rule engine (never delegated to an LLM)."""

from app.schemas import TriageResponse

DISCLAIMER = (
    "Bu sonuç yalnızca bilgilendirme ve yönlendirme amaçlıdır; tıbbi teşhis veya tedavi yerine geçmez."
)

RED_FLAG_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("gogus_agrisi_ve_nefes_darligi", ("göğüs ağrısı", "nefes darlığı")),
    ("gogus_sikismasi", ("göğüste sıkışma", "sol kola vuran")),
    ("inme_belirtisi", ("ani konuşma bozukluğu", "yüzde kayma", "konuşamıyorum")),
    ("bilinc_kaybi", ("bilinç kaybı", "bayılma", "bayıldım")),
    ("siddetli_kanama", ("şiddetli kanama", "durmayan kanama")),
]

DEPARTMENT_ROUTES: list[tuple[str, tuple[str, ...], str]] = [
    (
        "Fiziksel Tıp ve Rehabilitasyon / Ortopedi",
        ("diz", "bel", "omuz", "eklem", "sırt", "kas", "burkulma", "boyun"),
        "Hareket sistemi şikayetlerinde değerlendirme için poliklinik muayenesi önerilir; ağrı artarsa aktiviteyi durdurun.",
    ),
    (
        "Kulak Burun Boğaz (KBB)",
        ("boğaz", "kulak", "sinüs", "burun tıkanıklığı", "yutkunma"),
        "Kulak, burun ve boğaz kaynaklı şikayetler için KBB veya aile hekimliği değerlendirmesi uygundur.",
    ),
    (
        "Nöroloji",
        ("baş ağrısı", "migren", "baş dönmesi", "uyuşma"),
        "Tekrarlayan baş ağrısı veya baş dönmesi durumlarında nöroloji ya da aile hekimi görüşü önerilir.",
    ),
]


def normalize_tr(text: str) -> str:
    return text.replace("İ", "i").replace("I", "ı").lower().strip()


def evaluate_triage(complaint: str, duration_days: int) -> TriageResponse:
    norm = normalize_tr(complaint)

    # 1. Deterministic red-flag check runs first.
    matched_red_flags: list[str] = []
    for rule_name, keywords in RED_FLAG_RULES:
        if rule_name == "gogus_agrisi_ve_nefes_darligi":
            if all(kw in norm for kw in keywords):
                matched_red_flags.append(rule_name)
        elif any(kw in norm for kw in keywords):
            matched_red_flags.append(rule_name)

    if matched_red_flags:
        return TriageResponse(
            is_emergency=True,
            urgency="acil_112",
            suggested_department="Acil Servis (112)",
            matched_rules=matched_red_flags,
            guidance="Kırmızı bayrak belirti tespit edildi. Lütfen vakit kaybetmeden 112 Acil Servis ile iletişime geçin veya en yakın acil servise başvurun.",
            disclaimer=DISCLAIMER,
        )

    # 2. Non-emergency department routing.
    for department, keywords, note in DEPARTMENT_ROUTES:
        if any(kw in norm for kw in keywords):
            urgency = "yakin_zamanda" if duration_days >= 7 else "aile_hekimi_veya_poliklinik"
            return TriageResponse(
                is_emergency=False,
                urgency=urgency,
                suggested_department=department,
                matched_rules=[f"route:{department}"],
                guidance=note,
                disclaimer=DISCLAIMER,
            )

    return TriageResponse(
        is_emergency=False,
        urgency="aile_hekimi",
        suggested_department="Aile Hekimliği / Dahiliye",
        matched_rules=["default_primary_care"],
        guidance="Ön değerlendirme için öncelikle aile hekiminize başvurmanız önerilir.",
        disclaimer=DISCLAIMER,
    )
