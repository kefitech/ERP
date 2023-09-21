from django.db import models
from django.contrib.auth.models import User
from simple_history.models import HistoricalRecords
from river.models.fields.state import StateField
from river.models import State


class Base(models.Model):
    
    created_by = models.ForeignKey(User,on_delete=models.CASCADE,related_name="%(app_label)s_%(class)s_createdby_set")
    created_on = models.DateTimeField(auto_now_add=True)
    updated_by = models.ForeignKey(User,on_delete=models.CASCADE,related_name="%(app_label)s_%(class)s_updatedby_set",blank=True,null=True)
    updated_on = models.DateTimeField(blank=True,null=True)
    comments = models.CharField(max_length=100,blank=True,null=True)
    status=StateField()
    history = HistoricalRecords(inherit=True)
    # history = HistoricalRecords(inherit=True,custom_model_name=lambda x:f'pgd_hist_{x}')
    

    
    #============slug================================

    
    #===============================================
    class Meta:
        
        abstract = True

class KuBase(models.Model):
    
    created_by = models.ForeignKey(User,on_delete=models.CASCADE,related_name="%(app_label)s_%(class)s_createdby_set",blank=True,null=True)
    created_on = models.DateTimeField(auto_now_add=True,blank=True,null=True)
    updated_by = models.ForeignKey(User,on_delete=models.CASCADE,related_name="%(app_label)s_%(class)s_updatedby_set",blank=True,null=True)
    updated_on = models.DateTimeField(blank=True,null=True)
    comments = models.CharField(max_length=100,blank=True,null=True)
    payment_status=StateField()
    history = HistoricalRecords(inherit=True)
    
    class Meta:
        
        abstract = True
        
