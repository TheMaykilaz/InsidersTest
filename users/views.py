
from django.contrib.auth import  login, logout, authenticate
from rest_framework import generics,  permissions
from .serializer import UserSerializer
from .models import User
from django.contrib.auth import login
from django.views.generic import FormView
from .forms import UserRegistrationForm
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from rest_framework.response import Response
from rest_framework import status
from rest_framework import generics
from .serializer import UserRegistrationSerializer
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages

class UserRegistrationView(FormView):
    template_name = 'registration/register.html'
    form_class = UserRegistrationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)

class UserLoginView(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return Response({UserSerializer(user).data})
        return Response({'Помилка': 'Недійсні дані'}, status=status.HTTP_401_UNAUTHORIZED)



class UserLogoutView(generics.GenericAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        logout(request)
        return Response({"detail": "Logout successful (POST)."}, status=status.HTTP_200_OK)

    def get(self, request):
        logout(request)
        return Response({"detail": "Logout successful (GET)."}, status=status.HTTP_200_OK)


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated)


    def get_object(self):
        return self.request.user


class UserRegistrationAPIView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    queryset = User.objects.all()



def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ваш акаунт створено! Тепер ви можете увійти.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


class RegisterView(CreateView):
    template_name = 'register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        messages.success(self.request, 'Реєстрація пройшла успішно. Тепер увійдіть.')
        return super().form_valid(form)

