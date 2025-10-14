from db.models import Text, Corpus


class TextRepository:
    def __init__(self, ):
        pass

    def collect_text(self, text: Text):
        return {
            'id': text.pk,
            'name': text.name,
            'description': text.description,
            'text': text.text,
            'corpus_id': text.corpus_id,
            'has_translation': text.has_translation_id
        }

    def get(self, id):
        text = Text.objects.get(pk=id)
        return self.collect_text(text)

    def create_or_update(self, text_data):
        text_id = text_data.get('id')
        if text_id:
            text = Text.objects.get(pk=text_id)
        else:
            text = Text()

        corpus_id = text_data.get('corpus_id')
        if corpus_id is None and text.corpus_id is None:
            raise ValueError('corpus_id is required')
        if corpus_id is not None:
            text.corpus = Corpus.objects.get(pk=corpus_id)

        text.name = text_data.get('name', text.name or '')
        text.description = text_data.get('description', text.description or '')
        text.text = text_data.get('text', text.text or '')

        has_translation_id = text_data.get('has_translation')
        if has_translation_id is not None:
            text.has_translation = Text.objects.get(pk=has_translation_id) if has_translation_id else None

        text.save()
        return self.collect_text(text)

    def delete(self, id):
        text = Text.objects.get(pk=id)
        text.delete()
        return id


