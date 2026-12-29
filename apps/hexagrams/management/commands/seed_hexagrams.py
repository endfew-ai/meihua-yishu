from django.core.management.base import BaseCommand

from apps.hexagrams.engine import HEXAGRAM_PAIRS, TRIGRAMS, lines_from_pair
from apps.hexagrams.models import CanonicalHexagram, CanonicalLine
from apps.knowledge.models import CommentarySource


class Command(BaseCommand):
    help = "Seed canonical trigrams/hexagrams for the MVP knowledge base."

    def handle(self, *args, **options):
        source, _ = CommentarySource.objects.get_or_create(
            title="周易經文 MVP 種子",
            defaults={
                "edition": "editable-seed",
                "locale": "zh-Hant",
                "authority_level": "canonical",
            },
        )
        created = 0
        for (upper_num, lower_num), (index, name, symbol) in HEXAGRAM_PAIRS.items():
            hexagram, was_created = CanonicalHexagram.objects.update_or_create(
                index=index,
                defaults={
                    "name_zh": name,
                    "upper_num": upper_num,
                    "lower_num": lower_num,
                    "upper_name": TRIGRAMS[upper_num].name,
                    "lower_name": TRIGRAMS[lower_num].name,
                    "unicode_symbol": symbol,
                    "lines": list(lines_from_pair(upper_num, lower_num)),
                },
            )
            if was_created:
                created += 1
            for line_no in range(1, 7):
                CanonicalLine.objects.get_or_create(
                    hexagram=hexagram,
                    line_no=line_no,
                    defaults={
                        "line_text": "待校訂爻辭",
                        "xiang_text": "",
                    },
                )
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {CanonicalHexagram.objects.count()} hexagrams; {created} newly created. Source={source}"
            )
        )

