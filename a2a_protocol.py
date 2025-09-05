# a2a_protocol.py
"""
A2A (Agent-to-Agent) Protocol Implementation for AutoGen
This module provides the core protocol definitions and utilities for A2A communication.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import uuid
import json
from datetime import datetime

class A2AMessageType(Enum):
    """Standard A2A message types"""
    DISCOVERY_REQUEST = "discovery_request"
    DISCOVERY_RESPONSE = "discovery_response"
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    STATUS_REQUEST = "status_request"
    STATUS_RESPONSE = "status_response"
    ERROR = "error"

class A2ACapability(Enum):
    """Standard A2A capabilities"""
    MATH_SOLVER = "task:math.solve"
    TEXT_GENERATION = "task:text.generate"
    CODE_EXECUTION = "task:code.execute"
    DATA_ANALYSIS = "task:data.analyze"
    REASONING = "task:reasoning"

@dataclass
class A2AAgentCard:
    """Agent discovery card following A2A protocol"""
    id: str
    name: str
    capabilities: List[str]
    protocols: List[str]
    endpoints: Dict[str, str]
    auth: Dict[str, Any]
    version: str = "1.0"
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "capabilities": self.capabilities,
            "protocols": self.protocols,
            "endpoints": self.endpoints,
            "auth": self.auth,
            "version": self.version,
            "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AAgentCard':
        return cls(
            id=data["id"],
            name=data["name"],
            capabilities=data["capabilities"],
            protocols=data["protocols"],
            endpoints=data["endpoints"],
            auth=data["auth"],
            version=data.get("version", "1.0"),
            description=data.get("description")
        )

@dataclass
class A2AMessage:
    """Standard A2A message format"""
    id: str
    type: A2AMessageType
    sender_id: str
    receiver_id: str
    timestamp: str
    payload: Dict[str, Any]
    correlation_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "timestamp": self.timestamp,
            "payload": self.payload,
            "correlation_id": self.correlation_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AMessage':
        return cls(
            id=data["id"],
            type=A2AMessageType(data["type"]),
            sender_id=data["sender_id"],
            receiver_id=data["receiver_id"],
            timestamp=data["timestamp"],
            payload=data["payload"],
            correlation_id=data.get("correlation_id")
        )

@dataclass
class A2ATaskRequest:
    """Standard task request format"""
    task_id: str
    task_type: str
    input_data: Any
    parameters: Optional[Dict[str, Any]] = None
    priority: int = 0
    timeout: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "input_data": self.input_data,
            "parameters": self.parameters or {},
            "priority": self.priority,
            "timeout": self.timeout
        }

@dataclass
class A2ATaskResponse:
    """Standard task response format"""
    task_id: str
    status: str  # "completed", "failed", "in_progress"
    output_data: Any
    error_message: Optional[str] = None
    execution_time: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "status": self.status,
            "output_data": self.output_data,
            "error_message": self.error_message,
            "execution_time": self.execution_time
        }

class A2AMessageFactory:
    """Factory for creating A2A messages"""
    
    @staticmethod
    def create_discovery_request(sender_id: str, receiver_id: str = "*") -> A2AMessage:
        return A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.DISCOVERY_REQUEST,
            sender_id=sender_id,
            receiver_id=receiver_id,
            timestamp=datetime.utcnow().isoformat(),
            payload={}
        )
    
    @staticmethod
    def create_discovery_response(sender_id: str, receiver_id: str, agent_card: A2AAgentCard) -> A2AMessage:
        return A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.DISCOVERY_RESPONSE,
            sender_id=sender_id,
            receiver_id=receiver_id,
            timestamp=datetime.utcnow().isoformat(),
            payload={"agent_card": agent_card.to_dict()}
        )
    
    @staticmethod
    def create_task_request(sender_id: str, receiver_id: str, task_request: A2ATaskRequest) -> A2AMessage:
        return A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.TASK_REQUEST,
            sender_id=sender_id,
            receiver_id=receiver_id,
            timestamp=datetime.utcnow().isoformat(),
            payload={"task": task_request.to_dict()}
        )
    
    @staticmethod
    def create_task_response(sender_id: str, receiver_id: str, task_response: A2ATaskResponse, correlation_id: str) -> A2AMessage:
        return A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.TASK_RESPONSE,
            sender_id=sender_id,
            receiver_id=receiver_id,
            timestamp=datetime.utcnow().isoformat(),
            payload={"response": task_response.to_dict()},
            correlation_id=correlation_id
        )
    
    @staticmethod
    def create_error_message(sender_id: str, receiver_id: str, error: str, correlation_id: Optional[str] = None) -> A2AMessage:
        return A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.ERROR,
            sender_id=sender_id,
            receiver_id=receiver_id,
            timestamp=datetime.utcnow().isoformat(),
            payload={"error": error},
            correlation_id=correlation_id
        )

class A2AProtocolValidator:
    """Validates A2A protocol messages and components"""
    
    @staticmethod
    def validate_agent_card(card_dict: Dict[str, Any]) -> bool:
        """Validate an agent card structure"""
        required_fields = ["id", "name", "capabilities", "protocols", "endpoints", "auth"]
        return all(field in card_dict for field in required_fields)
    
    @staticmethod
    def validate_message(message_dict: Dict[str, Any]) -> bool:
        """Validate an A2A message structure"""
        required_fields = ["id", "type", "sender_id", "receiver_id", "timestamp", "payload"]
        return all(field in message_dict for field in required_fields)
    
    @staticmethod
    def validate_task_request(task_dict: Dict[str, Any]) -> bool:
        """Validate a task request structure"""
        required_fields = ["task_id", "task_type", "input_data"]
        return all(field in task_dict for field in required_fields)
