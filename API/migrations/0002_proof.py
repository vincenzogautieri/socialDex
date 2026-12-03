from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [('API','0001_initial')]
    operations = [
        migrations.AddField(model_name='post',name='proof_version',field=models.CharField(max_length=32,blank=True,default='')),
        migrations.AddField(model_name='post',name='nonce',field=models.CharField(max_length=64,blank=True,default='')),
        migrations.AddField(model_name='post',name='anchor',field=models.JSONField(default=dict,blank=True)),
    ]
