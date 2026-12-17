from abc import abstractmethod, ABC


class DatabaseOperations(ABC):
    @abstractmethod
    def vacuum(self):
        pass

    @abstractmethod
    def disable_writes(self):
        pass

    @abstractmethod
    def truncate_all_business_tables(self):
        pass
