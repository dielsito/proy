from django.db.models import *
from django.db import transaction

from gestion_escolar_api.models import *
from gestion_escolar_api.serializers import *
from gestion_escolar_api.serializers import UserSerializer

from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response

from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404

import json

# =====================================================
# LISTAR TODOS LOS ALUMNOS
# =====================================================
class AlumnosAll(generics.CreateAPIView):

    # Quita esta línea si no quieres autenticación
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):

        alumnos = Alumnos.objects.filter(
            user__is_active=1
        ).order_by("id")

        lista = AlumnoSerializer(
            alumnos,
            many=True
        ).data

        return Response(lista, 200)

# =====================================================
# CRUD ALUMNOS
# =====================================================
class AlumnosView(generics.CreateAPIView):

    # Permisos por método
    def get_permissions(self):

        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]

        return []

    # =====================================================
    # REGISTRAR ALUMNO
    # =====================================================
    @transaction.atomic
    def post(self, request, *args, **kwargs):

        user = UserSerializer(data=request.data)

        if user.is_valid():

            # Datos usuario
            role = request.data['rol']
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']

            # Verificar si ya existe
            existing_user = User.objects.filter(
                email=email
            ).first()

            if existing_user:
                return Response(
                    {
                        "message":
                        "Username " + email + ", is already taken"
                    },
                    400
                )

            # Crear usuario
            user = User.objects.create(
                username=email,
                email=email,
                first_name=first_name,
                last_name=last_name,
                is_active=1
            )

            user.save()

            # Password
            user.set_password(password)
            user.save()

            # Grupo
            group, created = Group.objects.get_or_create(
                name=role
            )

            group.user_set.add(user)

            user.save()

            # Crear alumno
            alumno = Alumnos.objects.create(
                user=user,
                matricula=request.data.get("matricula"),
                curp=request.data.get("curp", "").upper(),
                rfc=request.data.get("rfc", "").upper(),
                fecha_nacimiento=request.data.get("fecha_nacimiento"),
                edad=request.data.get("edad"),
                telefono=request.data.get("telefono"),
                ocupacion=request.data.get("ocupacion"),
                
                # --- NUEVOS CAMPOS AGREGADOS ---
                direccion_casa=request.data.get("direccion_casa"),
                sexo=request.data.get("sexo", "masculino")
            )

            alumno.save()

            return Response(
                {
                    "Alumno creado con ID=": alumno.id
                },
                201
            )

        return Response(
            user.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # =====================================================
    # OBTENER ALUMNO POR ID
    # =====================================================
    def get(self, request, *args, **kwargs):

        alumno_id = request.GET.get('id')

        if not alumno_id:

            return Response(
                {
                    "message": "El ID es requerido"
                },
                400
            )

        alumno = get_object_or_404(
            Alumnos,
            id=alumno_id
        )

        alumno_serializer = AlumnoSerializer(
            alumno
        ).data

        return Response(
            alumno_serializer,
            200
        )

    # =====================================================
    # ACTUALIZAR ALUMNO
    # =====================================================
    @transaction.atomic
    def put(self, request, *args, **kwargs):

        alumno_id = request.data.get('id')

        if not alumno_id:

            return Response(
                {
                    "message": "El ID es requerido"
                },
                400
            )

        alumno = get_object_or_404(
            Alumnos,
            id=alumno_id
        )

        user = alumno.user

        # Actualizar usuario
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.email = request.data.get("email", user.email)
        user.username = request.data.get("email", user.username)

        # Actualizar password si existe
        if request.data.get("password"):
            user.set_password(
                request.data["password"]
            )

        user.save()

        # Actualizar alumno
        alumno.matricula = request.data.get("matricula", alumno.matricula)
        alumno.curp = request.data.get("curp", alumno.curp).upper() if request.data.get("curp") else alumno.curp
        alumno.rfc = request.data.get("rfc", alumno.rfc).upper() if request.data.get("rfc") else alumno.rfc
        alumno.fecha_nacimiento = request.data.get("fecha_nacimiento", alumno.fecha_nacimiento)
        alumno.edad = request.data.get("edad", alumno.edad)
        alumno.telefono = request.data.get("telefono", alumno.telefono)
        alumno.ocupacion = request.data.get("ocupacion", alumno.ocupacion)
        
        # --- NUEVOS CAMPOS AGREGADOS ---
        alumno.direccion_casa = request.data.get("direccion_casa", alumno.direccion_casa)
        alumno.sexo = request.data.get("sexo", alumno.sexo)

        alumno.save()

        return Response(
            {
                "message":
                "Alumno actualizado correctamente"
            },
            200
        )

    # =====================================================
    # ELIMINAR ALUMNO
    # =====================================================
    @transaction.atomic
    def delete(self, request, *args, **kwargs):

        alumno_id = request.GET.get('id')

        if not alumno_id:

            return Response(
                {
                    "message": "El ID es requerido"
                },
                400
            )

        alumno = get_object_or_404(
            Alumnos,
            id=alumno_id
        )

        # Desactivar usuario
        alumno.user.is_active = 0
        alumno.user.save()

        return Response(
            {
                "message":
                "Alumno eliminado correctamente"
            },
            200
        )