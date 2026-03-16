"""
Haber tekrarlarını tespit eder.
Aynı olayın farklı sitelerde yayınlanan kopyalarını filtreler.
"""
from typing import List, Tuple, Optional
from datetime import datetime
from rapidfuzz import fuzz


class Deduplicator:
    def __init__(
        self,
        similarity_threshold: float = 0.82,
        time_window_hours: int = 24,
    ):
        self.similarity_threshold = similarity_threshold
        self.time_window_hours = time_window_hours

    def is_duplicate(
        self,
        new_title: str,
        new_published: Optional[datetime],
        existing: List[Tuple[str, Optional[datetime]]],
    ) -> bool:
        """
        existing: [(title, published_at), ...]
        Döndürür: True ise yeni makale bir kopyasıdır.
        """
        for existing_title, existing_published in existing:
            # Zaman penceresi kontrolü
            if new_published and existing_published:
                diff_hours = abs(
                    (new_published - existing_published).total_seconds() / 3600
                )
                if diff_hours > self.time_window_hours:
                    continue

            # Başlık benzerliği (token sırası bağımsız)
            similarity = fuzz.token_sort_ratio(new_title, existing_title) / 100.0
            if similarity >= self.similarity_threshold:
                return True

        return False
