from django.db import models
from db_file_storage.model_utils import delete_file, delete_file_if_needed


class Test(models.Model):
    name = models.TextField()

    def __str__(self):
        return self.name  # Returns the value of the 'name' field
    
class Corpus(models.Model):
    name = models.TextField()
    description = models.TextField(blank=True, default="")
    genre = models.TextField(blank=True, default="")

    def __str__(self):
        return self.name


class Text(models.Model):
    name = models.TextField()
    description = models.TextField(blank=True, default="")
    text = models.TextField()
    corpus = models.ForeignKey(Corpus, related_name='texts', on_delete=models.CASCADE)
    has_translation = models.ForeignKey('self', null=True, blank=True, related_name='translations', on_delete=models.SET_NULL)

    def __str__(self):
        return self.name