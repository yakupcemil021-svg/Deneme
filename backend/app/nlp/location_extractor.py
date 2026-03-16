"""
Türkçe haber metinlerinden il, ilçe ve mahalle bilgisi çıkarır.
Tüm 81 il ve büyük ilçeler dahildir.
"""
import re
from dataclasses import dataclass, field
from typing import Optional, Dict, Tuple, List


@dataclass
class Location:
    province: Optional[str] = None
    district: Optional[str] = None
    neighborhood: Optional[str] = None
    raw_text: Optional[str] = None


# 81 Türkiye İli
PROVINCES: List[str] = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Amasya", "Ankara",
    "Antalya", "Artvin", "Aydın", "Balıkesir", "Bilecik", "Bingöl",
    "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum",
    "Denizli", "Diyarbakır", "Edirne", "Elazığ", "Erzincan", "Erzurum",
    "Eskişehir", "Gaziantep", "Giresun", "Gümüşhane", "Hakkari", "Hatay",
    "Isparta", "Mersin", "İstanbul", "İzmir", "Kars", "Kastamonu",
    "Kayseri", "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya",
    "Malatya", "Manisa", "Kahramanmaraş", "Mardin", "Muğla", "Muş",
    "Nevşehir", "Niğde", "Ordu", "Rize", "Sakarya", "Samsun", "Siirt",
    "Sinop", "Sivas", "Tekirdağ", "Tokat", "Trabzon", "Tunceli",
    "Şanlıurfa", "Uşak", "Van", "Yozgat", "Zonguldak", "Aksaray",
    "Bayburt", "Karaman", "Kırıkkale", "Batman", "Şırnak", "Bartın",
    "Ardahan", "Iğdır", "Yalova", "Karabük", "Kilis", "Osmaniye", "Düzce",
]

