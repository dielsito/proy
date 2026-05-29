from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Administradores, Maestros, Alumnos

class UserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    email = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ('id','first_name','last_name', 'email')
        
class AdminSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Administradores
        fields = '__all__'

    # Validaciones estrictas
    def validate_grado_academico(self, value):
        if not value or len(value.strip()) < 3:
            raise serializers.ValidationError("El grado académico debe tener al menos 3 caracteres.")
        return value

    def validate_categoria(self, value):
        categorias_validas = ['tiempo_completo', 'medio_tiempo', 'hora_clase']
        if value not in categorias_validas:
            raise serializers.ValidationError("Categoría no válida.")
        return value

class MaestrosSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Maestros
        fields = '__all__'

    # Validaciones estrictas
    def validate_salario(self, value):
        try:
            val = float(value)
            if val <= 0:
                raise serializers.ValidationError("El salario debe ser una cantidad mayor a cero.")
        except (ValueError, TypeError):
            raise serializers.ValidationError("El salario debe ser un número válido.")
        return value

    def validate_campus(self, value):
        if value not in ['CU', 'CU2']:
            raise serializers.ValidationError("Selecciona un campus válido (CU o CU2).")
        return value

class AlumnoSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Alumnos
        fields = "__all__"

    # Validaciones estrictas
    def validate_direccion_casa(self, value):
        if not value or len(value.strip()) < 10:
            raise serializers.ValidationError("Por favor, ingresa una dirección completa.")
        return value

    def validate_sexo(self, value):
        opciones_validas = ['masculino', 'femenino', 'no_binario']
        if value not in opciones_validas:
            raise serializers.ValidationError("Opción de sexo no válida.")
        return value