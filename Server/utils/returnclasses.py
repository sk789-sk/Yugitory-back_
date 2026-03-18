from dataclasses import dataclass
from typing import Optional, Any, Dict

@dataclass
class OperationResult:
    success: bool
    data: Optional[Any] = None
    error_type: Optional[str] = None
    error_details: Optional[str] = None
    metadata: Optional[Dict[str,Any]] = None

    @classmethod
    def ok(cls,data: Optional[Any]=None,metadata:Optional[Dict[str,Any]]=None):
        return cls(success=True, data=data,metadata=metadata)
    
    @classmethod
    def fail(cls, error_type: str, error_details:str, metadata: Optional[Dict[str,Any]]=None):
        return cls(success=False, error_type=error_type,error_details=error_details,metadata=metadata)
    


    # @classmethod
    #     def not_found(cls, resource_name: str, metadata: Optional[Dict[str, Any]] = None):
    #         return cls.fail("NotFound", f"{resource_name} not found", metadata)

    #     @classmethod
    #     def unauthorized(cls, message: str = "Unauthorized", metadata: Optional[Dict[str, Any]] = None):
    #         return cls.fail("Auth", message, metadata)

    #     # --- Helper methods for logic/flow control ---

    def is_success(self) -> bool:
        return self.success


    #     def is_retryable(self) -> bool:
    #         return self.error_type in {"Timeout", "Temporary"}

    #     def describe(self) -> str:
    #         if self.success:
    #             return "Success"
    #         return f"[{self.error_type}] {self.error_details}"
