from django.core.management.base import BaseCommand

from apps.hexagrams.models import CanonicalHexagram
from apps.knowledge.hexagram_knowledge import hexagram_knowledge
from apps.knowledge.interpretation_data import HEXAGRAM_INTERPRETATION, TRIGRAM_INTERPRETATION
from apps.knowledge.models import Commentary, CommentarySource


class Command(BaseCommand):
    help = "Seed editable interpretation notes for trigrams and the 64 hexagrams."

    def handle(self, *args, **options):
        source, _ = CommentarySource.objects.get_or_create(
            title="梅花易數解卦資料 v1",
            defaults={
                "edition": "Wikisource 周易/易傳 + traditional trigram-element synthesis",
                "source_url": "https://zh.wikisource.org/zh-hant/%E6%98%93%E7%B6%93",
                "locale": "zh-Hant",
                "authority_level": "editorial",
            },
        )
        created = 0
        for index, (name, theme, guidance) in HEXAGRAM_INTERPRETATION.items():
            try:
                hexagram = CanonicalHexagram.objects.get(index=index)
            except CanonicalHexagram.DoesNotExist:
                continue
            upper = TRIGRAM_INTERPRETATION.get(hexagram.upper_name, {})
            lower = TRIGRAM_INTERPRETATION.get(hexagram.lower_name, {})
            knowledge = hexagram_knowledge(index)
            body = "\n".join(
                [
                    f"卦名：{name}",
                    f"主題：{theme}",
                    f"本卦主旨：{knowledge['gist_summary']}",
                    f"風險提醒：{knowledge['risk_note']}",
                    f"建議行動：{'；'.join(knowledge['recommended_actions'])}",
                    f"卦序分類：{knowledge['chapter_group']}",
                    f"標籤：{'、'.join(knowledge['tags'])}",
                    f"判讀焦點：{guidance}",
                    f"上卦：{hexagram.upper_name}，象 {upper.get('nature', '')}，五行 {upper.get('element', '')}，{upper.get('quality', '')}。",
                    f"下卦：{hexagram.lower_name}，象 {lower.get('nature', '')}，五行 {lower.get('element', '')}，{lower.get('quality', '')}。",
                    "閱讀順序：本卦主旨 → 卦辭 → 彖傳 → 大象 → 六爻 → 小象 → 傳統注解 → 梅花派生層 → 案例層。",
                    "使用方式：此資料為解卦輔助摘要，應搭配本卦、動爻、變卦、互卦、錯卦、綜卦、體用與問題脈絡判讀。",
                ]
            )
            _, was_created = Commentary.objects.update_or_create(
                source=source,
                hexagram=hexagram,
                line=None,
                title=f"{name} 解卦摘要",
                version="v1",
                defaults={"body": body},
            )
            if was_created:
                created += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded interpretation notes for {Commentary.objects.filter(source=source).count()} hexagrams; {created} newly created."
            )
        )
