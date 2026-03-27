from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Sum

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **kwargs):
        if not email:
            raise ValueError('Users must have an email address')
        email = self.normalize_email(email=email)
        user = self.model(email=email, **kwargs)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **kwargs):
        kwargs.setdefault('is_staff', True)
        kwargs.setdefault('is_superuser', True)

        if kwargs.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')

        if kwargs.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self.create_user(email, password, **kwargs)

class User(AbstractUser):
    username = None
    email = models.EmailField(max_length=255, unique=True)
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=11, unique=True)
    country = models.CharField(max_length=255)
    city = models.CharField(max_length=255)
    address = models.CharField(max_length=255)

    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

class Category(models.Model):
    POSITION_CHOICES = (
        ('left', 'Chap tomon'),
        ('right', 'O‘ng tomon'),
    )
    title = models.CharField(max_length=255)
    description = models.CharField(max_length=255)
    info = models.CharField(max_length=255, default='')
    image = models.ImageField(upload_to='images/categories/')
    position = models.CharField(max_length=10, choices=POSITION_CHOICES, default='right')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

class Product(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    info = models.TextField(default='')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    created_at = models.DateTimeField(auto_now_add=True)

    def get_image(self):
        if self.images:
            try:
                return self.images.first().image.url
            except:
                return "https://upload.wikimedia.org/wikipedia/commons/1/14/No_Image_Available.jpg"
        return "https://upload.wikimedia.org/wikipedia/commons/1/14/No_Image_Available.jpg"

    @property
    def total_orders(self):
        return self.order_items.count()

    @property
    def total_quantity_sold(self):
        return self.order_items.aggregate(total=Sum('quantity'))['total'] or 0

    def __str__(self):
        return self.title

class ProductType(models.Model):
    price = models.DecimalField(max_digits=6, decimal_places=2)
    quantity = models.PositiveIntegerField()
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='types')

    class Meta:
        unique_together = ('product',)

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='images/products/')

class SocialMedia(models.Model):
    title = models.CharField(max_length=40)
    link = models.URLField()
    image = models.ImageField(upload_to='images/social_media/')

    def __str__(self):
        return self.title

class Explore(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    quote = models.TextField()
    info = models.TextField()

    def __str__(self):
        return self.title

class ExploreImage(models.Model):
    explore = models.ForeignKey(Explore, on_delete=models.CASCADE, related_name='explore_images')
    image = models.ImageField(upload_to='images/explore/')

class About(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    quote = models.TextField()
    info = models.TextField()

    def get_image(self):
        if self.about_images:
            try:
                return self.about_images.first().image.url
            except:
                return "https://upload.wikimedia.org/wikipedia/commons/1/14/No_Image_Available.jpg"
        return "https://upload.wikimedia.org/wikipedia/commons/1/14/No_Image_Available.jpg"

    def __str__(self):
        return self.title

class AboutImage(models.Model):
    image = models.ImageField(upload_to='images/about/')
    about = models.ForeignKey(About, on_delete=models.CASCADE, related_name='about_images')

class AboutItem(models.Model):
    ICON_CHOICES = [
        ('fa-instagram', 'Instagram'),
        ('fa-facebook', 'Facebook'),
        ('fa-twitter', 'Twitter'),
        ('fa-youtube', 'YouTube'),
    ]
    links = models.URLField(max_length=500)
    icon = models.CharField(max_length=50, choices=ICON_CHOICES, verbose_name="Ikonkani tanlang")
    about = models.ForeignKey(About, on_delete=models.CASCADE, related_name='items')

class Team(models.Model):
    full_name = models.CharField(max_length=255)
    position = models.CharField(max_length=255)
    image = models.ImageField(upload_to='images/team/')

    def __str__(self):
        return self.full_name

class TeamLinks(models.Model):
    ICON_CHOICES = [
        ('fa-instagram', 'Instagram'),
        ('fa-facebook', 'Facebook'),
        ('fa-twitter', 'Twitter'),
        ('fa-youtube', 'YouTube'),
    ]
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='links')
    icon = models.CharField(max_length=50, choices=ICON_CHOICES, verbose_name="Ikonkani tanlang")
    links = models.URLField(max_length=500)

class Service(models.Model):
    title = models.CharField(max_length=255)
    description = models.CharField(max_length=255)
    image = models.ImageField(upload_to='images/service/')

    def __str__(self):
        return self.title

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"

class Basket(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name='basket')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_total_price(self):
        return self.product.types.first().price * self.quantity

    def __str__(self):
        return f"{self.user.email} - {self.product.title}"

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='likes')

    def __str__(self):
        return f"{self.user.email} - {self.product.title}"

class Comment(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.product.title}"