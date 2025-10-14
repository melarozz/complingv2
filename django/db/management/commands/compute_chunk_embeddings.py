import json
from django.core.management.base import BaseCommand
from db.models import Text
from embeddings.utils import get_chunks, get_embeddings, get_chunks_tokens


class Command(BaseCommand):

    def add_arguments(self, parser):
        parser.add_argument('--model', type=str, default='sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
        parser.add_argument('--out', type=str, default='embeddings/output/chunk_embeddings.jsonl')
        parser.add_argument('--max_tokens', type=int, default=600)
        parser.add_argument('--overlap', type=int, default=100)
        parser.add_argument('--mode', type=str, default='tokens', choices=['words','chars','sentences','tokens'])

    def handle(self, *args, **options):
        model_id = options['model']
        out_path = options['out']
        max_tokens = options['max_tokens']
        overlap = options['overlap']
        mode = options['mode']

        rows = list(Text.objects.all().values('id', 'name', 'description', 'text', 'corpus_id'))

        all_chunks = []
        backrefs = []  # (text_id, chunk_idx)
        texts_meta = {}

        for row in rows:
            text_id = row['id']
            chunk_list = get_chunks(row.get('text') or '', max_tokens=max_tokens, overlap=overlap, mode=mode)
            texts_meta[text_id] = {
                'name': row['name'],
                'corpus_id': row['corpus_id'],
                'description': row['description'],
            }
            for idx, ch in enumerate(chunk_list):
                all_chunks.append(ch)
                backrefs.append((text_id, idx))

        if not all_chunks and mode == 'tokens':
            from transformers import AutoTokenizer

            tokenizer = AutoTokenizer.from_pretrained(model_id)
            for row in rows:
                text_id = row['id']
                chunk_list = get_chunks_tokens(row.get('text') or '', tokenizer=tokenizer, max_tokens=max_tokens, overlap=overlap)
                texts_meta[text_id] = {
                    'name': row['name'],
                    'corpus_id': row['corpus_id'],
                    'description': row['description'],
                }
                for idx, ch in enumerate(chunk_list):
                    all_chunks.append(ch)
                    backrefs.append((text_id, idx))

        if not all_chunks:
            return

        embs = get_embeddings(all_chunks, model_id=model_id)

        with open(out_path, 'w', encoding='utf-8') as f:
            for (text_id, chunk_idx), emb, chunk_text in zip(backrefs, embs, all_chunks):
                meta = texts_meta[text_id]
                obj = {
                    'text_id': text_id,
                    'chunk_index': chunk_idx,
                    'name': meta['name'],
                    'corpus_id': meta['corpus_id'],
                    'description': meta['description'],
                    'chunk_text': chunk_text,
                    'embedding': emb,
                }
                f.write(json.dumps(obj, ensure_ascii=False) + '\n')

