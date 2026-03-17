from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import JsonResponse
from django.db.models import Q 
# 导入 User 模型以便查询特定用户
from django.contrib.auth import get_user_model

from .models import Post, Comment
from .forms import PostForm, MyUserCreationForm, UserProfileUpdateForm, CommentForm

User = get_user_model()

def home(request):
    category = request.GET.get('cat') 
    query = request.GET.get('q') 
    
    posts = Post.objects.all().order_by('-created_at')
    
    if category:
        posts = posts.filter(category=category)
    
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(content__icontains=query))
        
    return render(request, 'core/home.html', {
        'posts': posts, 
        'current_cat': category,
        'query': query 
    })

def signup(request):
    if request.method == 'POST':
        form = MyUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = MyUserCreationForm()
    return render(request, 'core/signup.html', {'form': form})

@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all().order_by('-created_at')
    
    if request.method == 'POST':
        content = request.POST.get('content')
        if content and content.strip():
            Comment.objects.create(
                post=post,
                author=request.user,
                content=content
            )
            return redirect('post_detail', pk=post.pk)
    
    form = CommentForm()
    return render(request, 'core/post_detail.html', {
        'post': post, 
        'comments': comments, 
        'comment_form': form
    })

@login_required
def like_post(request):
    if request.method == "POST":
        post_id = request.POST.get('id')
        post = get_object_or_404(Post, id=post_id)
        if post.likes.filter(id=request.user.id).exists():
            post.likes.remove(request.user)
            liked = False
        else:
            post.likes.add(request.user)
            liked = True
        
        return JsonResponse({
            'liked': liked, 
            'count': post.total_likes()
        })

@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('home')
    else:
        form = PostForm()
    return render(request, 'core/create_post.html', {'form': form})

@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        return redirect('home')
        
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(request, 'core/create_post.html', {'form': form, 'edit_mode': True})

@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author == request.user:
        post.delete()
    return redirect('profile') 

@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author != request.user:
        return redirect('post_detail', pk=comment.post.pk)
    
    if request.method == 'POST':
        new_content = request.POST.get('content')
        if new_content and new_content.strip():
            comment.content = new_content
            comment.save()
    return redirect('post_detail', pk=comment.post.pk)

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    post_pk = comment.post.pk
    if comment.author == request.user:
        comment.delete()
    return redirect('post_detail', pk=post_pk)

@login_required
def profile(request):
    return redirect('user_profile', username=request.user.username)

@login_required
def user_profile(request, username):
    target_user = get_object_or_404(User, username=username)
    user_posts = Post.objects.filter(author=target_user).order_by('-created_at')
    
    return render(request, 'core/profile.html', {
        'target_user': target_user,
        'user_posts': user_posts,
    })

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')  
    else:
        form = UserProfileUpdateForm(instance=request.user)
    return render(request, 'core/edit_profile.html', {'form': form})