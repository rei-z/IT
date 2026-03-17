from django.contrib import admin

# Register models here.
from django.contrib import admin
from .models import Post, User  

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at') 
    list_filter = ('category', 'created_at') 
    search_fields = ('title', 'content')

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'is_staff')