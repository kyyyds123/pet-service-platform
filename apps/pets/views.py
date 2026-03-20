"""
宠物管理 - 视图函数
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.utils.decorators import method_decorator
from django.http import JsonResponse

from .models import Pet, PetHealthRecord, PetPhoto
from .forms import PetForm, PetHealthRecordForm, PetPhotoForm


@method_decorator(login_required, name='dispatch')
class PetListView(View):
    """
    宠物列表视图
    显示当前用户的所有宠物
    """
    
    template_name = 'pets/pet_list.html'
    
    def get(self, request):
        """显示宠物列表"""
        pets = Pet.objects.filter(
            owner=request.user,
            is_active=True
        ).prefetch_related('photos')
        
        context = {
            'pets': pets,
            'pet_count': pets.count()
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class PetDetailView(View):
    """
    宠物详情视图
    """
    
    template_name = 'pets/pet_detail.html'
    
    def get(self, request, pk):
        """显示宠物详情"""
        pet = get_object_or_404(
            Pet.objects.prefetch_related('photos', 'health_records'),
            pk=pk,
            owner=request.user
        )
        
        # 获取健康记录
        health_records = pet.health_records.all()[:10]
        
        # 获取照片
        photos = pet.photos.all()
        
        context = {
            'pet': pet,
            'health_records': health_records,
            'photos': photos
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class PetCreateView(View):
    """
    创建宠物视图
    """
    
    template_name = 'pets/pet_form.html'
    
    def get(self, request):
        """显示创建表单"""
        form = PetForm()
        return render(request, self.template_name, {
            'form': form,
            'action': '创建'
        })
    
    def post(self, request):
        """处理创建请求"""
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.owner = request.user
            pet.save()
            
            # 更新宠物主人资料中的宠物数量
            if hasattr(request.user, 'pet_owner_profile'):
                request.user.pet_owner_profile.update_pet_count()
            
            messages.success(request, f'宠物 "{pet.name}" 创建成功！')
            return redirect('pets:pet_detail', pk=pet.pk)
        
        return render(request, self.template_name, {
            'form': form,
            'action': '创建'
        })


@method_decorator(login_required, name='dispatch')
class PetUpdateView(View):
    """
    更新宠物视图
    """
    
    template_name = 'pets/pet_form.html'
    
    def get(self, request, pk):
        """显示编辑表单"""
        pet = get_object_or_404(Pet, pk=pk, owner=request.user)
        form = PetForm(instance=pet)
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'action': '编辑'
        })
    
    def post(self, request, pk):
        """处理更新请求"""
        pet = get_object_or_404(Pet, pk=pk, owner=request.user)
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            messages.success(request, f'宠物 "{pet.name}" 更新成功！')
            return redirect('pets:pet_detail', pk=pet.pk)
        
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'action': '编辑'
        })


@method_decorator(login_required, name='dispatch')
class PetDeleteView(View):
    """
    删除宠物视图
    """
    
    template_name = 'pets/pet_confirm_delete.html'
    
    def get(self, request, pk):
        """显示确认删除页面"""
        pet = get_object_or_404(Pet, pk=pk, owner=request.user)
        return render(request, self.template_name, {'pet': pet})
    
    def post(self, request, pk):
        """处理删除请求"""
        pet = get_object_or_404(Pet, pk=pk, owner=request.user)
        pet_name = pet.name
        pet.delete()
        
        # 更新宠物主人资料中的宠物数量
        if hasattr(request.user, 'pet_owner_profile'):
            request.user.pet_owner_profile.update_pet_count()
        
        messages.success(request, f'宠物 "{pet_name}" 已删除。')
        return redirect('pets:pet_list')


# ==================== 健康记录视图 ====================

@method_decorator(login_required, name='dispatch')
class HealthRecordListView(View):
    """
    健康记录列表视图
    """
    
    template_name = 'pets/health_record_list.html'
    
    def get(self, request, pet_pk):
        """显示健康记录列表"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        records = pet.health_records.all()
        
        context = {
            'pet': pet,
            'records': records
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class HealthRecordCreateView(View):
    """
    创建健康记录视图
    """
    
    template_name = 'pets/health_record_form.html'
    
    def get(self, request, pet_pk):
        """显示创建表单"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        form = PetHealthRecordForm()
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'action': '添加'
        })
    
    def post(self, request, pet_pk):
        """处理创建请求"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        form = PetHealthRecordForm(request.POST, request.FILES)
        if form.is_valid():
            record = form.save(commit=False)
            record.pet = pet
            record.save()
            messages.success(request, '健康记录添加成功！')
            return redirect('pets:health_record_list', pet_pk=pet.pk)
        
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'action': '添加'
        })


