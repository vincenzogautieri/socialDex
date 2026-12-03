from django import forms
from .models import Post
class PostForm(forms.ModelForm):
    content = forms.CharField(max_length=10000, widget=forms.Textarea(attrs={'rows':7}))
    class Meta:
        model=Post
        fields=['title','content']
