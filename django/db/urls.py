from django.urls import path
from django.conf.urls import url

from db.views import (
    getTest,
    postTest,
    deleteTest,
    getCorpus,
    postCorpus,
    deleteCorpus,
    getText,
    postText,
    deleteText,
    ontologyCreateCorpusNode,
    ontologyCreateTextNode,
    ontologyLinkTextToCorpus,
    ontologySetHasTranslation,
    ontologyGetNode
)

urlpatterns = [
    path('getTest',getTest , name='getTest'),
    path('postTest',postTest , name='postTest'),
    path('deleteTest',deleteTest , name='deleteTest'),
    path('getCorpus', getCorpus, name='getCorpus'),
    path('postCorpus', postCorpus, name='postCorpus'),
    path('deleteCorpus', deleteCorpus, name='deleteCorpus'),
    path('getText', getText, name='getText'),
    path('postText', postText, name='postText'),
    path('deleteText', deleteText, name='deleteText'),
    path('ontology/createCorpusNode', ontologyCreateCorpusNode, name='ontologyCreateCorpusNode'),
    path('ontology/createTextNode', ontologyCreateTextNode, name='ontologyCreateTextNode'),
    path('ontology/linkTextToCorpus', ontologyLinkTextToCorpus, name='ontologyLinkTextToCorpus'),
    path('ontology/setHasTranslation', ontologySetHasTranslation, name='ontologySetHasTranslation'),
    path('ontology/getNode', ontologyGetNode, name='ontologyGetNode'),
]