from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name='Назва')
    slug = models.SlugField(max_length=200, unique=True)
    icon = models.CharField(max_length=100, default='🧱', verbose_name='Іконка')
    description = models.TextField(blank=True, verbose_name='Опис')

    class Meta:
        verbose_name = 'Категорія'
        verbose_name_plural = 'Категорії'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE, verbose_name='Категорія')
    name = models.CharField(max_length=300, verbose_name='Назва')
    slug = models.SlugField(max_length=300, unique=True)
    description = models.TextField(verbose_name='Опис')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Ціна (грн)')
    unit = models.CharField(max_length=50, default='шт', verbose_name='Одиниця виміру')
    available = models.BooleanField(default=True, verbose_name='В наявності')
    featured = models.BooleanField(default=False, verbose_name='Рекомендований')
    badge = models.CharField(max_length=50, blank=True, verbose_name='Бейдж (наприклад: Хіт, Акція)')
    emoji = models.CharField(max_length=10, default='🧱', verbose_name='Емодзі товару')
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name='Фото товару')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товари'
        ordering = ['name']

    def __str__(self):
        return self.name


class Cart(models.Model):
    session_key = models.CharField(max_length=40)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    created = models.DateTimeField(auto_now_add=True)

    def get_total(self):
        return self.product.price * self.quantity


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Нове'),
        ('processing', 'В обробці'),
        ('delivered', 'Доставлено'),
    ]
    name = models.CharField(max_length=200, verbose_name="Ім'я")
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    address = models.TextField(verbose_name='Адреса')
    comment = models.TextField(blank=True, verbose_name='Коментар')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name='Статус')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Дата')
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Сума')

    class Meta:
        verbose_name = 'Замовлення'
        verbose_name_plural = 'Замовлення'
        ordering = ['-created']

    def __str__(self):
        return f'Замовлення #{self.id} — {self.name}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

class Review(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    name = models.CharField(max_length=100, verbose_name="Ім'я")
    rating = models.IntegerField(default=5)
    text = models.TextField(verbose_name='Відгук')
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Відгук'
        verbose_name_plural = 'Відгуки'
        ordering = ['-created']