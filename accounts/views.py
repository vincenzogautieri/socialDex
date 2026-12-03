from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from .forms import RegistrationForm
@never_cache
@require_http_methods(['GET','POST'])
def register_view(request):
    if request.user.is_authenticated: return redirect('home')
    form=RegistrationForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        login(request,form.save()); return redirect('home')
    return render(request,'accounts/register.html',{'form':form})
