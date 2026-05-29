from django.db.models import *
from django.db import transaction
from gestion_escolar_api.models import Administradores, Maestros
from gestion_escolar_api.serializers import UserSerializer
from gestion_escolar_api.serializers import *
from gestion_escolar_api.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404
import json

class MaestrosAll(generics.CreateAPIView):
    # Obtener todos los maestros
    # Necesita permisos de autenticación de usuario para poder acceder a la petición
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request, *args, **kwargs):
        maestros = Maestros.objects.filter(user__is_active=1).order_by("id")
        lista = MaestrosSerializer(maestros, many=True).data
        for maestro in lista:
            if isinstance(maestro, dict) and "materias_array" in maestro:
                try:
                    maestro["materias_array"] = json.loads(maestro["materias_array"])
                except Exception:
                    maestro["materias_array"] = []
        return Response(lista, 200)

class MaestrosView(generics.CreateAPIView):
    # Permisos por método (sobrescribe el comportamiento default)
    # Verifica que el usuario esté autenticado para las peticiones GET, PUT y DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return []  # POST no requiere autenticación
    
    # =====================================================
    # REGISTRAR MAESTRO
    # =====================================================
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        user = UserSerializer(data=request.data)
        if user.is_valid():
            role = request.data['rol']
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']
            
            existing_user = User.objects.filter(email=email).first()
            if existing_user:
                return Response({"message": "Username " + email + ", is already taken"}, 400)
            
            user = User.objects.create(
                username=email,
                email=email,
                first_name=first_name,
                last_name=last_name,
                is_active=1
            )
            user.save()
            user.set_password(password)
            user.save()
            
            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)
            user.save()
            
            # Crear perfil del maestro
            maestro = Maestros.objects.create(
                user=user,
                id_trabajador=request.data.get("id_trabajador"),
                fecha_nacimiento=request.data.get("fecha_nacimiento"),
                telefono=request.data.get("telefono"),
                rfc=request.data.get("rfc", "").upper(),
                cubiculo=request.data.get("cubiculo"),
                area_investigacion=request.data.get("area_investigacion"),
                materias_array=json.dumps(request.data.get("materias_array", [])),
                
                # --- NUEVOS CAMPOS AGREGADOS ---
                campus=request.data.get("campus", "CU"),
                salario=request.data.get("salario")
            )
            maestro.save()
            
            return Response({"Maestro creado con ID= ": maestro.id}, 201)
        
        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # =====================================================
    # OBTENER MAESTRO POR ID
    # =====================================================
    def get(self, request, *args, **kwargs):
        maestro_id = request.GET.get('id')
        
        if not maestro_id:
            return Response(
                {"message": "El ID es requerido"},
                400
            )
        
        maestro = get_object_or_404(
            Maestros,
            id=maestro_id
        )
        
        maestro_serializer = MaestrosSerializer(maestro).data
        
        # Convertir materias_array de JSON string a array
        if "materias_array" in maestro_serializer:
            try:
                maestro_serializer["materias_array"] = json.loads(maestro_serializer["materias_array"])
            except Exception:
                maestro_serializer["materias_array"] = []
        
        return Response(maestro_serializer, 200)
    
    # =====================================================
    # ACTUALIZAR MAESTRO
    # =====================================================
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        maestro_id = request.data.get('id')
        
        if not maestro_id:
            return Response(
                {"message": "El ID es requerido"},
                400
            )
        
        maestro = get_object_or_404(
            Maestros,
            id=maestro_id
        )
        
        user = maestro.user
        
        # Actualizar usuario
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.email = request.data.get("email", user.email)
        user.username = request.data.get("email", user.username)
        
        # Actualizar password si existe
        if request.data.get("password"):
            user.set_password(request.data["password"])
        
        user.save()
        
        # Actualizar maestro
        maestro.id_trabajador = request.data.get("id_trabajador", maestro.id_trabajador)
        maestro.fecha_nacimiento = request.data.get("fecha_nacimiento", maestro.fecha_nacimiento)
        maestro.telefono = request.data.get("telefono", maestro.telefono)
        maestro.rfc = request.data.get("rfc", maestro.rfc).upper() if request.data.get("rfc") else maestro.rfc
        maestro.cubiculo = request.data.get("cubiculo", maestro.cubiculo)
        maestro.area_investigacion = request.data.get("area_investigacion", maestro.area_investigacion)
        
        # --- NUEVOS CAMPOS AGREGADOS ---
        maestro.campus = request.data.get("campus", maestro.campus)
        maestro.salario = request.data.get("salario", maestro.salario)
        
        # Actualizar materias_array (convertir a JSON string)
        if request.data.get("materias_array"):
            maestro.materias_array = json.dumps(request.data["materias_array"])
        
        maestro.save()
        
        return Response(
            {"message": "Maestro actualizado correctamente"},
            200
        )
    
    # =====================================================
    # ELIMINAR MAESTRO
    # =====================================================
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        maestro_id = request.GET.get('id')
        
        if not maestro_id:
            return Response(
                {"message": "El ID es requerido"},
                400
            )
        
        maestro = get_object_or_404(
            Maestros,
            id=maestro_id
        )
        
        # Desactivar usuario (borrado lógico)
        maestro.user.is_active = 0
        maestro.user.save()
        
        return Response(
            {"message": "Maestro eliminado correctamente"},
            200
        )