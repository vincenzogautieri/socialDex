from datetime import timedelta
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods
from .models import Post
from .forms import PostForm

def query_posts(): return Post.objects.select_related('user').order_by('-datetime','-pk')
def serialize(post):
    return {'id':post.pk,'title':post.title,'content':post.content,'author':post.user.username,'created_at':post.datetime.isoformat(),'proof':post.proof(),'status':post.status,'anchor':post.anchor if post.integrity_ok else {}}

def page(request, qs): return Paginator(qs,25).get_page(request.GET.get('page',1))

@login_required
@never_cache
@require_GET
def home(request):
    q=request.GET.get('q','').strip()[:200]
    qs=query_posts()
    if q: qs=qs.filter(Q(title__icontains=q)|Q(content__icontains=q))
    return render(request,'API/home.html',{'page':page(request,qs),'q':q})

@login_required
@never_cache
@require_http_methods(['GET','POST'])
def new_post(request):
    form=PostForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        post=form.save(commit=False); post.user=request.user; post.seal(); post.save()
        return redirect('post_detail',pk=post.pk)
    return render(request,'API/newPost.html',{'form':form})

@login_required
@never_cache
@require_GET
def post_detail(request,pk):
    return render(request,'API/detail.html',{'post':get_object_or_404(query_posts(),pk=pk)})

@login_required
@never_cache
@require_GET
def proof_json(request, pk):
    post = get_object_or_404(query_posts(), pk=pk)
    response = JsonResponse(
        serialize(post),
        json_dumps_params={'ensure_ascii': False, 'indent': 2}
    )
    response['Content-Disposition'] = (
        f'attachment; filename="proof-export-{post.pk}.json"'
    )
    return response

def json_page(request,qs):
    p=page(request,qs)
    return JsonResponse({'page':p.number,'pages':p.paginator.num_pages,'count':p.paginator.count,'results':[serialize(x) for x in p]})

@login_required
@never_cache
@require_GET
def posts(request): return json_page(request,query_posts())

@login_required
@never_cache
@require_GET
def last_hour_posts(request): return json_page(request,query_posts().filter(datetime__gte=timezone.now()-timedelta(hours=1)))

@login_required
@never_cache
@require_GET
def search(request): return home(request)

@user_passes_test(lambda u:u.is_active and u.is_superuser)
@never_cache
@require_GET
def count_post(request):
    return render(request,'API/count.html',{'page':page(request,User.objects.annotate(total=Count('post')).order_by('username'))})

@login_required
@never_cache
@require_GET
def user_id(request,id):
    subject=get_object_or_404(User,pk=id)
    return render(request,'API/userId.html',{'subject':subject,'user_posts':Post.objects.filter(user=subject).count()})