# İl → İlçe listesi (en büyük iller için kapsamlı)
DISTRICTS: Dict[str, List[str]] = {
    "Ankara": [
        "Altındağ", "Çankaya", "Etimesgut", "Gölbaşı", "Keçiören", "Mamak",
        "Pursaklar", "Sincan", "Yenimahalle", "Akyurt", "Ayaş", "Bala",
        "Beypazarı", "Çamlıdere", "Elmadağ", "Evren", "Güdül", "Haymana",
        "Kalecik", "Kazan", "Kızılcahamam", "Nallıhan", "Polatlı", "Şereflikoçhisar",
    ],
    "İstanbul": [
        "Adalar", "Arnavutköy", "Ataşehir", "Avcılar", "Bağcılar", "Bahçelievler",
        "Bakırköy", "Başakşehir", "Bayrampaşa", "Beşiktaş", "Beykoz", "Beylikdüzü",
        "Beyoğlu", "Büyükçekmece", "Çatalca", "Çekmeköy", "Esenler", "Esenyurt",
        "Eyüpsultan", "Fatih", "Gaziosmanpaşa", "Güngören", "Kadıköy", "Kağıthane",
        "Kartal", "Küçükçekmece", "Maltepe", "Pendik", "Sancaktepe", "Sarıyer",
        "Silivri", "Sultanbeyli", "Sultangazi", "Şile", "Şişli", "Tuzla",
        "Ümraniye", "Üsküdar", "Zeytinburnu",
    ],
    "İzmir": [
        "Aliağa", "Balçova", "Bayındır", "Bayraklı", "Bergama", "Beydağ",
        "Bornova", "Buca", "Çeşme", "Çiğli", "Dikili", "Foça", "Gaziemir",
        "Güzelbahçe", "Karabağlar", "Karaburun", "Karşıyaka", "Kemalpaşa",
        "Kınık", "Kiraz", "Konak", "Menderes", "Menemen", "Narlıdere",
        "Ödemiş", "Seferihisar", "Selçuk", "Tire", "Torbalı", "Urla",
    ],
    "Bursa": [
        "Büyükorhan", "Gemlik", "Gürsu", "Harmancık", "İnegöl", "İznik",
        "Karacabey", "Keles", "Kestel", "Mudanya", "Mustafakemalpaşa",
        "Nilüfer", "Orhaneli", "Orhangazi", "Osmangazi", "Yenişehir", "Yıldırım",
    ],
    "Antalya": [
        "Akseki", "Aksu", "Alanya", "Döşemealtı", "Elmalı", "Finike",
        "Gazipaşa", "Gündoğmuş", "İbradı", "Kaş", "Kemer", "Kepez",
        "Konyaaltı", "Korkuteli", "Kumluca", "Manavgat", "Muratpaşa", "Serik",
    ],
    "Adana": [
        "Aladağ", "Ceyhan", "Çukurova", "Feke", "İmamoğlu", "Karaisalı",
        "Karataş", "Kozan", "Pozantı", "Saimbeyli", "Sarıçam", "Seyhan",
        "Tufanbeyli", "Yumurtalık", "Yüreğir",
    ],
    "Gaziantep": [
        "Araban", "İslahiye", "Karkamış", "Nizip", "Nurdağı",
        "Oğuzeli", "Şahinbey", "Şehitkamil", "Yavuzeli",
    ],
    "Konya": [
        "Ahırlı", "Akören", "Akşehir", "Altınekin", "Beyşehir", "Bozkır",
        "Cihanbeyli", "Çeltik", "Çumra", "Derbent", "Derebucak", "Doğanhisar",
        "Emirgazi", "Ereğli", "Güneysınır", "Hadim", "Halkapınar", "Hüyük",
        "Ilgın", "Kadınhanı", "Karapınar", "Karatay", "Kulu", "Meram",
        "Sarayönü", "Selçuklu", "Seydişehir", "Taşkent", "Tuzlukçu",
        "Yalıhüyük", "Yunak",
    ],
    "Kayseri": [
        "Akkışla", "Bünyan", "Develi", "Felahiye", "Hacılar", "İncesu",
        "Kocasinan", "Melikgazi", "Özvatan", "Pınarbaşı", "Sarıoğlan",
        "Sarız", "Talas", "Tomarza", "Yahyalı", "Yeşilhisar",
    ],
    "Mersin": [
        "Akdeniz", "Anamur", "Aydıncık", "Bozyazı", "Çamlıyayla", "Erdemli",
        "Gülnar", "Mezitli", "Mut", "Silifke", "Tarsus", "Toroslar", "Yenişehir",
    ],
    "Diyarbakır": [
        "Bağlar", "Bismil", "Çermik", "Çınar", "Çüngüş", "Dicle",
        "Eğil", "Ergani", "Hani", "Hazro", "Kayapınar", "Kocaköy",
        "Kulp", "Lice", "Silvan", "Sur", "Yenişehir",
    ],
    "Samsun": [
        "Alaçam", "Asarcık", "Atakum", "Ayvacık", "Bafra", "Canik",
        "Çarşamba", "Havza", "İlkadım", "Kavak", "Ladik", "Ondokuzmayıs",
        "Salıpazarı", "Tekkeköy", "Terme", "Vezirköprü", "Yakakent",
    ],
    "Trabzon": [
        "Akçaabat", "Araklı", "Arsin", "Beşikdüzü", "Çarşıbaşı", "Çaykara",
        "Dernekpazarı", "Düzköy", "Hayrat", "Köprübaşı", "Maçka",
        "Of", "Ortahisar", "Sürmene", "Şalpazarı", "Tonya", "Vakfıkebir", "Yomra",
    ],
    "Kocaeli": [
        "Başiskele", "Çayırova", "Darıca", "Derince", "Dilovası",
        "Gebze", "Gölcük", "İzmit", "Kandıra", "Karamürsel", "Kartepe", "Körfez",
    ],
    "Sakarya": [
        "Adapazarı", "Akyazı", "Arifiye", "Erenler", "Ferizli", "Geyve",
        "Hendek", "Karapürçek", "Karasu", "Kaynarca", "Kocaali", "Mithatpaşa",
        "Pamukova", "Sapanca", "Serdivan", "Söğütlü", "Taraklı",
    ],
}

