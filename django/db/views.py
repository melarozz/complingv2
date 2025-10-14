from django.shortcuts import render
from django.http import StreamingHttpResponse, HttpResponseRedirect, HttpResponse
from django.forms.models import model_to_dict
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import datetime
from django.db.models import Q
from.onthology_namespace import *
from .models import Test
from core.settings import *

# API IMPORTS
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny

# REPO IMPORTS
from db.api.TestRepository import TestRepository
from db.api.CorpusRepository import CorpusRepository
from db.api.TextRepository import TextRepository
from db.api.OntologyRepository import OntologyRepository

@api_view(['GET', ])
@permission_classes((AllowAny,))
def getTest(request):
    id = request.GET.get('id', None)
    if id is None:
        return HttpResponse(status=400)
    
    testRepo = TestRepository()
    result = testRepo.getTest(id = id)
    return Response(result)

@api_view(['POST', ])
@permission_classes((IsAuthenticated,))
def postTest(request):
    data = json.loads(request.body.decode('utf-8'))
    testRepo = TestRepository()
    test = testRepo.postTest(test_data = data)
    return JsonResponse(test)

@api_view(['DELETE', ])
@permission_classes((AllowAny,))
def deleteTest(request):
    id = request.GET.get('id', None)
    if id is None:
        return HttpResponse(status=400)
    
    testRepo = TestRepository()
    result = testRepo.deleteTest(id = id)
    return Response(result)

@api_view(['GET', ])
@permission_classes((AllowAny,))
def getCorpus(request):
    id = request.GET.get('id', None)
    if id is None:
        return HttpResponse(status=400)
    repo = CorpusRepository()
    result = repo.get(id=id)
    return Response(result)

@api_view(['POST', ])
@permission_classes((IsAuthenticated,))
def postCorpus(request):
    data = json.loads(request.body.decode('utf-8'))
    repo = CorpusRepository()
    corpus = repo.create_or_update(corpus_data=data)
    return JsonResponse(corpus)

@api_view(['DELETE', ])
@permission_classes((AllowAny,))
def deleteCorpus(request):
    id = request.GET.get('id', None)
    if id is None:
        return HttpResponse(status=400)
    repo = CorpusRepository()
    result = repo.delete(id=id)
    return Response(result)

@api_view(['GET', ])
@permission_classes((AllowAny,))
def getText(request):
    id = request.GET.get('id', None)
    if id is None:
        return HttpResponse(status=400)
    repo = TextRepository()
    result = repo.get(id=id)
    return Response(result)

@api_view(['POST', ])
@permission_classes((IsAuthenticated,))
def postText(request):
    data = json.loads(request.body.decode('utf-8'))
    repo = TextRepository()
    text = repo.create_or_update(text_data=data)
    return JsonResponse(text)

@api_view(['DELETE', ])
@permission_classes((AllowAny,))
def deleteText(request):
    id = request.GET.get('id', None)
    if id is None:
        return HttpResponse(status=400)
    repo = TextRepository()
    result = repo.delete(id=id)
    return Response(result)

@api_view(['POST', ])
@permission_classes((AllowAny,))
def ontologyCreateCorpusNode(request):
    data = json.loads(request.body.decode('utf-8'))
    uri = data.get('uri', 'bolt://localhost:7687')
    user = data.get('user', 'neo4j')
    password = data.get('password', 'test12345')
    title = data.get('title', '')
    description = data.get('description', '')
    repo = OntologyRepository(uri, user, password)
    try:
        node = repo.create_corpus_node(title, description)
        return JsonResponse(node)
    except RuntimeError as e:
        return JsonResponse({'detail': str(e)}, status=503)
    finally:
        repo.close()

@api_view(['POST', ])
@permission_classes((AllowAny,))
def ontologyCreateTextNode(request):
    data = json.loads(request.body.decode('utf-8'))
    uri = data.get('uri', 'bolt://localhost:7687')
    user = data.get('user', 'neo4j')
    password = data.get('password', 'test12345')
    title = data.get('title', '')
    body = data.get('text', '')
    genre = data.get('genre', '')
    repo = OntologyRepository(uri, user, password)
    try:
        node = repo.create_text_node(title, body, genre)
        return JsonResponse(node)
    except RuntimeError as e:
        return JsonResponse({'detail': str(e)}, status=503)
    finally:
        repo.close()

@api_view(['POST', ])
@permission_classes((AllowAny,))
def ontologyLinkTextToCorpus(request):
    data = json.loads(request.body.decode('utf-8'))
    uri = data.get('uri', 'bolt://localhost:7687')
    user = data.get('user', 'neo4j')
    password = data.get('password', 'test12345')
    text_uri = data.get('text_uri')
    corpus_uri = data.get('corpus_uri')
    if not text_uri or not corpus_uri:
        return HttpResponse(status=400)
    repo = OntologyRepository(uri, user, password)
    try:
        rel = repo.link_text_to_corpus(text_uri, corpus_uri)
        return JsonResponse(rel)
    except RuntimeError as e:
        return JsonResponse({'detail': str(e)}, status=503)
    finally:
        repo.close()

@api_view(['POST', ])
@permission_classes((AllowAny,))
def ontologySetHasTranslation(request):
    data = json.loads(request.body.decode('utf-8'))
    uri = data.get('uri', 'bolt://localhost:7687')
    user = data.get('user', 'neo4j')
    password = data.get('password', 'test12345')
    original_uri = data.get('original_uri')
    translation_uri = data.get('translation_uri')
    if not original_uri or not translation_uri:
        return HttpResponse(status=400)
    repo = OntologyRepository(uri, user, password)
    try:
        rel = repo.set_has_translation(original_uri, translation_uri)
        return JsonResponse(rel)
    except RuntimeError as e:
        return JsonResponse({'detail': str(e)}, status=503)
    finally:
        repo.close()

@api_view(['GET', ])
@permission_classes((AllowAny,))
def ontologyGetNode(request):
    uri = request.GET.get('uri')
    if not uri:
        return HttpResponse(status=400)
    driver_uri = request.GET.get('driver_uri', 'bolt://localhost:7687')
    user = request.GET.get('user', 'neo4j')
    password = request.GET.get('password', 'test12345')
    repo = OntologyRepository(driver_uri, user, password)
    try:
        node = repo.get_node(uri)
        return JsonResponse(node, safe=False)
    except RuntimeError as e:
        return JsonResponse({'detail': str(e)}, status=503)
    finally:
        repo.close()