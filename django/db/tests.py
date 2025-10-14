from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient
from db.models import Corpus, Text, Test as TestModel


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='tester', password='password')
        self.token, _ = Token.objects.get_or_create(user=self.user)
        self.auth_headers = {'HTTP_AUTHORIZATION': f'Token {self.token.key}'}

    def test_test_crud(self):
        # create
        resp = self.client.post('/api/postTest', data={'name': 'hello'}, format='json', **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        test_id = resp.json().get('id')
        self.assertIsNotNone(test_id)

        # get
        resp = self.client.get(f'/api/getTest?id={test_id}')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json().get('name'), 'hello')

        # delete
        resp = self.client.delete(f'/api/deleteTest?id={test_id}')
        self.assertEqual(resp.status_code, 200)

    def test_corpus_crud(self):
        # create
        resp = self.client.post('/api/postCorpus', data={'name': 'BioPheno', 'description': 'phenotyping corpus', 'genre': 'bio'}, format='json', **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        corpus_id = resp.json().get('id')
        self.assertIsNotNone(corpus_id)

        # get (with texts)
        resp = self.client.get(f'/api/getCorpus?id={corpus_id}')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json().get('name'), 'BioPheno')
        self.assertEqual(resp.json().get('texts'), [])

        # update
        resp = self.client.post('/api/postCorpus', data={'id': corpus_id, 'name': 'BioPheno2'}, format='json', **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json().get('name'), 'BioPheno2')

        # delete
        resp = self.client.delete(f'/api/deleteCorpus?id={corpus_id}')
        self.assertEqual(resp.status_code, 200)

    def test_text_crud_and_translation(self):
        # need a corpus
        resp = self.client.post('/api/postCorpus', data={'name': 'C1'}, format='json', **self.auth_headers)
        corpus_id = resp.json().get('id')

        # create text1
        resp = self.client.post('/api/postText', data={'name': 'T1', 'description': 'd', 'text': 'Body1', 'corpus_id': corpus_id}, format='json', **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        text1 = resp.json()
        # create text2
        resp = self.client.post('/api/postText', data={'name': 'T2', 'description': 'd2', 'text': 'Body2', 'corpus_id': corpus_id}, format='json', **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        text2 = resp.json()

        # get
        resp = self.client.get(f"/api/getText?id={text1['id']}")
        self.assertEqual(resp.status_code, 200)

        # update text1 set translation to text2
        resp = self.client.post('/api/postText', data={'id': text1['id'], 'has_translation': text2['id']}, format='json', **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json().get('has_translation'), text2['id'])

        # delete both
        self.assertEqual(self.client.delete(f"/api/deleteText?id={text1['id']}").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/deleteText?id={text2['id']}").status_code, 200)

    def test_ontology_endpoints_graceful(self):
        body = {
            'uri': 'bolt://localhost:7687',
            'user': 'neo4j',
            'password': 'test12345'
        }

        # create corpus node
        resp = self.client.post('/api/ontology/createCorpusNode', data={**body, 'title': 'BioPheno'}, format='json')
        if resp.status_code == 503:
            self.assertIn('Neo4j connection is not available', resp.json().get('detail', ''))
            return
        self.assertEqual(resp.status_code, 200)
        corpus_uri = resp.json().get('properties', {}).get('uri') or resp.json().get('uri')
        self.assertIsNotNone(corpus_uri)

        # create text node
        resp = self.client.post('/api/ontology/createTextNode', data={**body, 'title': 'T1', 'text': 'Body'}, format='json')
        self.assertEqual(resp.status_code, 200)
        text_uri = resp.json().get('properties', {}).get('uri') or resp.json().get('uri')
        self.assertIsNotNone(text_uri)

        # link text to corpus
        resp = self.client.post('/api/ontology/linkTextToCorpus', data={**body, 'text_uri': text_uri, 'corpus_uri': corpus_uri}, format='json')
        self.assertEqual(resp.status_code, 200)

        # set translation to itself just for API reachability
        resp = self.client.post('/api/ontology/setHasTranslation', data={**body, 'original_uri': text_uri, 'translation_uri': text_uri}, format='json')
        self.assertEqual(resp.status_code, 200)

        # get node
        resp = self.client.get(f"/api/ontology/getNode?uri={text_uri}&driver_uri={body['uri']}&user={body['user']}&password={body['password']}")
        self.assertEqual(resp.status_code, 200)
