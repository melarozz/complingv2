import json
from django.core.management.base import BaseCommand
from db.models import Text
from sentence_transformers import SentenceTransformer


class Command(BaseCommand):

    def add_arguments(self, parser):
        parser.add_argument('--model', type=str, default='sentence-transformers/all-MiniLM-L6-v2')
        parser.add_argument('--out', type=str, default='embeddings/output/embeddings.jsonl')

    def handle(self, *args, **options):
        model_id = options['model']
        out_path = options['out']

        model = SentenceTransformer(model_id)

        rows = list(Text.objects.all().values('id', 'name', 'description', 'text', 'corpus_id'))
        texts = [row['text'] or '' for row in rows]
        embeddings = model.encode(texts, show_progress_bar=True).tolist()

        with open(out_path, 'w', encoding='utf-8') as f:
            for row, emb in zip(rows, embeddings):
                obj = {
                    'id': row['id'],
                    'name': row['name'],
                    'corpus_id': row['corpus_id'],
                    'description': row['description'],
                    'embedding': emb,
                }
                f.write(json.dumps(obj, ensure_ascii=False) + '\n')

