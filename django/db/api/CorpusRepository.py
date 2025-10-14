from db.models import Corpus


class CorpusRepository:
    def __init__(self, ):
        pass

    def collect_text(self, text):
        return {
            'id': text.pk,
            'name': text.name,
            'description': text.description,
            'text': text.text,
            'corpus_id': text.corpus_id,
            'has_translation': text.has_translation_id
        }

    def collect_corpus(self, corpus: Corpus, with_texts: bool = True):
        data = {
            'id': corpus.pk,
            'name': corpus.name,
            'description': corpus.description,
            'genre': corpus.genre,
        }
        if with_texts:
            data['texts'] = [self.collect_text(t) for t in corpus.texts.all()]
        return data

    def get(self, id):
        corpus = Corpus.objects.get(pk=id)
        return self.collect_corpus(corpus, with_texts=True)

    def create_or_update(self, corpus_data):
        corpus_id = corpus_data.get('id')
        if corpus_id:
            corpus = Corpus.objects.get(pk=corpus_id)
        else:
            corpus = Corpus()

        corpus.name = corpus_data.get('name', corpus.name or '')
        corpus.description = corpus_data.get('description', corpus.description or '')
        corpus.genre = corpus_data.get('genre', corpus.genre or '')
        corpus.save()
        return self.collect_corpus(corpus, with_texts=True)

    def delete(self, id):
        corpus = Corpus.objects.get(pk=id)
        corpus.delete()
        return id


