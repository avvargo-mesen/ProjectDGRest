from rest_framework import generics, status
from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from users.models import Payments, User
from users.serializers import PaymentsSerializer, UserSerializer
from rest_framework.permissions import AllowAny
from users.services import create_stripe_product, create_stripe_price, create_stripe_session, get_stripe_session_status
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


# Create your views here.

class PaymentsListView(generics.ListAPIView):
    queryset = Payments.objects.all()
    serializer_class = PaymentsSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['payment_course', 'payment_lesson', 'payment_way']
    ordering_fields = ['payment_date', ]


class PaymentsCreateAPIView(generics.CreateAPIView):
    serializer_class = PaymentsSerializer
    queryset = Payments.objects.all()

    def perform_create(self, serializer):
        payment = serializer.save(user=self.request.user)
        if payment.payment_course:
            product_name = payment.payment_course.name
        elif payment.payment_lesson:
            product_name = payment.payment_lesson.name
        else:
            product_name = "Оплата обучения"
        product_id = create_stripe_product(product_name)
        price_id = create_stripe_price(payment.sum, product_id)
        session_id, payment_link = create_stripe_session(price_id)
        payment.session_id = session_id
        payment.link = payment_link
        payment.save()


class PaymentsStatusAPIView(APIView):

    @swagger_auto_schema(
        operation_description="Проверка статуса платежа",
        responses={
            200: openapi.Response('Статус платежа успешно получен и обновлен'),
            400: openapi.Response('Ошибка Stripe или отсутствует ID сессии'),
            404: openapi.Response('Платеж  не найден'),
        })
    def get(self, request, pk):
        payment = get_object_or_404(Payments, pk=pk)
        session_id = payment.session_id
        if not session_id:
            return Response({"error": "Нет сессии Stripe"}, status=status.HTTP_400_BAD_REQUEST)
        status_new = get_stripe_session_status(session_id)
        payment.status = status_new
        payment.save()
        return Response({'ID платежа': payment.id, 'ID сессии': session_id, 'новый статус': payment.status},
                        status=status.HTTP_200_OK)


class UserCreateAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


class UserListAPIView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserRetrieveAPIView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserUpdateAPIView(generics.UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserDestroyAPIView(generics.DestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
