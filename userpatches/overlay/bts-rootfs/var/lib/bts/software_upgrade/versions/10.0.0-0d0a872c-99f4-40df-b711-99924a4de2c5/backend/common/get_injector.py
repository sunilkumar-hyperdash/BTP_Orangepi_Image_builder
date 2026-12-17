from injector import Injector

from apps.api.app.dependency_injection_modules import Core, saga_repositories, DomainProviderModule, SQLiteModule


def get_injector() -> Injector:
    return Injector([Core, saga_repositories, DomainProviderModule, SQLiteModule])
