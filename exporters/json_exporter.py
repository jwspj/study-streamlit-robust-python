import json
from domain.models import Task

class JsonExporter:                                                                                                                           
    @property
    def mime_type(self) -> str:                                                                                                               
        return "application/json"

    @property
    def filename(self) -> str:
        return "tasks.json"

    def export(self, tasks: list[Task]) -> bytes:                                                                                             
        data = [{
            "id":       t.id,                                                                                                                 
            "title":    t.title,
            "status":   t.status.name,
            "priority": t.priority.name,
            "assignee": t.assignee,                                                                                                           
            "deadline": str(t.deadline),
        } for t in tasks]                                                                                                                     
        return json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")