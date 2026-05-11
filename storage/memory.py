

# storage/memory.py に InMemoryStorage を実装する（dictで管理）
class InMemoryStorage:
    def __init__(self):
        self._data = {}
        
    def save(self, key, value) -> None:
        self._data[key] = value
        
    def get(self, key):
        return self._data.get(key)  # None を返す
    
    def delete(self, key) -> None:                                                                
          if key not in self._data:
              raise KeyError(f"Key '{key}' not found.")                                               
          del self._data[key]
        
    def list_all(self) -> list:                                                                   
          return list(self._data.values())  # Task オブジェクトのリスト