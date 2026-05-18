from typing import Protocol
from domain.models import Task                                                                                                                
                
class Exportable(Protocol):
    def export(self, tasks: list[Task]) -> bytes: ...
                                                                                                                                            
    @property
    def mime_type(self) -> str: ...                                                                                                           
                
    @property
    def filename(self) -> str: ...