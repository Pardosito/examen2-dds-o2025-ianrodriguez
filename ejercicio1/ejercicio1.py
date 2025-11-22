# ejercicio1_tienda_online.py
import json
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import List

class TipoNotificacion(Enum):
  EMAIL = "email"
  SMS = "sms"
  PUSH = "push"

class Customer:
  def __init__(self, nombre, email, telefono, device_id):
    self.nombre = nombre
    self.email = email
    self.telefono = telefono
    self.device_id = device_id

class Order:
  def __init__(self, order_id, total, customer):
    self.order_id = order_id
    self.total = total
    self.customer = customer

class Notification(ABC):
  @abstractmethod
  def send(self, message):
    pass

class Observer(ABC):
  @abstractmethod
  def update(self, notification):
    pass

class Subject(ABC):
    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer: Observer):
        self._observers.append(observer)

    def detach(self, observer: Observer):
        self._observers.remove(observer)

    def notify(self, notification):
        for observer in self._observers:
            observer.update(notification)

class EmailNotification(Notification):
  def send(self, message):
    return f"Email: ${message}"

class SMSNotification(Notification):
  def send(self, message):
    return f"SMS: ${message}"

class PushNotification(Notification):
  def send(self, message):
    return f"Push: ${message}"

class NotificationCreator(ABC):
  @abstractmethod
  def create_notification(self) -> Notification:
    pass

  def send_notification(self, message):
    notification = self.create_notification()
    return notification.send(message)

class EmailNotificationCreator(NotificationCreator):
  def create_notification(self) -> Notification:
    return EmailNotification()

class SMSNoficationCreator(NotificationCreator):
  def create_notification(self) -> Notification:
    return SMSNotification()

class PushNotificationCreator(NotificationCreator):
  def create_notification(self) -> Notification:
    return PushNotification()

class NotificationHistory(Observer):
  def __init__(self):
    self.history = []

  def update(self, notification):
    self.history.append(notification)

  def get_history(self):
    return self.history

class NotificationStrategy(ABC):
    @abstractmethod
    def get_details(self, order: 'Order', customer: 'Customer'):
        pass

    @abstractmethod
    def get_creator(self) -> NotificationCreator:
        pass

class EmailStrategy(NotificationStrategy):
    def get_details(self, order: Order, customer: Customer):
        message = f"Estimado {customer.nombre}, su pedido #{order.order_id} por ${order.total} ha sido confirmado."
        print(f"📧 EMAIL enviado a {customer.email}")
        print(f"   Asunto: Confirmación de Pedido #{order.order_id}")
        print(f"   Mensaje: {message}\n")
        target = customer.email
        return message, target

    def get_creator(self) -> NotificationCreator:
        return EmailNotificationCreator()

class SMSStrategy(NotificationStrategy):
    def get_details(self, order: Order, customer: Customer):
        message = f"Pedido #{order.order_id} confirmado. Total: ${order.total}. Gracias por su compra!"
        print(f"📱 SMS enviado a {customer.telefono}")
        print(f"   Mensaje: {message}\n")
        target = customer.device_id
        return message, target


    def get_creator(self) -> NotificationCreator:
        return SMSNoficationCreator()

class PushStrategy(NotificationStrategy):
    def get_details(self, order: Order, customer: Customer):
        message = f"¡Pedido confirmado! #{order.order_id} - ${order.total}"
        print(f"🔔 PUSH enviada al dispositivo {customer.device_id}")
        print(f"   Mensaje: {message}\n")
        target = customer.device_id
        return message, target

    def get_creator(self) -> NotificationCreator:
        return PushNotificationCreator()

class OrderNotificationFacade(Subject):
    def __init__(self):
      super().__init__()
      self.history_observer = NotificationHistory()
      self.attach(self.history_observer)
      self.strategies = {
            TipoNotificacion.EMAIL.value: EmailStrategy(),
            TipoNotificacion.SMS.value: SMSStrategy(),
            TipoNotificacion.PUSH.value: PushStrategy(),
        }

    def process_order(self, order_data, notification_types):
        customer_data = order_data["customer"]
        customer = Customer(
            nombre=customer_data['name'],
            email=customer_data['email'],
            telefono=customer_data['phone'],
            device_id=customer_data['device_id']
        )
        order = Order(
            order_id=order_data['order_id'],
            total=order_data['total'],
            customer=customer
        )

        print(f"\n{'='*50}")
        print(f"Procesando pedido ${order.order_id}")
        print(f"Cliente: {customer.nombre}")
        print(f"Total: ${order.total}")
        print(f"{'='*50}\n")

        for notif_type in notification_types:
            if notif_type in self.strategies:

                strategy: NotificationStrategy = self.strategies[notif_type]
                message, target = strategy.get_details(order, customer)

                creator = strategy.get_creator()
                send_result = creator.send_notification(message)

                notification_event = {
                    'type': notif_type,
                    'order_id': order.order_id,
                    'customer': customer.nombre,
                    'target': target,
                    'message': message,
                    'timestamp': datetime.now().isoformat()
                }
                self.notify(notification_event)

    def get_notification_history(self):
        return self.history_observer.get_history()




if __name__ == "__main__":
    system = OrderNotificationFacade()

    # Pedido 1: Cliente premium (todos los canales)
    order1 = {
        'order_id': 'ORD-001',
        'customer': {
            'name': 'Ana García',
            'email': 'ana.garcia@email.com',
            'phone': '+34-600-123-456',
            'device_id': 'DEVICE-ABC-123'
        },
        'total': 150.50
    }

    system.process_order(order1, [TipoNotificacion.EMAIL.value, TipoNotificacion.SMS.value, TipoNotificacion.PUSH.value])

    # Pedido 2: Cliente estándar (solo email)
    order2 = {
        'order_id': 'ORD-002',
        'customer': {
            'name': 'Carlos Ruiz',
            'email': 'carlos.ruiz@email.com',
            'phone': '+34-600-789-012',
            'device_id': 'DEVICE-XYZ-789'
        },
        'total': 75.00
    }

    system.process_order(order2, [TipoNotificacion.EMAIL.value])

    # Mostrar historial
    print("\n" + "="*50)
    print("HISTORIAL DE NOTIFICACIONES (Observer Pattern)")
    print("="*50)
    history = system.get_notification_history()
    print(json.dumps(history, indent=2, ensure_ascii=False))

