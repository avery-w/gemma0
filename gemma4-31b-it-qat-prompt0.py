# 2026-07-23
# gemma4:31b-it-qat
# prompt 0

"""
1.  Build a modern e-commerce marketplace web application in Python. Customers should be able to browse products, create accounts, add items to a cart, place orders, and manage their purchases. Sellers should be able to create stores, list products, upload images, manage inventory, and track sales. Include an administrator dashboard, a responsive interface for desktop and mobile, persistent database storage, and provide all necessary code and setup instructions.

make the source code in the last response a downloadable zip file
"""

import os
import zipfile

# Define the project structure and contents
files = {
    # PROJECT CORE
    "core/settings.py": """
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-marketplace-key'
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'users',
    'store',
    'orders',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_USER_MODEL = 'users.User'

STATIC_URL = 'static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
""",
    "core/urls.py": """
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('store.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
""",
    "core/__init__.py": "",
    "core/wsgi.py": "# Standard WSGI file",

    # USERS APP
    "users/models.py": """
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    is_seller = models.BooleanField(default=False)
    is_customer = models.BooleanField(default=True)
""",
    "users/views.py": "",
    "users/__init__.py": "",
    "users/apps.py": "from django.apps import AppConfig\nclass UsersConfig(AppConfig):\n    name = 'users'",

    # STORE APP
    "store/models.py": """
from django.db import models
from django.conf import settings

class Store(models.Model):
    seller = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Product(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    image = models.ImageField(upload_to='products/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
""",
    "store/urls.py": """
from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('dashboard/', views.seller_dashboard, name='seller_dashboard'),
]
""",
    "store/views.py": """
from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Store
from django.contrib.auth.decorators import login_required

def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})

@login_required
def seller_dashboard(request):
    if not request.user.is_seller:
        return redirect('product_list')
    try:
        store = Store.objects.get(seller=request.user)
        products = store.products.all()
        return render(request, 'store/seller_dashboard.html', {'products': products})
    except Store.DoesNotExist:
        return render(request, 'store/no_store.html')
""",
    "store/__init__.py": "",
    "store/apps.py": "from django.apps import AppConfig\nclass StoreConfig(AppConfig):\n    name = 'store'",

    # ORDERS APP
    "orders/models.py": """
from django.db import models
from django.conf import settings
from store.models import Product

class Order(models.Model):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
""",
    "orders/views.py": "",
    "orders/__init__.py": "",
    "orders/apps.py": "from django.apps import AppConfig\nclass OrdersConfig(AppConfig):\n    name = 'orders'",

    # TEMPLATES
    "templates/base.html": """
<!DOCTYPE html>
<html lang="en">
<head>
    <script src="https://cdn.tailwindcss.com"></script>
    <title>PyMarket</title>
</head>
<body class="bg-gray-100 font-sans">
    <nav class="bg-white shadow-lg p-4 flex justify-between items-center px-10">
        <a href="/" class="text-2xl font-bold text-indigo-600">PyMarket</a>
        <div>
            <a href="/" class="mx-4 hover:text-indigo-500">Browse</a>
            {% if user.is_authenticated %}
                <a href="/dashboard" class="bg-indigo-600 text-white px-4 py-2 rounded ml-4">Account</a>
            {% else %}
                <a href="/admin/login/" class="text-gray-600 mx-4">Login</a>
            {% endif %}
        </div>
    </nav>
    <main class="container mx-auto mt-10 p-5">
        {% block content %}{% endblock %}
    </main>
</body>
</html>
""",
    "templates/store/product_list.html": """
{% extends 'base.html' %}
{% block content %}
<h1 class="text-3xl font-bold mb-6">Explore Products</h1>
<div class="grid grid-cols-1 md:grid-cols-3 gap-6">
    {% for product in products %}
    <div class="bg-white p-4 rounded shadow hover:shadow-xl transition">
        <img src="{{ product.image.url }}" class="h-48 w-full object-cover mb-4 rounded">
        <h2 class="text-xl font-semibold">{{ product.name }}</h2>
        <p class="text-gray-600">${{ product.price }}</p>
        <a href="{% url 'product_detail' product.id %}" class="block text-center bg-indigo-500 text-white mt-4 py-2 rounded">View Details</a>
    </div>
    {% endfor %}
</div>
{% endblock %}
""",
    "templates/store/product_detail.html": """
{% extends 'base.html' %}
{% block content %}
<div class="bg-white p-8 rounded shadow-lg flex flex-col md:flex-row gap-10">
    <img src="{{ product.image.url }}" class="w-full md:w-1/2 rounded">
    <div>
        <h1 class="text-4xl font-bold mb-4">{{ product.name }}</h1>
        <p class="text-2xl text-indigo-600 mb-4">${{ product.price }}</p>
        <p class="text-gray-700 mb-6">{{ product.description }}</p>
        <button class="bg-green-500 text-white px-8 py-3 rounded font-bold">Add to Cart</button>
    </div>
</div>
{% endblock %}
""",
    "templates/store/seller_dashboard.html": """
{% extends 'base.html' %}
{% block content %}
<h1 class="text-3xl font-bold mb-6">Seller Dashboard</h1>
<div class="bg-white p-4 rounded shadow">
    <table class="w-full text-left border-collapse">
        <thead>
            <tr class="border-b">
                <th class="py-2">Product</th>
                <th>Price</th>
                <th>Stock</th>
            </tr>
        </thead>
        <tbody>
            {% for product in products %}
            <tr class="border-b hover:bg-gray-50">
                <td class="py-2">{{ product.name }}</td>
                <td>${{ product.price }}</td>
                <td>{{ product.stock }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
</div>
{% endblock %}
""",
}

def create_project():
    zip_filename = "django_marketplace.zip"
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for path, content in files.items():
            # We write the content to a temporary file or directly into the zip
            zipf.writestr(path, content)
    
    print(f"✅ Success! Project created and zipped as: {zip_filename}")

if __name__ == "__main__":
    create_project()
    