# İl merkez koordinatları (varsayılan geocode için)
PROVINCE_COORDS: Dict[str, Tuple[float, float]] = {
    "Adana": (37.0000, 35.3213), "Adıyaman": (37.7648, 38.2786),
    "Afyonkarahisar": (38.7507, 30.5567), "Ağrı": (39.7191, 43.0503),
    "Amasya": (40.6499, 35.8353), "Ankara": (39.9334, 32.8597),
    "Antalya": (36.8969, 30.7133), "Artvin": (41.1828, 41.8183),
    "Aydın": (37.8560, 27.8416), "Balıkesir": (39.6484, 27.8826),
    "Bilecik": (40.1500, 29.9833), "Bingöl": (38.8854, 40.4983),
    "Bitlis": (38.4006, 42.1095), "Bolu": (40.7394, 31.6061),
    "Burdur": (37.7201, 30.2900), "Bursa": (40.1885, 29.0610),
    "Çanakkale": (40.1553, 26.4142), "Çankırı": (40.6013, 33.6134),
    "Çorum": (40.5506, 34.9556), "Denizli": (37.7765, 29.0864),
    "Diyarbakır": (37.9144, 40.2306), "Edirne": (41.6818, 26.5623),
    "Elazığ": (38.6810, 39.2264), "Erzincan": (39.7500, 39.5000),
    "Erzurum": (39.9055, 41.2658), "Eskişehir": (39.7767, 30.5206),
    "Gaziantep": (37.0662, 37.3833), "Giresun": (40.9128, 38.3895),
    "Gümüşhane": (40.4608, 39.4814), "Hakkari": (37.5764, 43.7408),
    "Hatay": (36.4018, 36.3498), "Isparta": (37.7648, 30.5566),
    "Mersin": (36.8000, 34.6333), "İstanbul": (41.0082, 28.9784),
    "İzmir": (38.4192, 27.1287), "Kars": (40.6013, 43.0975),
    "Kastamonu": (41.3887, 33.7827), "Kayseri": (38.7312, 35.4787),
    "Kırklareli": (41.7333, 27.2167), "Kırşehir": (39.1425, 34.1709),
    "Kocaeli": (40.8533, 29.8815), "Konya": (37.8714, 32.4847),
    "Kütahya": (39.4167, 29.9833), "Malatya": (38.3552, 38.3095),
    "Manisa": (38.6191, 27.4289), "Kahramanmaraş": (37.5858, 36.9371),
    "Mardin": (37.3212, 40.7245), "Muğla": (37.2153, 28.3636),
    "Muş": (38.7432, 41.5064), "Nevşehir": (38.6939, 34.6857),
    "Niğde": (37.9667, 34.6833), "Ordu": (40.9862, 37.8797),
    "Rize": (41.0201, 40.5234), "Sakarya": (40.6939, 30.4358),
    "Samsun": (41.2867, 36.3300), "Siirt": (37.9333, 41.9500),
    "Sinop": (42.0231, 35.1531), "Sivas": (39.7477, 37.0179),
    "Tekirdağ": (40.9780, 27.5095), "Tokat": (40.3167, 36.5500),
    "Trabzon": (41.0015, 39.7178), "Tunceli": (39.1079, 39.5480),
    "Şanlıurfa": (37.1591, 38.7969), "Uşak": (38.6823, 29.4082),
    "Van": (38.4891, 43.4089), "Yozgat": (39.8181, 34.8147),
    "Zonguldak": (41.4564, 31.7987), "Aksaray": (38.3687, 34.0370),
    "Bayburt": (40.2552, 40.2249), "Karaman": (37.1759, 33.2287),
    "Kırıkkale": (39.8468, 33.5153), "Batman": (37.8812, 41.1351),
    "Şırnak": (37.5164, 42.4611), "Bartın": (41.6344, 32.3375),
    "Ardahan": (41.1105, 42.7022), "Iğdır": (39.9167, 44.0333),
    "Yalova": (40.6500, 29.2667), "Karabük": (41.2061, 32.6204),
    "Kilis": (36.7184, 37.1212), "Osmaniye": (37.0742, 36.2458),
    "Düzce": (40.8438, 31.1565),
}


def _normalize(text: str) -> str:
    """Türkçe karakterleri ASCII'ye dönüştür (büyük-küçük harf bağımsız eşleşme için)."""
    tr_map = str.maketrans("ıİşŞğĞçÇöÖüÜ", "iIssgGcCoOuU")
    return text.lower().translate(tr_map)


def extract_location(text: str) -> Location:
    """Haber metninden il, ilçe ve mahalle çıkarır."""
    location = Location(raw_text=text[:500] if text else None)
    norm_text = _normalize(text)

    # 1. İl tespiti
    for province in PROVINCES:
        np = _normalize(province)
        # Kelimenin tam eşleşmesi veya ek almış hali
        if re.search(r'\b' + re.escape(np), norm_text):
            location.province = province
            break

    # 2. İlçe tespiti (il biliniyorsa önce o ilin ilçelerine bak)
    candidates = []
    if location.province and location.province in DISTRICTS:
        candidates = DISTRICTS[location.province]
    else:
        # İl bilinmiyorsa tüm ilçelerde ara
        for dists in DISTRICTS.values():
            candidates.extend(dists)

    for district in candidates:
        nd = _normalize(district)
        if re.search(r'\b' + re.escape(nd), norm_text):
            location.district = district
            # İlçeden ili bul
            if not location.province:
                for prov, dists in DISTRICTS.items():
                    if district in dists:
                        location.province = prov
                        break
            break

    # 3. Mahalle tespiti
    mahalle_match = re.search(r'(\w+)\s+mahallesi', text.lower())
    if mahalle_match:
        location.neighborhood = mahalle_match.group(1).capitalize() + " Mahallesi"

    semt_match = re.search(r'(\w+)\s+semti', text.lower())
    if semt_match and not location.neighborhood:
        location.neighborhood = semt_match.group(1).capitalize() + " Semti"

    return location


def get_province_coords(province: str) -> Optional[Tuple[float, float]]:
    return PROVINCE_COORDS.get(province)
