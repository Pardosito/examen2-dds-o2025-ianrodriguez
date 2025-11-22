# ejercicio2_gestor_documentos.py
from datetime import datetime
import json
from abc import ABC, abstractmethod
from enum import Enum
from typing import List

class FormatType(Enum):
  PDF = "pdf"
  EXCEL = "excel"
  HTML = "html"

class ReportType(Enum):
  SALES = "sales"
  INVENTORY = "inventory"
  FINANCIAL = "financial"

class TipoEnvio(Enum):
  EMAIL = "email"
  DOWNLOAD = "download"
  CLOUD = "cloud"

class Report:
  output_format: str
  report_type: str

class ReporteFactory(ABC):
  @abstractmethod
  def create(self, data):
    pass

class SalesReportFactory(ReporteFactory):
  def __init__(self):
     self.report_content = ""
     self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  def create(self, data):
      self.report_content += "="*60 + "\n"
      self.report_content += "           REPORTE DE VENTAS\n"
      self.report_content += "="*60 + "\n"
      self.report_content += f"Fecha de generación: {self.timestamp}\n\n"

      total_sales = sum(item['amount'] for item in data['sales'])
      self.report_content += f"Total de ventas: ${total_sales:.2f}\n"
      self.report_content += f"Número de transacciones: {len(data['sales'])}\n"
      self.report_content += f"Periodo: {data['period']}\n\n"

      self.report_content += "Detalle de ventas:\n"
      self.report_content += "-" * 60 + "\n"
      for sale in data['sales']:
          self.report_content += f"  • Producto: {sale['product']} - ${sale['amount']:.2f}\n"


class InventoryReportFactory(ReporteFactory):
    def __init__(self):
     self.report_content = ""
     self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def create(self, data):
        self.report_content += "="*60 + "\n"
        self.report_content += "           REPORTE DE INVENTARIO\n"
        self.report_content += "="*60 + "\n"
        self.report_content += f"Fecha de generación: {self.timestamp}\n\n"

        total_items = sum(item['quantity'] for item in data['items'])
        self.report_content += f"Total de productos: {total_items}\n"
        self.report_content += f"Categorías: {len(set(item['category'] for item in data['items']))}\n\n"

        self.report_content += "Inventario actual:\n"
        self.report_content += "-" * 60 + "\n"
        for item in data['items']:
            self.report_content += f"  • {item['name']} ({item['category']}): {item['quantity']} unidades\n"


class FinancialReportFactory(ReporteFactory):
    def __init__(self):
     self.report_content = ""
     self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def create(self, data):
        self.report_content += "="*60 + "\n"
        self.report_content += "           REPORTE FINANCIERO\n"
        self.report_content += "="*60 + "\n"
        self.report_content += f"Fecha de generación: {self.timestamp}\n\n"

        self.report_content += f"Ingresos: ${data['income']:.2f}\n"
        self.report_content += f"Gastos: ${data['expenses']:.2f}\n"
        self.report_content += f"Balance: ${data['income'] - data['expenses']:.2f}\n"


class ReporteCreator(ABC):
  @abstractmethod
  def create_report(self, data):
    pass

  def create(self, data):
    report = self.create_report(self, data=data)
    return report.create(self, data)

class SalesReportCreator(ReporteCreator):
  def create_report(self, data):
     return SalesReportFactory(data)

class InventoryReportCreator(ReporteCreator):
  def create_report(self, data):
     return InventoryReportFactory(data)

class FinancialReportCreator(ReporteCreator):
  def create_report(self, data):
     return FinancialReportFactory(data)

class ReportGenerator(ABC):
  def generate_report(self, data):
    self.create_header(data)
    self.save_report()
    self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    self.report_content = data

  @abstractmethod
  def create_header(self):
    pass

  @abstractmethod
  def save_report(self):
        pass

class PDFReport(ReportGenerator):
    def create_header(self, data):
        data =  f"[PDF FORMAT]\n{data}\n[END PDF]"

    def save_report(self):
        print(f"📄 Generando reporte en formato PDF...")

class ExcelReport(ReportGenerator):
    def create_header(self, data):
        data = f"[EXCEL FORMAT]\n{data}\n[END EXCEL]"

    def save_report(self):
        print(f"📊 Generando reporte en formato Excel...")

class HTMLReport(ReportGenerator):
    def create_header(self, data):
        data = f"[HTML FORMAT]\n{data}\n[END HTML]"

    def save_report(self):
        print(f"🌐 Generando reporte en formato HTML...")

