from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.utils import timezone
from API.models import Post
from API.utils import verify_anchor, rpc_client, VerificationError
class Command(BaseCommand):
    help='Verify an externally created Sepolia transaction; read-only network access, no signing.'
    def add_arguments(self, parser):
        parser.add_argument('post_id',type=int); parser.add_argument('tx_id')
    def handle(self,*args,**options):
        try:
            post=Post.objects.get(pk=options['post_id'])
            if not post.integrity_ok: raise VerificationError('Local proof invalid or legacy.')
            result=verify_anchor(post.hash,options['tx_id'],rpc_client(settings.SEPOLIA_RPC_URL))
            result.update(digest=post.hash,checked_at=timezone.now().isoformat())
            if not Post.objects.filter(pk=post.pk,hash=post.hash,title=post.title,content=post.content,nonce=post.nonce,proof_version=post.proof_version).update(anchor=result,tx_id=result['tx_id']):
                raise VerificationError('Post changed during verification.')
        except (Post.DoesNotExist,VerificationError) as exc: raise CommandError(str(exc)) from None
        self.stdout.write(self.style.SUCCESS('Sepolia evidence verified and saved. Not a qualified timestamp.'))
