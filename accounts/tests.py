from django.test import TestCase
from django.urls import reverse
class AccountTests(TestCase):
    def test_registration_login(self):
        data={'username':'bob','password1':'D3mo-unique-password!','password2':'D3mo-unique-password!'}
        self.assertRedirects(self.client.post(reverse('register'),data),reverse('home'))
        self.client.post(reverse('logout')); self.assertRedirects(self.client.post(reverse('login'),{'username':'bob','password':data['password1']}),reverse('home'))
