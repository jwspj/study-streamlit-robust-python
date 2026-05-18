import csv
import io                                                                                                                                     
from domain.models import Task

class CsvExporter:
    @property
    def mime_type(self) -> str:
        return "text/csv"
                                                                                                                                            
    @property
    def filename(self) -> str:                                                                                                                
        return "tasks.csv"

    def export(self, tasks: list[Task]) -> bytes:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["id", "タイトル", "ステータス", "優先度", "担当者", "期限"])                                                         
        for t in tasks:
            writer.writerow([                                                                                                                 
                t.id, t.title, t.status.name,                                                                                                 
                t.priority.name, t.assignee, t.deadline,
            ])                                                                                                                                
        return output.getvalue().encode("utf-8")