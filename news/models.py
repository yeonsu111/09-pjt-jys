from django.db import models


class News(models.Model):
    title = models.CharField(max_length=255, unique=True)
    link = models.URLField()
    description = models.TextField(blank=True)
    pub_date = models.CharField(max_length=100, blank=True)

    bookmarked = models.BooleanField(default=False)  
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
