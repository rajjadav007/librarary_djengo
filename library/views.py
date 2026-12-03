from django.shortcuts import render,redirect
from .models import Book
from django.contrib.auth import login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

#user registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request,user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request,'register.html',{'form': form})

#user login
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request,username = username,password = password)

        if user is not None:
            login(request,user)
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard')
        else:
            return render(request,'login.html',{'error': 'Invalid credentials'})
    return render(request,'login.html')

# Log out the current user
@login_required(login_url='login')
@require_POST
def user_logout(request):
    logout(request)
    return redirect('login')

# Dashboard page
@login_required(login_url='login')
def dashboard(request):
    books = Book.get_all(request.user.username)
    return render(request,'dashboard.html',{'total_books': len(books)})

#Adding the books
@login_required(login_url='login')
def add_book(request):
    if request.method == 'POST':
        data = {
            'title' : request.POST.get('title',''),
            'author' : request.POST.get('author',''),
            'category' : request.POST.get('category',''),
            'quantity' : request.POST.get('quantity',''),
            'created_by': request.user.username

        }
        if not all(data.values()):
            return render(request, 'book_form.html',{'error': 'please fill all the fileds','book':data})
        try:
            quantity = int(data['quantity'])
            if quantity < 0:
                raise ValueError
        except ValueError:
            return render(request, 'book_form.html',{'error':'please fill all the fileds','book':data})
        data['quantity'] = quantity
        Book.create(data)
        return redirect('book_list')
    return render(request, 'book_form.html')

#Read operation
@login_required(login_url='login')
def book_list(request):
    books = Book.get_all(request.user.username)
    return render(request, 'book_list.html',{'books':books})

# update opeartion
@login_required(login_url='login')
def edit_book(request,book_id):
    book = Book.get_by_id(book_id,request.user.username)
    if not book:
        return redirect('book_list')
    if request.method == 'POST':
            data = {
                'title' : request.POST.get('title',''),
                'author' : request.POST.get('author',''),
                'category' : request.POST.get('category',''),
                'quantity' : request.POST.get('quantity',''),
                'created_by': request.user.username
    
            }
            if not all(data.values()):
                return render(request, 'book_form.html',{'error': 'please fill all the fileds','book':data})
            try:
                quantity = int(data['quantity'])
                if quantity < 0:
                    raise ValueError
            except ValueError:
                return render(request, 'book_form.html',{'error':'please fill all the fileds','book':data})
            data['quantity'] = quantity
            Book.update(data,book_id,request.user.username)
            return redirect('book_list')
    return render(request, 'book_form.html',{'book':book})

#delete operation
@login_required(login_url='login')
def delete_book(request,book_id):
    if request.method == 'POST':
        Book.delete(book_id,request.user.username)
    return redirect('book_list')
    

        