class IDeliveryStrategy(ABC):
  @abstractmethod
  def send(self, report):
    pass

class EmailSendStrategy(IDeliveryStrategy):
  def send(self, report):
      print(f"📧 Enviando reporte por email...")
      print(f"   Destinatario: admin@company.com")

class DownloadSendStrategy(IDeliveryStrategy):
  def send(self, report):
      filename = f"report_{report.report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{report.output_format}"
      print(f"💾 Reporte disponible para descarga: {filename}")

class CloudSendStrategy(IDeliveryStrategy):
  def send(self, report):
      print(f"☁️  Subiendo reporte a la nube...")
      print(f"   URL: https://cloud.company.com/reports/{report.report_type}")

class Sorter:
  def __init__(self, strategy):
     self.strategy = strategy

  def set_strategy(self, strategy):
    self.strategy = strategy

  def send(self, report):
    return self.strategy.send(report)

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

class ReportsHistory(Observer):
  def __init__(self):
    self.history = []

  def update(self, report):
    self.history.append(report)

  def get_history(self):
    return self.history

class ReportSystemFacade(Subject):
  def __init__(self):
    super().__init__()
    self.history_observer = ReportsHistory()
    self.attach(self.history_observer)
    self.reports_generated = []
    self.strategies = {
      'email': EmailSendStrategy(),
      'download': DownloadSendStrategy(),
      'cloud': CloudSendStrategy(),
    }

  def generate_report(self, report_type, data, output_format, delivery_method):
    """
    Genera un reporte con los datos proporcionados.

    report_type: 'sales', 'inventory', 'financial'
    output_format: 'pdf', 'excel', 'html'
    delivery_method: 'email', 'download', 'cloud'
    """

    if report_type == 'sales':
        factory = SalesReportFactory()
    elif report_type == 'inventory':
        factory = InventoryReportFactory()
    elif report_type == 'financial':
        factory = FinancialReportFactory()

    factory.create(data)
    raw_content = factory.report_content

    if output_format == 'pdf':
        generator = PDFReport()
    elif output_format == 'excel':
        generator = ExcelReport()
    elif output_format == 'html':
        generator = HTMLReport()
    else:
        generator = None
        final_content = raw_content

    if generator:
      final_content = generator.generate_report(raw_content)

    report_obj = Report()
    report_obj.report_type = report_type
    report_obj.output_format = output_format
    report_obj.content = final_content

    strategy = self.strategies.get(delivery_method)
    strategy.send(report_obj)

    history_record = {
        'type': report_type,
        'format': output_format,
        'delivery': delivery_method,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    self.reports_generated.append(history_record)
    self.notify(history_record)

    return final_content

  def get_report_history(self):
    return self.reports_generated


if __name__ == "__main__":
    system = ReportSystemFacade()

    sales_data = {
        'period': 'Enero 2024',
        'sales': [
            {'product': 'Laptop HP', 'amount': 899.99},
            {'product': 'Mouse Logitech', 'amount': 25.50},
            {'product': 'Teclado Mecánico', 'amount': 120.00},
            {'product': 'Monitor LG 24"', 'amount': 199.99}
        ]
    }

    system.generate_report(
        ReportType.SALES.value,
        sales_data,
        FormatType.PDF.value,
        TipoEnvio.EMAIL.value
    )

    inventory_data = {
        'items': [
            {'name': 'Laptop HP', 'category': 'Computadoras', 'quantity': 15},
            {'name': 'Mouse Logitech', 'category': 'Accesorios', 'quantity': 50},
            {'name': 'Teclado Mecánico', 'category': 'Accesorios', 'quantity': 30},
            {'name': 'Monitor LG', 'category': 'Pantallas', 'quantity': 20}
        ]
    }

    system.generate_report(
        ReportType.INVENTORY.value,
        inventory_data,
        FormatType.EXCEL.value,
        TipoEnvio.DOWNLOAD.value
    )

    financial_data = {
        'income': 50000.00,
        'expenses': 32000.00
    }

    system.generate_report(
        ReportType.FINANCIAL.value,
        financial_data,
        FormatType.HTML.value,
        TipoEnvio.CLOUD.value
    )

    print("\n" + "="*50)
    print("HISTORIAL DE REPORTES GENERADOS")
    print("="*50)
    print(json.dumps(system.get_report_history(), indent=2))