@method_decorator(login_required, name='dispatch')
class HealthRecordUpdateView(View):
    """
    更新健康记录视图
    """
    
    template_name = 'pets/health_record_form.html'
    
    def get(self, request, pet_pk, pk):
        """显示编辑表单"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        record = get_object_or_404(PetHealthRecord, pk=pk, pet=pet)
        form = PetHealthRecordForm(instance=record)
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'record': record,
            'action': '编辑'
        })
    
    def post(self, request, pet_pk, pk):
        """处理更新请求"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        record = get_object_or_404(PetHealthRecord, pk=pk, pet=pet)
        form = PetHealthRecordForm(request.POST, request.FILES, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, '健康记录更新成功！')
            return redirect('pets:health_record_list', pet_pk=pet.pk)
        
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'record': record,
            'action': '编辑'
        })


@method_decorator(login_required, name='dispatch')
class HealthRecordDeleteView(View):
    """
    删除健康记录视图
    """
    
    def post(self, request, pet_pk, pk):
        """处理删除请求"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        record = get_object_or_404(PetHealthRecord, pk=pk, pet=pet)
        record.delete()
        messages.success(request, '健康记录已删除。')
        return redirect('pets:health_record_list', pet_pk=pet.pk)


# ==================== 照片管理视图 ====================

@method_decorator(login_required, name='dispatch')
class PetPhotoUploadView(View):
    """
    上传宠物照片视图
    """
    
    template_name = 'pets/photo_upload.html'
    
    def get(self, request, pet_pk):
        """显示上传表单"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        form = PetPhotoForm()
        photos = pet.photos.all()
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'photos': photos
        })
    
    def post(self, request, pet_pk):
        """处理上传请求"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        form = PetPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.pet = pet
            photo.save()
            messages.success(request, '照片上传成功！')
            return redirect('pets:photo_upload', pet_pk=pet.pk)
        
        photos = pet.photos.all()
        return render(request, self.template_name, {
            'form': form,
            'pet': pet,
            'photos': photos
        })


@method_decorator(login_required, name='dispatch')
class PetPhotoDeleteView(View):
    """
    删除宠物照片视图
    """
    
    def post(self, request, pet_pk, pk):
        """处理删除请求"""
        pet = get_object_or_404(Pet, pk=pet_pk, owner=request.user)
        photo = get_object_or_404(PetPhoto, pk=pk, pet=pet)
        photo.delete()
        messages.success(request, '照片已删除。')
        return redirect('pets:photo_upload', pet_pk=pet.pk)


# ==================== 宠物档案导出视图 ====================

@method_decorator(login_required, name='dispatch')
class PetExportView(View):
    """
    宠物档案导出视图
    支持导出为JSON或CSV格式
    """
    
    def get(self, request, pk):
        """导出宠物档案"""
        import json
        import csv
        from django.http import HttpResponse
        from datetime import datetime
        
        pet = get_object_or_404(
            Pet.objects.prefetch_related('health_records', 'photos'),
            pk=pk,
            owner=request.user
        )
        
        export_format = request.GET.get('format', 'json')
        
        if export_format == 'json':
            # 导出为JSON
            data = {
                'pet_info': {
                    'name': pet.name,
                    'pet_type': pet.get_pet_type_display(),
                    'breed': pet.breed,
                    'gender': pet.get_gender_display(),
                    'birth_date': str(pet.birth_date) if pet.birth_date else None,
                    'age': pet.get_age_display(),
                    'weight': str(pet.weight) if pet.weight else None,
                    'color': pet.color,
                    'is_neutered': pet.is_neutered,
                    'personality': pet.personality,
                    'special_needs': pet.special_needs,
                    'medical_notes': pet.medical_notes,
                },
                'health_records': [
                    {
                        'type': record.get_record_type_display(),
                        'title': record.title,
                        'date': str(record.record_date),
                        'veterinarian': record.veterinarian,
                        'description': record.description,
                    }
                    for record in pet.health_records.all()
                ],
                'export_time': datetime.now().isoformat(),
            }
            
            response = HttpResponse(
                json.dumps(data, ensure_ascii=False, indent=2),
                content_type='application/json'
            )
            response['Content-Disposition'] = f'attachment; filename="{pet.name}_档案.json"'
            return response
        
        elif export_format == 'csv':
            # 导出为CSV（健康记录）
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="{pet.name}_健康记录.csv"'
            
            writer = csv.writer(response)
            writer.writerow(['类型', '标题', '日期', '兽医/医院', '描述'])
            
            for record in pet.health_records.all():
                writer.writerow([
                    record.get_record_type_display(),
                    record.title,
                    record.record_date,
                    record.veterinarian,
                    record.description,
                ])
            
            return response
        
        else:
            messages.error(request, '不支持的导出格式')
            return redirect('pets:pet_detail', pk=pk)
