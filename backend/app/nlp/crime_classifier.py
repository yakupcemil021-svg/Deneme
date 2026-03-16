"""
Türkçe haber metinleri için anahtar kelime tabanlı suç sınıflandırıcı.
Başlıkta geçen eşleşmeler içeriğe göre 2x ağırlık alır.
"""
from typing import Tuple, Dict, Optional

# Her suç türü için: etiket, anahtar kelimeler, ağırlık, renk
CRIME_PATTERNS: Dict[str, dict] = {
    "cinayet": {
        "label": "Cinayet",
        "keywords": [
            "cinayet", "öldürüldü", "öldürme", "katil", "kasten öldürme",
            "hayatını kaybetti", "cansız bedeni bulundu", "cesedi bulundu",
            "katledildi", "bıçaklanarak hayatını kaybetti", "kurşunlanarak öldürüldü",
            "boğularak öldürüldü", "yakılarak öldürüldü",
        ],
        "weight": 1.0,
        "color": "#FF0000",
    },
    "silahlı_saldırı": {
        "label": "Silahlı Saldırı",
        "keywords": [
            "silahlı saldırı", "ateş açıldı", "kurşunlandı", "tabancayla vuruldu",
            "pompalı tüfek", "silahla yaralandı", "silahlı kavga", "silah sesleri",
            "kurşun yağdı", "ateş açtı",
        ],
        "weight": 0.9,
        "color": "#FF4500",
    },
    "hırsızlık": {
        "label": "Hırsızlık / Gasp",
        "keywords": [
            "hırsızlık", "hırsız", "gasp", "kapkaç", "yankesici",
            "ev hırsızlığı", "araç hırsızlığı", "iş yeri soygunu", "soygun",
            "yağma", "çantasını kaptı", "çaldı", "market hırsızlığı",
            "otomobil çaldı", "motosiklet çaldı",
        ],
        "weight": 0.8,
        "color": "#FF8C00",
    },
    "uyuşturucu": {
        "label": "Uyuşturucu",
        "keywords": [
            "uyuşturucu", "esrar", "eroin", "kokain", "bonzai",
            "metamfetamin", "uyuşturucu operasyonu", "uyuşturucu taciri",
            "uyuşturucu satıcısı", "uyuşturucuyla yakalandı", "uyuşturucu ele geçirildi",
        ],
        "weight": 0.8,
        "color": "#9400D3",
    },
    "darp": {
        "label": "Darp / Yaralama",
        "keywords": [
            "darp", "dövdü", "dövüldü", "bıçaklandı", "yaralandı",
            "saldırıya uğradı", "yumruklandı", "kavga", "hastaneye kaldırıldı",
            "bıçakla saldırdı", "falçatayla yaraladı",
        ],
        "weight": 0.7,
        "color": "#FF6347",
    },
    "dolandırıcılık": {
        "label": "Dolandırıcılık",
        "keywords": [
            "dolandırıcılık", "dolandırdı", "sahte evrak", "vurgun",
            "telefon dolandırıcısı", "kredi kartı dolandırıcılığı",
            "sahte para", "zimmet", "sahte kimlik", "internetten dolandırdı",
        ],
        "weight": 0.7,
        "color": "#DAA520",
    },
    "terör": {
        "label": "Terör",
        "keywords": [
            "terör saldırısı", "bombalı saldırı", "terörü", "PKK",
            "DEAŞ", "IŞİD", "silahlı örgüt", "terör eylemi",
            "bomba düzeneği", "el yapımı patlayıcı", "EYP",
        ],
        "weight": 1.0,
        "color": "#8B0000",
    },
    "trafik": {
        "label": "Trafik Kazası",
        "keywords": [
            "trafik kazası", "zincirleme kaza", "çarpıştı", "devrildi",
            "takla attı", "köprüden düştü", "bariyere çarptı",
            "tır devrildi", "otobüs devrildi", "kaza yapan araç",
        ],
        "weight": 0.5,
        "color": "#4169E1",
    },
    "yangın": {
        "label": "Yangın",
        "keywords": [
            "yangın çıktı", "ev yandı", "iş yeri yandı", "araç yandı",
            "alev aldı", "kül oldu", "yangına müdahale", "itfaiye ekipleri",
            "çıkan yangında", "orman yangını",
        ],
        "weight": 0.5,
        "color": "#FF6600",
    },
    "kaçakçılık": {
        "label": "Kaçakçılık",
        "keywords": [
            "kaçakçılık", "kaçak göçmen", "insan kaçakçısı", "silah kaçakçısı",
            "uyuşturucu kaçakçılığı", "kaçakçılık operasyonu", "göçmen kaçakçısı",
            "düzensiz göçmen", "lastik bot",
        ],
        "weight": 0.75,
        "color": "#696969",
    },
    "cinsel_suç": {
        "label": "Cinsel Suç",
        "keywords": [
            "cinsel saldırı", "cinsel taciz", "tecavüz", "cinsel istismar",
            "müstehcen", "fuhuş", "cinsel şiddet",
        ],
        "weight": 0.9,
        "color": "#C71585",
    },
    "organize_suç": {
        "label": "Organize Suç",
        "keywords": [
            "organize suç", "çete", "mafya", "suç örgütü",
            "organize suç örgütü", "haraç", "koruma parası", "fidye",
        ],
        "weight": 0.85,
        "color": "#4B0082",
    },
}

# Suçla ilgisiz olduğuna işaret eden filtre kelimeler
EXCLUDE_KEYWORDS = [
    "roman", "dizi", "film", "oyun", "sergi", "müze", "kitap",
    "tiyatro", "konser", "festival", "karikatür", "animasyon",
]


def classify_crime(title: str, content: str = "") -> Tuple[Optional[str], str, float]:
    """
    Haberi suç türüne göre sınıflandırır.

    Döndürür: (crime_type_key, crime_label, confidence)
    Suçla ilgisi yoksa: (None, "", 0.0)
    """
    text_full = (title + " " + (content or "")).lower()
    title_lower = title.lower()

    # Suçla ilgisiz içerik filtresi
    if any(exc in text_full for exc in EXCLUDE_KEYWORDS):
        crime_count = sum(
            1 for data in CRIME_PATTERNS.values()
            for kw in data["keywords"] if kw in text_full
        )
        if crime_count == 0:
            return None, "", 0.0

    best_type: Optional[str] = None
    best_score: float = 0.0

    for crime_type, data in CRIME_PATTERNS.items():
        score = 0.0
        matches = 0

        for keyword in data["keywords"]:
            if keyword in title_lower:
                score += data["weight"] * 2.0   # başlık eşleşmesi daha değerli
                matches += 1
            elif keyword in text_full:
                score += data["weight"]
                matches += 1

        if matches > 0:
            normalized = min(score / (data["weight"] * 4), 1.0)
            if normalized > best_score:
                best_score = normalized
                best_type = crime_type

    if best_type and best_score >= 0.2:
        return best_type, CRIME_PATTERNS[best_type]["label"], round(best_score, 3)

    return None, "", 0.0


def get_crime_color(crime_type: str) -> str:
    return CRIME_PATTERNS.get(crime_type, {}).get("color", "#808080")


def get_all_crime_types() -> Dict[str, dict]:
    return {
        k: {"label": v["label"], "color": v["color"]}
        for k, v in CRIME_PATTERNS.items()
    }
