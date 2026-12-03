from django.contrib import admin
from .models import Post
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display=('title','user','datetime','status')
    readonly_fields=('title','user','datetime','content','hash','tx_id','proof_version','nonce','anchor')
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
