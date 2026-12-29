from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from apps.hexagrams.engine import HEXAGRAM_BY_INDEX, hexagram_from_pair
from apps.hexagrams.models import CanonicalHexagram
from apps.knowledge.hexagram_knowledge import hexagram_knowledge


@require_http_methods(["GET"])
def get_hexagram(request, index: int):
    try:
        canonical = CanonicalHexagram.objects.prefetch_related("lines_text", "commentaries").get(
            index=index
        )
        payload = {
            "index": canonical.index,
            "name": canonical.name_zh,
            "symbol": canonical.unicode_symbol,
            "upper_num": canonical.upper_num,
            "lower_num": canonical.lower_num,
            "lines": canonical.lines,
            "knowledge_profile": hexagram_knowledge(index),
            "line_texts": [
                {
                    "line_no": line.line_no,
                    "line_text": line.line_text,
                    "xiang_text": line.xiang_text,
                }
                for line in canonical.lines_text.all()
            ],
            "commentaries": [
                {
                    "source": item.source.title,
                    "title": item.title,
                    "body": item.body,
                    "version": item.version,
                }
                for item in canonical.commentaries.select_related("source").all()
            ],
        }
    except CanonicalHexagram.DoesNotExist:
        if index not in HEXAGRAM_BY_INDEX:
            return JsonResponse({"error": "NOT_FOUND"}, status=404)
        pair, _, _ = HEXAGRAM_BY_INDEX[index]
        payload = hexagram_from_pair(pair[0], pair[1])
        payload["knowledge_profile"] = hexagram_knowledge(index)
    return JsonResponse(payload)
