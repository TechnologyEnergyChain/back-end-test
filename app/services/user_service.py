from app.domain.models import User
from app.repositories import user_repository
from app.repositories.base_repository import generate_uuid 
from app.validators.validations import validate_user_data
from app.exceptions import ValidationError, UserNotFoundError

# SERVICIO DE USUARIOS

# Capa de lógica de negocio para usuarios
# Orquesta validaciones, dominio y repositorios


"""
Servicio que maneja toda la lógica de negocio relacionada con usuarios

Responsabilidades:
- Validar datos de entrada
- Crear/actualizar/eliminar usuarios
- Consultar usuarios
- Aplicar reglas de negocio
"""

class UserService:
    """Servicio de lógica de negocio para usuarios.
    
    Orquesta validaciones, modelos de dominio y acceso a datos.
    Implementa todas las operaciones CRUD sobre usuarios.
    
    Attributes:
        repository: Instancia del repositorio de usuarios.
    """

    def __init__(self, repository):
        """Inicializa el servicio con un repositorio.
        
        Args:
            repository: Repositorio de usuarios para acceso a datos.
        """
        self.repository = repository

    def create_user(self, user_data):
        """Crea un nuevo usuario después de validar sus datos.
        
        Valida los datos, genera un ID único, crea la entidad de dominio
        y la persiste en el repositorio.
        
        Args:
            user_data: Objeto con atributos name, email, type_licence, licence_expiry_date.
        
        Returns:
            tuple: (User, user_key) - Entidad creada y clave de acceso.
        
        Raises:
            ValidationError: Si algún dato es inválido.
        """
        # Validar datos
        validate_user_data(user_data)
        
        #Generar UUID
        user_id = generate_uuid()
        
        # Crear entidad de dominio
        user = User(
            id=user_id,
            name=user_data.name,
            email=user_data.email,
            type_licence=user_data.type_licence,
            licence_expiry_date=user_data.licence_expiry_date
        )
        
        # Persistir
        user_key = user_repository.create_user_owner(user)
        
        return user, user_key
    
    @staticmethod
    def get_user_by_key(user_key):
        """Obtiene un usuario por su clave (ID temporal).
        
        Args:
            user_key (str): Clave única del usuario.
        
        Returns:
            User: Usuario encontrado, o None si no existe.
        """
        return user_repository.get_user_by_key(user_key)
    
    @staticmethod
    def get_user_by_id(user_id): 
        """Obtiene un usuario por su ID único.
        
        Args:
            user_id (str): Identificador único del usuario.
        
        Returns:
            User: Usuario encontrado, o None si no existe.

        """
        return user_repository.get_user_by_id(user_id)
    
    @staticmethod
    def get_all_users():
        """Obtiene todos los usuarios registrados.
        
        Returns:
            list: Lista de todos los usuarios.
        """
        return user_repository.get_all_users()
    
    @staticmethod
    def update_user(user_key, user_data):
        """Actualiza los datos de un usuario existente.
        
        Valida que el usuario exista, valida los nuevos datos,
        y actualiza la entidad en el repositorio.
        
        Args:
            user_key (str): Clave única del usuario a actualizar.
            user_data: Objeto con los nuevos datos (name, email, type_licence, licence_expiry_date).
        
        Returns:
            User: Usuario actualizado.
        
        Raises:
            UserNotFoundError: Si el usuario no existe.
            ValidationError: Si los nuevos datos son inválidos.
        """
        existing_user = user_repository.get_user_by_key(user_key)
        
        if not existing_user:
            raise UserNotFoundError(f"Usuario '{user_key}' no encontrado")
        
        validate_user_data(user_data)
        
        updated_user = User(
            id=existing_user.id,
            name=user_data.name,
            email=user_data.email,
            type_licence=user_data.type_licence,
            licence_expiry_date=user_data.licence_expiry_date
        )
        user_repository.update_user(user_key, updated_user)
        
        return updated_user
    
    @staticmethod 
    def delete_user(user_key):
        """Elimina un usuario del sistema.
        
        Args:
            user_key (str): Clave única del usuario a eliminar.
        
        Returns:
            bool: True si se eliminó exitosamente.
        
        Raises:
            UserNotFoundError: Si el usuario no existe.
        """
        if not user_repository.user_key_exists(user_key):
           raise UserNotFoundError(f"Usuario '{user_key}' no encontrado")
        
        return user_repository.delete_user(user_key)
    
    @staticmethod
    def check_user_can_drive(user_key, vehicle_type):
        """Verifica si un usuario puede conducir un tipo de vehículo.
        
        Args:
            user_key (str): Clave única del usuario.
            vehicle_type (str): Tipo de vehículo (coche, moto, camion).
        
        Returns:
            bool: True si el usuario tiene licencia válida para el vehículo.
        
        Raises:
            ValueError: Si el usuario no existe.
        """
        user = user_repository.get_user_by_key(user_key)
        
        if not user:
            raise ValueError(f"Usuario '{user_key}' no encontrado")
        return user.can_drive(vehicle_type)