"""
gRPC Generator (v0.19.0)
Generates Protocol Buffers (.proto) definitions and gRPC service interfaces.
"""

from typing import Dict, Any, List, Optional


class GRPCGenerator:
    """
    Generates gRPC .proto file string.
    """

    def generate_proto_definition(self, service_name: str = "UserService") -> str:
        """Generates .proto file string."""
        return f"""syntax = "proto3";

package factory.v1;

message UserRequest {{
  string user_id = 1;
}}

message UserResponse {{
  string user_id = 1;
  string name = 2;
  string email = 3;
}}

service {service_name} {{
  rpc GetUser (UserRequest) returns (UserResponse);
}}
"""
