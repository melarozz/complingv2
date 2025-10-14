from .neo4j_repository import Neo4jRepository
from db.onthology_namespace import *


class OntologyRepository:
    def __init__(self, uri, user, password):
        self.driver = Neo4jRepository(uri, user, password)

    def close(self):
        self.driver.close()

    def create_corpus_node(self, title: str, description: str = ""):
        labels = [DOMAIN_ONTOLOGY, 'Corpus']
        params = {
            'uri': None,
            'title': title,
            'description': description
        }
        return self.driver.create_node(labels, params)

    def create_text_node(self, title: str, body: str, genre: str = ""):
        labels = [DOMAIN_ONTOLOGY, 'Text']
        params = {
            'uri': None,
            'title': title,
            'text': body,
            'genre': genre
        }
        return self.driver.create_node(labels, params)

    def link_text_to_corpus(self, text_uri: str, corpus_uri: str):
        return self.driver.create_arc(corpus_uri, text_uri, CORPUS_RELATION)

    def set_has_translation(self, original_text_uri: str, translation_text_uri: str):
        return self.driver.create_arc(original_text_uri, translation_text_uri, HAS_TRANSLATION)

    def get_node(self, uri: str):
        return self.driver.get_node_by_uri(uri)


