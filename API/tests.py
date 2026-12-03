from django.test import TestCase,Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from unittest.mock import patch
from .models import Post

class WebTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(username='alice',password='demo-unique-pass-1'); self.client.force_login(self.user)
    def create(self,title='Sample',content='Synthetic content'):
        response=self.client.post(reverse('new_post'),{'title':title,'content':content}); self.assertEqual(response.status_code,302); return Post.objects.latest('id')
    def test_publish_offline(self):
        with patch('API.utils.rpc_client',side_effect=AssertionError('network not allowed')):
            post=self.create()
        self.assertTrue(post.integrity_ok); self.assertIsNone(post.tx_id); self.assertEqual(post.status,'Local proof only')
        self.assertContains(self.client.get(reverse('post_detail',args=[post.pk])),'Local proof only')
    def test_export_and_tamper(self):
        post=self.create(); url=reverse('proof_json',args=[post.pk]); self.assertEqual(self.client.get(url).json()['proof']['digest'],post.hash)
        Post.objects.filter(pk=post.pk).update(title='Altered'); self.assertEqual(self.client.get(url).json()['status'],'Integrity mismatch')
    def test_legacy_unverified(self):
        post=Post.objects.create(title='Old',content='text',user=self.user,hash='a'*64,tx_id='0x'+'b'*64)
        self.assertEqual(post.status,'Legacy / unverified')
    def test_search_escaped(self):
        payload='<script>alert(1)</script>'; self.create(content=payload)
        response=self.client.get(reverse('search'),{'q':payload}); self.assertNotContains(response,payload); self.assertContains(response,'&lt;script&gt;')
    def test_pagination(self):
        for i in range(26): self.create(title=f'Post {i}')
        self.assertEqual(len(self.client.get(reverse('json_post')).json()['results']),25)
        self.assertEqual(len(self.client.get(reverse('json_post'),{'page':2}).json()['results']),1)
    def test_recent(self):
        old=self.create(); Post.objects.filter(pk=old.pk).update(datetime=timezone.now()-timedelta(hours=2)); recent=self.create()
        self.assertEqual([x['id'] for x in self.client.get(reverse('last_hour_posts')).json()['results']],[recent.pk])
    def test_auth_and_admin(self):
        self.assertEqual(self.client.get(reverse('count')).status_code,302)
        self.client.logout(); self.assertEqual(self.client.get(reverse('json_post')).status_code,302)
    def test_invalid(self):
        self.assertEqual(self.client.post(reverse('new_post'),{'title':'','content':'x'}).status_code,200); self.assertEqual(Post.objects.count(),0)
    def test_csrf_logout(self):
        c=Client(enforce_csrf_checks=True); c.force_login(self.user)
        self.assertEqual(c.post(reverse('new_post'),{'title':'x','content':'y'}).status_code,403)
        self.assertEqual(c.get(reverse('logout')).status_code,405)
        self.assertEqual(c.post(reverse('logout')).status_code,403)
        response=c.get(reverse('new_post')); token=response.context['csrf_token']
        self.assertEqual(c.post(reverse('new_post'),{'title':'x','content':'y','csrfmiddlewaretoken':str(token)}).status_code,302)
        self.assertEqual(c.post(reverse('logout'),{'csrfmiddlewaretoken':str(token)}).status_code,302)
    def test_no_private_user_data(self):
        self.user.email='private@example.test'; self.user.save(); self.create()
        self.assertNotContains(self.client.get(reverse('json_post')),'private@example.test')

    def test_operator_anchor_cache(self):
        from django.core.management import call_command
        from io import StringIO
        post=self.create(); tx='0x'+'b'*64
        evidence={'chain_id':11155111,'tx_id':tx,'block_number':16,'block_hash':'0x'+'c'*64,'timestamp_unix':100}
        with patch('API.management.commands.verify_anchor.rpc_client'), patch('API.management.commands.verify_anchor.verify_anchor',return_value=evidence):
            call_command('verify_anchor',post.pk,tx,stdout=StringIO())
        post.refresh_from_db(); self.assertEqual(post.status,'Sepolia verified (cached)'); self.assertEqual(post.anchor['digest'],post.hash)
