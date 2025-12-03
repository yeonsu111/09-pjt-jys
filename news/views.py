from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404


from .models import News
from .serializers import NewsSerializer
from .services import fetch_naver_news

class NewsSearchAPIView(APIView):
    def get(self, request):
        query = request.query_params.get("query", "").strip()
        if not query:
            return Response({"detail": "query 파라미터가 필요합니다."}, status=status.HTTP_400_BAD_REQUEST)

        items = fetch_naver_news(query=query, display=20)

        # 제목 기준 중복 저장 방지: get_or_create 사용
        for it in items:
            if not it["title"]:
                continue
            News.objects.get_or_create(
                title=it["title"],
                defaults={
                    "link": it["link"],
                    "description": it["description"],
                    "pub_date": it["pub_date"],
                }
            )

        # 방금 검색한 결과(저장된 것 포함)를 title로 다시 조회해서 반환(간단 버전)
        titles = [it["title"] for it in items if it["title"]]
        qs = News.objects.filter(title__in=titles).order_by("-created_at")
        return Response(NewsSerializer(qs, many=True).data)




from rest_framework import generics
from .models import News
from .serializers import NewsSerializer

class NewsListAPIView(generics.ListAPIView):
    serializer_class = NewsSerializer
    queryset = News.objects.all().order_by("-created_at")



from rest_framework import generics
from .models import News
from .serializers import NewsSerializer

class NewsDetailAPIView(generics.RetrieveAPIView):
    queryset = News.objects.all()
    serializer_class = NewsSerializer


class NewsBookmarkToggleAPIView(APIView):
    def patch(self, request, pk):
        news = get_object_or_404(News, pk=pk)
        news.bookmarked = not news.bookmarked
        news.save(update_fields=["bookmarked"])
        return Response(NewsSerializer(news).data)
    
    


class BookmarkedNewsListAPIView(generics.ListAPIView):
    serializer_class = NewsSerializer

    def get_queryset(self):
        return News.objects.filter(bookmarked=True).order_by("-created_at")
