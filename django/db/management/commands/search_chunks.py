import json
from django.core.management.base import BaseCommand
from embeddings.utils import cos_compare
from sentence_transformers import SentenceTransformer

class Command(BaseCommand):

    def add_arguments(self, parser):
        parser.add_argument('--embeddings', type=str, default='embeddings/output/chunk_embeddings.jsonl')
        parser.add_argument('--query', type=str, required=True)
        parser.add_argument('--top_k', type=int, default=5)
        parser.add_argument('--model', type=str, default='sentence-transformers/paraphrase-multilingual-mpnet-base-v2')

    def handle(self, *args, **options):
        path = options['embeddings']
        query = options['query']
        top_k = options['top_k']
        model_id = options['model']

        items= []
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                emb = obj.get('embedding')
                if isinstance(emb, list):
                    items.append((obj, emb))

        if not items:
            return

        model = SentenceTransformer(model_id)
        q_emb = model.encode([query])[0].tolist()

        scored = []
        for obj, emb in items:
            sim = cos_compare(q_emb, emb)
            scored.append((sim, obj))
        scored.sort(key=lambda x: x[0], reverse=True)

        for rank, (sim, obj) in enumerate(scored[:top_k], start=1):
            preview = obj.get('chunk_text', '')
            preview = (preview[:200] + '…') if len(preview) > 200 else preview
            self.stdout.write(self.style.SUCCESS(f'#{rank}  sim={sim:.4f}  text_id={obj.get("text_id")}  chunk={obj.get("chunk_index")}'))
            self.stdout.write(preview)
            self.stdout.write('')

