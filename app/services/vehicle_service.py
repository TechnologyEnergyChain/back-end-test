
from app.domain.models import Vehicle
from app.repositories import vehicle_repository, user_repository
from app.repositories.base_repository import generate_uuid
from app.validators.validations import validate_vehicle_data, validate_owner_id_format
from app.exceptions import ( 
    ValidationError,
    UserNotFoundError,
    VehicleNotFoundError,
    DuplicateEnrolmentError,
    InvalidLicenceError
)

# SERVICIO DE VEHÍCULOS

# Capa de lógica de negocio para vehículos
# Orquesta validaciones, dominio y repositorios
"""
Servicio que maneja toda la lógica de negocio relacionada con vehículos

Responsabilidades:
- Validar datos de entrada
- Crear/actualizar/eliminar vehículos
- Consultar vehículos
- Aplicar reglas de negocio
"""


class VehicleService:
    """Servicio de lógica de negocio para vehículos.
    
    Orquesta validaciones, modelos de dominio y acceso a datos.
    Implementa todas las operaciones CRUD sobre vehículos.
    
    Attributes:
        vehicle_repo: Instancia del repositorio de vehículos.
        user_repo: Instancia del repositorio de usuarios.
    """
    
    def __init__(self, vehicle_repo, user_repo):
        """Inicializa el servicio con repositorios de vehículos y usuarios.
        
        Args:
            vehicle_repo: Repositorio de vehículos para acceso a datos.
            user_repo: Repositorio de usuarios para validaciones.
        """
        self.vehicle_repo = vehicle_repo
        self.user_repo = user_repo

    def create_vehicle(self, vehicle_data):
        """Crea un nuevo vehículo después de validar sus datos.
        
        Valida los datos, genera un ID único, crea la entidad de dominio
        y la persiste en el repositorio.
        
        Args:
            vehicle_data: Objeto con atributos brand, model, enrolment, type_vehicle, owner_id.
        
        Returns:
            Vehicle: Entidad de vehículo creada.
        
        Raises:
            ValidationError: Si algún dato es inválido.
            DuplicateEnrolmentError: Si la matrícula ya existe.
            UserNotFoundError: Si el propietario no existe.
            InvalidLicenceError: Si el propietario no tiene licencia válida.
        """
        
        validate_vehicle_data(vehicle_data) # Validar datos y reglas de negocio)
        vehicle_id = generate_uuid()# Generar UUID
        # Crear entidad de dominio
        vehicle = Vehicle(
            id=vehicle_id,
            brand=vehicle_data.brand,
            model=vehicle_data.model,
            enrolment=vehicle_data.enrolment,
            type_vehicle=vehicle_data.type_vehicle,
            owner_id=vehicle_data.owner_id
        )     
        self.vehicle_repo.create_vehicle(vehicle) # Persistir
        return vehicle
    
    def get_vehicle_by_id(self, vehicle_id):
        """Obtiene un vehículo por su ID único.
        
        Args:
            vehicle_id (str): Identificador único del vehículo.
        
        Returns:
            Vehicle: Vehículo encontrado, o None si no existe.
        """
        return self.vehicle_repo.get_vehicle_by_id(vehicle_id)
    
    def get_all_vehicles(self):
        """Obtiene todos los vehículos registrados.
        
        Returns:
            list: Lista de todos los vehículos.
        """
        return self.vehicle_repo.get_all_vehicles()
    
    def get_vehicles_by_owner(self, owner_id):
        """Obtiene todos los vehículos de un propietario.
        
        Args:
            owner_id (str): Clave única del propietario.
        
        Returns:
            list: Lista de vehículos del propietario.
        
        Raises:
            UserNotFoundError: Si el propietario no existe.
        """
        # Verificar que el propietario existe
        if not user_repository.user_key_exists(owner_id):
            raise UserNotFoundError(f"Propietario '{owner_id}' no encontrado") 
        
        return self.vehicle_repo.get_vehicles_by_owner(owner_id)
    

    def update_vehicle(self, vehicle_id, vehicle_data):
        """Actualiza los datos de un vehículo existente.
        
        Valida que el vehículo exista, valida los nuevos datos,
        y actualiza la entidad en el repositorio.
        
        Args:
            vehicle_id (str): ID único del vehículo a actualizar.
            vehicle_data: Objeto con los nuevos datos.
        
        Returns:
            Vehicle: Vehículo actualizado.
        
        Raises:
            ValueError: Si el vehículo no existe.
            ValidationError: Si los nuevos datos son inválidos.
        """
        existing_vehicle = self.vehicle_repo.get_vehicle_by_id(vehicle_id)
        
        if not existing_vehicle:
            raise ValueError(f"Vehículo con ID '{vehicle_id}' no encontrado")
        
        validate_vehicle_data(vehicle_data)

        updated_vehicle = Vehicle(
            id=existing_vehicle.id,
            brand=vehicle_data.brand,
            model=vehicle_data.model,
            enrolment=vehicle_data.enrolment,
            type_vehicle=vehicle_data.type_vehicle,
            owner_id=vehicle_data.owner_id
        )
        self.vehicle_repo.update_vehicle(vehicle_id, updated_vehicle)
        return updated_vehicle
    
    def delete_vehicle(self, vehicle_id):
        """Elimina un vehículo del sistema.
        
        Args:
            vehicle_id (str): ID único del vehículo a eliminar.
        
        Returns:
            bool: True si se eliminó exitosamente.
        
        Raises:
            VehicleNotFoundError: Si el vehículo no existe.
        """
        existing_vehicle = self.vehicle_repo.get_vehicle_by_id(vehicle_id)
        
        if not existing_vehicle:
            raise VehicleNotFoundError(f"Vehículo con ID '{vehicle_id}' no encontrado")
        
        return self.vehicle_repo.delete_vehicle(vehicle_id)
    
    
    def change_vehicle_owner(self, vehicle_id, new_owner_id):
        """Cambia el propietario de un vehículo.
        
        Valida que el nuevo propietario exista y tenga licencia válida
        y vigente para el tipo de vehículo.
        
        Args:
            vehicle_id (str): ID único del vehículo.
            new_owner_id (str): Clave única del nuevo propietario.
        
        Returns:
            Vehicle: Vehículo con el nuevo propietario.
        
        Raises:
            ValidationError: Si el ID del propietario tiene formato inválido.
            ValueError: Si el vehículo no existe.
            UserNotFoundError: Si el nuevo propietario no existe.
            InvalidLicenceError: Si el propietario no tiene licencia válida o está caducada.
        """
        
        if not validate_owner_id_format(new_owner_id):
            raise ValidationError("ID de propietario inválido: formato esperado 'usuario-X'")

        vehicle = self.vehicle_repo.get_vehicle_by_id(vehicle_id)
        
        if not vehicle:
            raise ValueError(f"Vehículo con ID '{vehicle_id}' no encontrado")
        
        
        
        new_owner = user_repository.get_user_by_key(new_owner_id)
        
        if not new_owner:
            raise UserNotFoundError(f"Propietario '{new_owner_id}' no encontrado")  
        
        if not new_owner.can_drive(vehicle.type_vehicle):
            raise InvalidLicenceError(
                f"El nuevo propietario no tiene la licencia requerida "
                f"para un {vehicle.type_vehicle}"
            )
        
        if new_owner.is_licence_expired():
                raise InvalidLicenceError(
                    f"El nuevo propietario tiene la licencia caducada "
                    f"para {vehicle.type_vehicle}"
            )
        
        vehicle.owner_id = new_owner_id
        self.vehicle_repo.update_vehicle(vehicle_id, vehicle)
        return vehicle
