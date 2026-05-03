"""
-> Skeleton of an algorithm in the base class.
-> But allow subclass to override specific steps.whithout chaging the overall structure.


what we really need.
-> fixed workflow in algorithm.
-> some steps are optional 
-> some steps are mandatory

"""


from abc import ABC, abstractmethod

class AbstractReportExporter(ABC):
    # Template method- Defines the algorithm skeleton.
    def export_report(self, data, file_path):
        self.prepare_data(data)
        self.open_file(file_path)
        self.write_header(data)
        self.write_data_rows(data)
        self.write_footer(data) # Hook - optional override.
        self.close_file()
        print(f"Export complete: {file_path}")

    # Concrete method - shared across all subclasses
    def prepare_data(self, data):
        print("Preparing report data...")

    # Concrete method - shared across all subclasses
    def open_file(self, file_path):
        print(f"Opening file: {file_path}")

    # Abstract method - each subclass MUST implement
    @abstractmethod
    def write_header(self, data):
        pass

    # Abstract method - each subclass MUST implement
    @abstractmethod
    def write_data_rows(self, data):
        pass

    # Hook method - optional override with sensible default
    def write_footer(self, data):
        pass  # Default: no footer

    # Concrete method - shared across all subclasses
    def close_file(self, file_path):
        print(f"Closing file: {file_path}")



# concrete Exporters
class CsvReportExporter(AbstractReportExporter):
    def write_header(self, data):
        print("CSV: " + ",".join(data.get_headers()))
    
    def write_data_rows(self, data):
        for row in data.get_rows():
            values = [str(row[h]) for h in data.get_headers()]
            print("CSV: " + ",".join(values))

class PdfReportExporter(AbstractReportExporter):
    def write_header(self, data):
        print("PDF: | " + " | ".join(data.get_headers()) + " |")
        print("PDF: " + "-" * 40)
    
    def write_data_rows(self, data):
        for row in data.get_rows():
            values = [str(row[h]) for h in data.get_headers()]
            print("PDF: | " + " | ".join(values) + " |")

    def write_footer(self, data):
        print("PDF: --- Page 1 of 1 ---")

class ReportData:
    def get_headers(self):
        return ["ID", "Name", "Value"]
    
    def get_rows(self):
        return [
            {"ID": 1, "Name": "Item A", "Value": 100.0},
            {"ID": 2, "Name": "Item B", "Value": 150.5},
            {"ID": 3, "Name": "Item C", "Value": 75.25}
        ]
    
def main():
    data = ReportData()

    csv_exporter = CsvReportExporter()
    csv_exporter.export_report(data, "report.csv")

    print()

    pdf_exporter = PdfReportExporter()
    pdf_exporter.export_report(data, "report.pdf")


if __name__ == "__main__":
    main()
    
    
