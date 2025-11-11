from abc import ABC, abstractmethod

class ImportServiceInterface(ABC):
    @abstractmethod
    def import_data(self, file_path: str, data_map_id: int) -> dict:
        """
        Imports data from a file based on the specified data map.

        Args:
            file_path: The path to the file to import.
            data_map_id: The ID of the DataMap object to use for mapping.

        Returns:
            A dictionary containing import statistics (e.g., number of rows processed,
            number of rows successfully imported, errors, etc.).  For example:
            {'processed': 100, 'imported': 90, 'errors': 10, 'error_details': [...]}
        """
        pass